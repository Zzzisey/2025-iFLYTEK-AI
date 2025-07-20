import os
import json
import sqlparse
import structlog
import re
from typing import TypedDict, List, Dict, Any, Callable, Coroutine
from langchain_community.chat_models import ChatSparkLLM
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal

logger = structlog.get_logger(__name__)

# --- Hardcoded Database Schema ---
DB_SCHEMA = """
-- Users Table: Stores user information
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20),
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(10) DEFAULT 'active'
);

-- Enterprise Table: Stores company information
CREATE TABLE enterprise (
    id BIGINT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
);

-- Folder Table: Stores job folders for users
CREATE TABLE folder (
    id BIGINT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    folder_name VARCHAR(50) NOT NULL,
    job_num INTEGER NOT NULL DEFAULT 0,
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Job Table: Stores job postings
CREATE TABLE job (
    id INTEGER PRIMARY KEY,
    enterprise_id BIGINT NOT NULL,
    folder_id BIGINT NOT NULL,
    user_id INTEGER NOT NULL,
    position_name VARCHAR(100) NOT NULL,
    workplace VARCHAR(100),
    min_salary INTEGER,
    max_salary INTEGER,
    education_level VARCHAR(20),
    education_special VARCHAR(100),
    responsibilities TEXT NOT NULL,
    requirement TEXT NOT NULL,
    status ENUM('TO_DELIVER', 'INITIAL_SCREENING', 'WRITTEN_TEST', 'INTERVIEW_1', 'INTERVIEW_2', 'INTERVIEW_N', 'OFFER', 'SCREENING_FAILED', 'TEST_FAILED', 'INTERVIEW_1_FAILED', 'INTERVIEW_2_FAILED', 'INTERVIEW_N_FAILED')
    FOREIGN KEY (enterprise_id) REFERENCES enterprise(id),
    FOREIGN KEY (folder_id) REFERENCES folder(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""

# --- LangGraph State Definition ---
class TextToSqlState(TypedDict):
    user_id: int
    task: str
    sql_query: str
    sql_result: Any
    validation_result: bool
    security_violation: bool  # New field for security check
    error_message: str
    execution_error: str
    fix_history: List[str]
    retry_count: int

# --- LLM and Prompts ---
def get_llm():
    return ChatSparkLLM(
        spark_app_id=os.getenv("APP_ID"),
        spark_api_secret=os.getenv("API_SECRET"),
        spark_api_key=os.getenv("API_KEY"),
        spark_llm_domain="4.0Ultra",
        temperature=0,
        request_timeout=120
    )

GENERATE_PROMPT_TEMPLATE = """
    你是一个 MySQL 专家。根据下面的数据库表结构和用户任务，生成一个 MySQL 查询语句。
    重要提示：所有对 `job`、`folder` 或任何与用户数据相关的表的查询，都必须包含一个 `WHERE user_id = {user_id}` 的条件来确保数据安全。
    只返回 MySQL 代码，不要包含任何其他解释或标记。

    数据库表结构:
    {db_schema}

    用户ID:
    {user_id}

    用户任务:
    {task}

    重要提醒:你只需要输出最终的sql语句
    """

FIX_PROMPT_TEMPLATE = """
    你是一个 SQL 专家。你之前生成的 SQL 语句存在语法错误。
    请根据下面的原始任务、数据库表结构、错误的 SQL 语句以及错误信息，修正这个 SQL 语句。
    只返回修正后的 SQL 代码，不要包含任何其他解释或标记。

    数据库表结构:
    {db_schema}

    原始任务:
    {task}

    错误的 SQL:
    {sql_query}

    错误信息:
    {error_message}
