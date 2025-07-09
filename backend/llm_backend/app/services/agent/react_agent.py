from langgraph.graph.state import StateGraph, CompiledStateGraph
from sparkai.llm.llm import ChatSparkLLM
from langchain.output_parsers import PydanticOutputParser
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from .component.simple_tool import create_current_date_query_node
from .component.graphrag_tool import create_graphrag_query_node
from .prompt import SYSTEM_PROMPT_TEMPLATE
from app.core.config import settings
from app.schemas.agent import AgentState
import structlog
import json
from langgraph.graph import END
import os
import re
logger = structlog.get_logger(__name__)

# 工具注册表，定义可用工具及其描述
TOOL_REGISTRY = [
    {
        "type": "attach real date",
        "description": "获取当前日期。",
        "params": []
    },
    {
        "type": "attach internal job detail",
        "description": "查询岗位内部信息。",
        "params": []
    }
]

def get_tool_prompt():
    """
    生成工具列表的字符串，用于注入到系统提示词中。
    """
    return "\n".join([
        f"- {tool['type']}: {tool['description']}" for tool in TOOL_REGISTRY
    ])

def get_tool_by_type(tool_type: str):
    """
    根据工具类型查找工具注册表，返回对应工具信息。
    """
    for tool in TOOL_REGISTRY:
        if tool["type"] == tool_type:
            return tool
    return None

async def analyze_node(state: AgentState) -> AgentState:
    """
    主要分析节点：
    1. 组装系统提示词和历史消息，调用LLM。
    2. 解析LLM输出，判断是否需要工具调用或已生成最终答案。
    """
    logger.info("[react_agent] analyze_node: analyzing message", messages=state.messages, tool_results=state.tool_results)
    model = ChatSparkLLM(
            spark_app_id=os.getenv("APP_ID"),
            spark_api_secret=os.getenv("API_SECRET"),
            spark_api_key=os.getenv("API_KEY"),
            spark_llm_domain="4.0Ultra",
            temperature=0.2,
            request_timeout=120
        )
    filtered_messages = [msg for msg in state.messages if isinstance(msg, (HumanMessage, AIMessage))]
    # 如果有tool_results，将其合并进messages，供LLM参考
    if state.tool_results:
        tool_result_str = json.dumps(state.tool_results, ensure_ascii=False)
        tool_msg = AIMessage(content=f"工具调用结果: {tool_result_str}")
        filtered_messages = filtered_messages + [tool_msg]
    output_parser = PydanticOutputParser(pydantic_object=AgentState)
    prompt_str = SYSTEM_PROMPT_TEMPLATE.format(
        tool=get_tool_prompt(),
        format_instructions=output_parser.get_format_instructions()
    )
    sys_msg = SystemMessage(content=prompt_str)
    output = await model.ainvoke([sys_msg, *filtered_messages])
    try:
        parsed = json.loads(output.content)
        # tool_calls 是LLM输出的一个字段，通常为一个字典列表，表示LLM推理后建议调用的工具及其参数。
        # 例如: [{"type": "attach real date", "params": {...}}, ...]
        # 判断方式：只要parsed字典中存在tool_calls字段且其为非空列表，即认为需要工具调用。
        if "tool_calls" in parsed and parsed["tool_calls"]:
            logger.info("[react_agent] analyze_node: tool_calls detected", tool_calls=parsed["tool_calls"])
            return state.model_copy(update={"tool_calls": parsed["tool_calls"], "answer": ""})
        else:
            logger.warning("[react_agent] analyze_node: unknown LLM output structure", output=output.content)
            return state.model_copy(update={"answer": output.content, "tool_calls": None})
    except Exception as e:
        logger.error("[react_agent] analyze_node: failed to parse output", error=str(e), raw_output=output.content)
        print("[DEBUG] LLM原始输出:", output.content)
        # 尝试用正则提取JSON
        try:
            json_strs = re.findall(r'\{[\s\S]*\}', output.content)
            if json_strs:
                parsed = json.loads(json_strs[0])
                if "tool_calls" in parsed and parsed["tool_calls"]:
                    return state.model_copy(update={"tool_calls": parsed["tool_calls"], "answer": ""})
                else:
                    return state.model_copy(update={"answer": output.content, "tool_calls": None})
        except Exception as e2:
            logger.error("[react_agent] analyze_node: regex parse also failed", error=str(e2), raw_output=output.content)
        # 兜底：返回标准格式错误响应
        return state.model_copy(update={"answer": "[格式错误] LLM输出无法解析为JSON，请优化prompt或检查LLM输出。", "tool_calls": None})

async def tool_router(state: AgentState) -> AgentState:
    """
    工具路由节点：
    1. 根据tool_calls分发到对应的工具节点。
    2. 收集所有工具调用结果，合并进state。
    """
    logger.info("[react_agent] tool_router: dispatching tool calls", tool_calls=state.tool_calls)
    if not state.tool_calls:
        return state
    tool_results = []
    for tool_call in state.tool_calls:
        tool_type = tool_call.get("type")
        params = tool_call.get("params", {})
        # 工具类型分发
        if tool_type == "attach real date":
            tool_node = create_current_date_query_node()
            result = await tool_node({"task": state.question, "steps": state.steps})
            tool_results.append({"type": tool_type, "result": result})
        elif tool_type == "attach internal job detail":
            tool_node = create_graphrag_query_node()
            result = await tool_node({"task": state.question, "steps": state.steps})
            tool_results.append({"type": tool_type, "result": result})
        else:
            logger.warning("[react_agent] tool_router: unknown tool type", tool_type=tool_type)
            tool_results.append({"type": tool_type, "result": None, "error": "Unknown tool type"})
    return state.model_copy(update={"tool_results": tool_results})

def build_react_agent_graph() -> CompiledStateGraph:
    """
    构建React Agent的LangGraph工作流：
    - analyze_node: 判断是否需要工具调用或已生成最终答案
    - tool_router: 分发工具调用，支持多轮工具链路
    """
    sg = StateGraph(AgentState)
    sg.add_node("analyze_node", analyze_node)
    sg.add_node("tool_router", tool_router)
    # analyze_node: tool_calls->tool_router, final_answer->END
    def analyze_cond(state: AgentState):
        if getattr(state, "tool_calls", None):
            return "tool_router"
        else:
            return "END"  # fallback
    sg.add_conditional_edges("analyze_node", analyze_cond, {"tool_router": "tool_router", "END": END})
    # tool_router后回到analyze_node（支持多轮工具调用）
    sg.add_edge("tool_router", "analyze_node")
    sg.set_entry_point("analyze_node")
    return sg.compile()

react_agent = build_react_agent_graph()
