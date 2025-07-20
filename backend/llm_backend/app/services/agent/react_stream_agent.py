"""
React Stream Agent 实现模块

基于 react_agent.py，所有 LLM 输出均为流式（async generator），
并提供 stream_invoke 供外部调用。

新版 prompt 只允许工具调用，最终需要汇聚所有工具结果后流式输出。
"""
import os
import json
import structlog
from typing import Any, AsyncGenerator
from langchain_community.chat_models import ChatSparkLLM
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from .component.simple_tool import create_current_date_query_node
from .component.search_tool import create_search_query_node
from .component.text2sql import create_text_to_sql_node
from .prompt import SYSTEM_PROMPT_TEMPLATE, SUMMARY_PROMPT_TEMPLATE
from app.schemas.agent import AgentState
import asyncio
from dotenv import load_dotenv
load_dotenv() 
logger = structlog.get_logger(__name__)

TOOL_REGISTRY = [
    {"type": "date", "description": "获取当前日期。"},
    {"type": "search", "description": "查询网络实时信息。"},
    {"type": "text_to_sql", "description": "根据自然语言描述生成并校验SQL查询语句。"},
]

def get_tool_prompt():
    return "\n".join([
        f"- {tool['type']}: {tool['description']}" for tool in TOOL_REGISTRY
    ])

def get_tool_by_type(tool_type: str):
    for tool in TOOL_REGISTRY:
        if tool["type"] == tool_type:
            return tool
    return None

async def analyze_node_stream(state: AgentState) -> str:
    """
    用于生成工具调用 JSON 的节点。流式内容只取最后一段完整内容。
    返回 LLM 输出的完整 JSON 字符串。
    """
    logger.info("[react_stream_agent] analyze_node_stream: analyzing message", messages=state.messages, tool_results=getattr(state, 'tool_results', None))
    model = ChatSparkLLM(
        streaming=True,
        spark_app_id=os.getenv("APP_ID"),
        spark_api_secret=os.getenv("API_SECRET"),
        spark_api_key=os.getenv("API_KEY"),
        spark_llm_domain="4.0Ultra",
        temperature=0,
        request_timeout=200
    )
    filtered_messages = [msg for msg in state.messages if isinstance(msg, (HumanMessage, AIMessage))]
    if getattr(state, "tool_results", None):
        tool_result_str = json.dumps(state.tool_results, ensure_ascii=False)
        tool_msg = AIMessage(content=f"工具调用结果: {tool_result_str}")
        filtered_messages = filtered_messages + [tool_msg]
    tool_results_str = ""
    if getattr(state, "tool_results", None):
        tool_results_list = []
        for tool_result in state.tool_results:
            tool_type = tool_result.get("type", "")
            result = tool_result.get("result", "")
            tool_results_list.append(f"[{tool_type}] {result}")
        tool_results_str = "\n".join(tool_results_list)
    prompt_str = SYSTEM_PROMPT_TEMPLATE.format(
        tool=get_tool_prompt(),
        tool_results=tool_results_str
    )
    sys_msg = SystemMessage(content=prompt_str)
    last_content = ""
    # model.stream 是同步生成器
    for chunk in model.stream([sys_msg, *filtered_messages]):
        content = getattr(chunk, "content", str(chunk))
        last_content += content
        await asyncio.sleep(0)  # 让出事件循环
    return last_content

async def tool_router(state: AgentState) -> AgentState:
    logger.info("[react_stream_agent] tool_router: dispatching tool calls", tool_calls=getattr(state, 'tool_calls', None))
    if not getattr(state, "tool_calls", None):
        return state
    tool_results = []
    for tool_call in state.tool_calls:
        tool_type = tool_call.get("type")
        params = tool_call.get("params")
        args = tool_call.get("args")
        if params and isinstance(params, dict):
            task = params.get("task")
        elif args and isinstance(args, list) and len(args) > 0:
            task = args[0]
        else:
            task = getattr(state, "task", None)
            if task is None:
                human_messages = [msg for msg in state.messages if hasattr(msg, 'content') and msg.__class__.__name__ == 'HumanMessage']
                if human_messages:
                    task = human_messages[-1].content
        if tool_type == "date":
            tool_node = create_current_date_query_node()
            logger.info("[tool_router] calling tool", tool_type=tool_type, task=task)
            result = await tool_node({"task": task})
            logger.info("[tool_router] tool result", tool_type=tool_type, result=result)
            tool_results.append({"type": tool_type, "result": result})
            print(f"[DEBUG][tool_router] Tool call result: type={tool_type}, result={result}")
        elif tool_type == "search":
            tool_node = create_search_query_node()
            logger.info("[tool_router] calling tool", tool_type=tool_type, task=task)
            result = await tool_node({"task": task})
            tool_results.append({"type": tool_type, "result": result})
            print(f"[DEBUG][tool_router] Tool call result: type={tool_type}, result={result}")
        elif tool_type == "text_to_sql":
            tool_node = create_text_to_sql_node()
            user_id = getattr(state, "user", None)
            logger.info("[tool_router] calling tool", tool_type=tool_type, task=task, user_id=user_id)
            result = await tool_node({"task": task, "user_id": user_id})
            tool_results.append({"type": tool_type, "result": result})
        else:
            logger.warning("[react_stream_agent] tool_router: unknown tool type", tool_type=tool_type)
            tool_results.append({"type": tool_type, "result": None, "error": "Unknown tool type"})
    return state.model_copy(update={"tool_results": tool_results})