"""

# --- LangGraph Nodes ---
def _strip_sql_markdown(sql_string: str) -> str:
    """
    Removes markdown code block formatting from a SQL string.
    e.g., ```sql\nSELECT * FROM table;\n``` -> SELECT * FROM table;
    """
    sql_string = sql_string.strip()
    # Match ```sql ... ``` or ``` ... ```
    match = re.match(r"^```(?:sql)?\s*([\s\S]*?)\s*```$", sql_string)
    if match:
        return match.group(1).strip()
    return sql_string


async def generate_sql_node(state: TextToSqlState) -> Dict[str, Any]:
    logger.info("[text2sql] Generating SQL query for user", user_id=state['user_id'])
    prompt = GENERATE_PROMPT_TEMPLATE.format(
        db_schema=DB_SCHEMA,
        task=state['task'],
        user_id=state['user_id']
    )
    llm = get_llm()
    response = await llm.ainvoke([SystemMessage(content=prompt)])
    sql_query = _strip_sql_markdown(response.content)
    logger.info("[text2sql] Generated SQL", query=sql_query)
    return {"sql_query": sql_query}

async def validate_sql_node(state: TextToSqlState) -> Dict[str, Any]:
    logger.info("[text2sql] Validating SQL query...")
    sql_query = state['sql_query']

    # 1. Security Check: Ensure it's a SELECT statement
    parsed = sqlparse.parse(sql_query)
    if not parsed:
        error_msg = "SQL validation failed: Empty query."
        logger.warning(f"[text2sql] {error_msg}")
        return {"validation_result": False, "security_violation": False, "error_message": error_msg}

    stmt = parsed[0]
    if stmt.get_type() != 'SELECT':
        error_msg = f"Security violation: Only SELECT statements are allowed. Found: {stmt.get_type()}"
        logger.error(f"[text2sql] {error_msg}", query=sql_query)
        return {"validation_result": False, "security_violation": True, "error_message": error_msg}

    # 2. Syntax Check
    try:
        if any(token.ttype is sqlparse.tokens.Error for token in stmt.flatten()):
            raise ValueError("Invalid SQL syntax detected by sqlparse.")
        logger.info("[text2sql] SQL validation and security check successful.")
        return {"validation_result": True, "security_violation": False, "error_message": ""}
    except Exception as e:
        error_msg = f"SQL Syntax Error: {str(e)}"
        logger.warning("[text2sql] SQL syntax validation failed.", error=error_msg)
        return {"validation_result": False, "security_violation": False, "error_message": error_msg}

async def fix_sql_node(state: TextToSqlState) -> Dict[str, Any]:
    logger.info("[text2sql] Attempting to fix SQL query...")
    prompt = FIX_PROMPT_TEMPLATE.format(
        db_schema=DB_SCHEMA,
        task=state['task'],
        sql_query=state['sql_query'],
        error_message=state['error_message'],
        user_id=state['user_id']
    )
    llm = get_llm()
    response = await llm.ainvoke([SystemMessage(content=prompt)])
    fixed_sql_query = _strip_sql_markdown(response.content)
    
    history = state.get('fix_history', [])
    history.append(state['sql_query'])
    
    logger.info("[text2sql] Generated fixed SQL", query=fixed_sql_query)
    return {
        "sql_query": fixed_sql_query,
        "fix_history": history,
        "retry_count": state.get('retry_count', 0) + 1
    }

async def execute_sql_node(state: TextToSqlState) -> Dict[str, Any]:
    logger.info("[text2sql] Executing SELECT SQL query...")
    sql_query = state['sql_query']
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(text(sql_query))
            rows = result.fetchall()
            columns = result.keys()
            data = [dict(zip(columns, row)) for row in rows]
            logger.info("[text2sql] SQL execution successful.", result_count=len(data))
            return {"sql_result": data, "execution_error": ""}
    except Exception as e:
        error_msg = f"SQL Execution Error: {str(e)}"
        logger.error("[text2sql] SQL execution failed.", error=error_msg)
        return {"sql_result": None, "execution_error": error_msg}


# --- Conditional Edge Logic ---
def should_continue(state: TextToSqlState) -> str:
    if state.get('security_violation'):
        logger.error("[text2sql] Security violation detected. Terminating execution.")
        return "end"
    if state.get('validation_result'):
        return "execute"
    if state.get('retry_count', 0) >= 3:
        logger.error("[text2sql] Max retries reached for syntax fixing. Exiting.")
        return "end"
    return "fix"

# --- Tool Factory ---
def create_text_to_sql_node() -> Callable[[Dict[str, Any]], Coroutine[Any, Any, str]]:
    """
    创建并编译 Text-to-SQL LangGraph，并返回一个封装好的运行器。
    """
    # Build the graph
    workflow = StateGraph(TextToSqlState)
    workflow.add_node("generate", generate_sql_node)
    workflow.add_node("validate", validate_sql_node)
    workflow.add_node("fix", fix_sql_node)
    workflow.add_node("execute", execute_sql_node)

    workflow.set_entry_point("generate")
    workflow.add_edge("generate", "validate")
    workflow.add_edge("fix", "validate")
    workflow.add_edge("execute", END) # End after execution
    
    workflow.add_conditional_edges(
        "validate",
        should_continue,
        {
            "fix": "fix",
            "execute": "execute",
            "end": END,
        },
    )
    
    app = workflow.compile()

    async def text_to_sql_runner(params: dict) -> str:
        """
        执行 Text-to-SQL 流程并返回最终结果。
        """
        task = params.get("task")
        user_id = params.get("user_id")

        if not task or not user_id:
            return "Error: 'task' and 'user_id' parameters are required."

        initial_state = {
            "task": task,
            "user_id": user_id,
            "fix_history": [],
            "retry_count": 0,
        }
        
        final_state = await app.ainvoke(initial_state)
        
        if final_state.get("execution_error"):
            return f"Failed to execute SQL query. Error: {final_state['execution_error']}"
        elif final_state.get("sql_result") is not None:
            # 将结果格式化为 JSON 字符串以便清晰展示
            return json.dumps(final_state['sql_result'], indent=2, ensure_ascii=False)
        else:
            error = final_state.get('error_message', 'Unknown error after max retries.')
            last_attempt = final_state.get('sql_query', 'No query was generated.')
            return f"Failed to generate a valid SQL query.\nLast Attempt:\n```sql\n{last_attempt}\n```\nError: {error}"

    return text_to_sql_runner
