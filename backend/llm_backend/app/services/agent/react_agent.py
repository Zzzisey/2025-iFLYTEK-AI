"""
React Agent 实现模块

这个模块实现了一个基于 LangGraph 的 React Agent，支持多轮工具调用和推理。
React Agent 的核心思想是让 LLM 能够：
1. 分析用户输入，决定是否需要调用工具
2. 调用相应的工具获取信息
3. 基于工具结果继续推理，直到生成最终答案

主要组件：
- 工具注册表：定义可用的工具及其描述
- 分析节点：LLM 推理和决策
- 工具路由节点：分发和执行工具调用
- 状态图：定义工作流程
"""

from langgraph.graph.state import StateGraph, CompiledStateGraph
from langchain_community.chat_models import ChatSparkLLM
from langchain.output_parsers import PydanticOutputParser
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from .component.simple_tool import create_current_date_query_node
from .component.search_tool import create_search_query_node
from .prompt import SYSTEM_PROMPT_TEMPLATE
from app.core.config import settings
from app.schemas.agent import AgentState
import structlog
import json
from langgraph.graph import END
import os
import re
from dotenv import load_dotenv
load_dotenv() 
# 配置结构化日志记录器
logger = structlog.get_logger(__name__)

# 工具注册表 - 定义系统中可用的工具及其描述
# 每个工具包含类型、描述和参数信息，用于生成系统提示词
TOOL_REGISTRY = [
    {
        "type": "date",  # 工具类型标识符
        "description": "获取当前日期。",  # 工具功能描述
    },
    {
        "type": "search",  # 工具类型标识符
        "description": "查询网络实时信息。",  # 工具功能描述
    }
]

def get_tool_prompt():
    """
    生成工具列表的字符串，用于注入到系统提示词中。
    
    Returns:
        str: 格式化的工具列表字符串，用于系统提示词
    """
    return "\n".join([
        f"- {tool['type']}: {tool['description']}" for tool in TOOL_REGISTRY
    ])

def get_tool_by_type(tool_type: str):
    """
    根据工具类型查找工具注册表，返回对应工具信息。
    
    Args:
        tool_type (str): 要查找的工具类型
        
    Returns:
        dict: 工具信息字典，如果未找到则返回 None
    """
    for tool in TOOL_REGISTRY:
        if tool["type"] == tool_type:
            return tool
    return None

async def analyze_node(state: AgentState) -> AgentState:
    """
    主要分析节点 - React Agent 的核心推理组件
    只从LLM输出中提取steps、task、answer、tool_calls字段并更新AgentState，忽略messages和user字段。
    """
    logger.info("[react_agent] analyze_node: analyzing message", messages=state.messages, tool_results=state.tool_results)

    model = ChatSparkLLM(
        spark_app_id=os.getenv("APP_ID"),
        spark_api_secret=os.getenv("API_SECRET"),
        spark_api_key=os.getenv("API_KEY"),
        spark_llm_domain="4.0Ultra",
        temperature=0,
        request_timeout=200
    )

    filtered_messages = [msg for msg in state.messages if isinstance(msg, (HumanMessage, AIMessage))]
    if state.tool_results:
        tool_result_str = json.dumps(state.tool_results, ensure_ascii=False)
        tool_msg = AIMessage(content=f"工具调用结果: {tool_result_str}")
        filtered_messages = filtered_messages + [tool_msg]

    # 构建 tool_results 字符串
    tool_results_str = ""
    if state.tool_results:
        # 只取每个工具的 result 字段，拼接为字符串
        tool_results_list = []
        for tool_result in state.tool_results:
            tool_type = tool_result.get("type", "")
            result = tool_result.get("result", "")
            tool_results_list.append(f"[{tool_type}] {result}")
        tool_results_str = "\n".join(tool_results_list)
    else:
        tool_results_str = ""

    prompt_str = SYSTEM_PROMPT_TEMPLATE.format(
        tool=get_tool_prompt(),
        tool_results=tool_results_str
    )
    sys_msg = SystemMessage(content=prompt_str)

    output = await model.ainvoke([sys_msg, *filtered_messages])
    print("[DEBUG] LLM原始输出:", output.content)

    def extract_fields(parsed):
        # 只提取steps、task、answer、tool_calls
        return {
            "steps": parsed.get("steps", []),
            "task": parsed.get("task"),
            "answer": parsed.get("answer"),
            "tool_calls": parsed.get("tool_calls"),
        }

    try:
        content = output.content.strip()
        if content.startswith("```"):
            content = content[3:].lstrip()
            first_newline = content.find('\n')
            if first_newline != -1 and first_newline < 10:
                maybe_lang = content[:first_newline].strip().lower()
                if maybe_lang in ("json", "python"):
                    content = content[first_newline+1:].lstrip()
            if content.endswith("```"):
                content = content[:-3].rstrip()
        # 尝试直接解析为 JSON
        parsed = json.loads(content)
        update_fields = extract_fields(parsed)
        logger.info("[react_agent] analyze_node: parsed fields", **update_fields)
        # 追加 AI 消息到 messages
        ai_msg = AIMessage(content=update_fields.get("answer") or output.content)
        new_messages = state.messages + [ai_msg]
        return state.model_copy(update={**update_fields, "messages": new_messages})
    except Exception as e:
        logger.error("[react_agent] analyze_node: failed to parse output", error=str(e), raw_output=output.content)
        print("[DEBUG] LLM原始输出:", output.content)
        try:
            json_strs = re.findall(r'\{[\s\S]*\}', output.content)
            if json_strs:
                parsed = json.loads(json_strs[0])
                update_fields = extract_fields(parsed)
                ai_msg = AIMessage(content=update_fields.get("answer") or output.content)
                new_messages = state.messages + [ai_msg]
                return state.model_copy(update={**update_fields, "messages": new_messages})
            else:
                ai_msg = AIMessage(content=output.content)
                new_messages = state.messages + [ai_msg]
                return state.model_copy(update={"answer": output.content, "tool_calls": None, "messages": new_messages})
        except Exception as e2:
            logger.error("[react_agent] analyze_node: regex parse also failed", error=str(e2), raw_output=output.content)
        ai_msg = AIMessage(content="[格式错误] LLM输出无法解析为JSON，请优化prompt或检查LLM输出。")
        new_messages = state.messages + [ai_msg]
        return state.model_copy(update={"answer": "[格式错误] LLM输出无法解析为JSON，请优化prompt或检查LLM输出。", "tool_calls": None, "messages": new_messages})