async def stream_final_answer(state: AgentState) -> AsyncGenerator[str, None]:
    """
    汇聚工具结果后，流式输出最终答案。
    """
    model = ChatSparkLLM(
        streaming=True,
        spark_app_id=os.getenv("APP_ID"),
        spark_api_secret=os.getenv("API_SECRET"),
        spark_api_key=os.getenv("API_KEY"),
        spark_llm_domain="4.0Ultra",
        temperature=0,
        request_timeout=200
    )
    tool_results_str = ""
    if getattr(state, "tool_results", None):
        tool_results_list = []
        for tool_result in state.tool_results:
            tool_type = tool_result.get("type", "")
            result = tool_result.get("result", "")
            tool_results_list.append(f"[{tool_type}] {result}")
        tool_results_str = "\n".join(tool_results_list)
    # 获取最新一条用户消息（HumanMessage）作为query
    user_messages = [msg for msg in state.messages if msg.__class__.__name__ == 'HumanMessage']
    query_content = user_messages[-1].content if user_messages else ''
    sys_prompt = SUMMARY_PROMPT_TEMPLATE.format(
        query=query_content, 
        tool_results=tool_results_str)
    sys_msg = SystemMessage(content=sys_prompt)
    filtered_messages = [msg for msg in state.messages if isinstance(msg, (HumanMessage, AIMessage))]
    # model.stream 是同步生成器
    for chunk in model.stream([sys_msg, *filtered_messages]):
        content = getattr(chunk, "content", str(chunk))
        yield content
        await asyncio.sleep(0)  # 让出事件循环

async def stream_invoke(message: str, user: Any, conversation_id: str) -> AsyncGenerator[str, None]:
    """
    外部调用入口：流式执行 React Agent 推理链路
    1. analyze_node_stream 生成工具调用 JSON
    2. 解析 tool_calls，调用 tool_router 汇聚所有工具结果
    3. 用工具结果和原 query，流式输出最终答案
    """
    try:
        logger.info("[react_stream_agent] stream_invoke", message=message, conversation_id=conversation_id)
        # 保证 state 为 AgentState 实例
        state = AgentState(messages=[HumanMessage(content=message)], user=user)
        # 1. 生成工具调用 JSON
        llm_json = await analyze_node_stream(state)
        # 2. 解析 tool_calls
        try:
            import re
            llm_json_clean = llm_json.strip()
            # 匹配 ```json ... ``` 或 ``` ... ```
            codeblock_match = re.match(r"^```(?:json)?\s*([\s\S]*?)\s*```$", llm_json_clean)
            if codeblock_match:
                llm_json_clean = codeblock_match.group(1).strip()
            parsed = json.loads(llm_json_clean)
            tool_calls = parsed.get("tool_calls", [])
            state = state.model_copy(update={
                "tool_calls": tool_calls,
                "task": parsed.get("task", ""),
                "steps": parsed.get("steps", [])
            })
        except Exception as e:
            logger.error("[react_stream_agent] JSON parse error", error=str(e), raw=llm_json)
            yield "[ERROR] LLM输出无法解析为JSON: " + str(e)
            return
        # 3. 工具调用
        state = await tool_router(state)
        # 4. 汇聚工具结果，流式输出最终答案
        async for chunk in stream_final_answer(state):
            # logger.info("[final answer]", chunk=chunk)
            yield chunk
    except Exception as e:
        logger.error("[react_stream_agent] stream_invoke error", error=str(e))
        yield "[ERROR] " + str(e)