async def tool_router(state: AgentState) -> AgentState:
    """
    工具路由节点 - 负责分发和执行工具调用
    
    功能：
    1. 根据 tool_calls 分发到对应的工具节点
    2. 收集所有工具调用结果，合并进 state
    3. 支持多工具并行调用
    
    Args:
        state (AgentState): 当前代理状态，包含待执行的工具调用
        
    Returns:
        AgentState: 更新后的代理状态，包含工具调用结果
    """
    logger.info("[react_agent] tool_router: dispatching tool calls", tool_calls=state.tool_calls)
    
    # 如果没有工具调用，直接返回当前状态
    if not state.tool_calls:
        return state
    
    tool_results = []
    
    # 遍历所有工具调用
    for tool_call in state.tool_calls:
        tool_type = tool_call.get("type")
        params = tool_call.get("params")
        args = tool_call.get("args")
        if params and isinstance(params, dict):
            task = params.get("task")
        elif args and isinstance(args, list) and len(args) > 0:
            task = args[0]
        else:
            # 兜底：用 state.task，如果还是 None，就用用户最后一次的提问
            task = state.task
            if task is None:
                # 从消息中找最后一个 HumanMessage
                human_messages = [msg for msg in state.messages if hasattr(msg, 'content') and msg.__class__.__name__ == 'HumanMessage']
                if human_messages:
                    task = human_messages[-1].content   
        
        # 根据工具类型分发到对应的工具节点
        if tool_type == "date":
            # 创建日期查询工具节点
            tool_node = create_current_date_query_node()
            result = await tool_node({"task": task})
            tool_results.append({"type": tool_type, "result": result})
            
        elif tool_type == "search":
            # 创建搜索工具节点
            tool_node = create_search_query_node()
            result = await tool_node({"task": task})
            tool_results.append({"type": tool_type, "result": result})
            
        else:
            # 未知工具类型的处理
            logger.warning("[react_agent] tool_router: unknown tool type", tool_type=tool_type)
            tool_results.append({"type": tool_type, "result": None, "error": "Unknown tool type"})
    
    # 返回更新后的状态，包含工具调用结果
    return state.model_copy(update={"tool_results": tool_results})

def build_react_agent_graph() -> CompiledStateGraph:
    """
    构建 React Agent 的 LangGraph 工作流
    
    工作流程：
    1. analyze_node: 分析用户输入，判断是否需要工具调用或已生成最终答案
    2. tool_router: 分发工具调用，支持多轮工具链路
    3. 条件路由：根据是否有工具调用决定下一步流程
    
    Returns:
        CompiledStateGraph: 编译后的状态图，可以直接执行
    """
    # 创建状态图，使用 AgentState 作为状态类型
    sg = StateGraph(AgentState)
    
    # 添加节点
    sg.add_node("analyze_node", analyze_node)
    sg.add_node("tool_router", tool_router)
    
    # 定义条件路由函数
    # analyze_node 的输出决定下一步：
    # - 如果有 tool_calls，转到 tool_router
    # - 如果没有 tool_calls，结束流程
    def analyze_cond(state: AgentState):
        if getattr(state, "tool_calls", None):
            return "tool_router"
        else:
            return "END"  # 结束流程
    
    # 添加条件边：从 analyze_node 根据条件路由到不同节点
    sg.add_conditional_edges("analyze_node", analyze_cond, {"tool_router": "tool_router", "END": END})
    
    # 添加边：tool_router 后回到 analyze_node（支持多轮工具调用）
    sg.add_edge("tool_router", "analyze_node")
    
    # 设置入口点
    sg.set_entry_point("analyze_node")
    
    # 编译并返回状态图
    return sg.compile()

# 创建 React Agent 实例
react_agent = build_react_agent_graph()
