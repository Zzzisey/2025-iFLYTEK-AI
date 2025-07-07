from langgraph.graph.state import StateGraph, CompiledStateGraph
from langchain_community.chat_models import ChatSparkLLM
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
from langgraph.graph import add_messages
import os
logger = structlog.get_logger(__name__)

# 用 TypedDict + Annotated + add_messages 定义 State
class ReactAgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]  # 对话历史消息
    tool_calls: Optional[List[Dict[str, Any]]]            # 工具调用请求，类型为字典列表，存储LLM推理后需要调用的工具及其参数
    tool_results: Optional[List[Any]]                     # 工具调用结果
    final_answer: Optional[str]                           # 最终答案
    steps: List[str]                                      # 工具链路步骤
    question: str                                         # 用户问题
    user: Optional[str]                                   # 用户标识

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

async def analyze_node(state: ReactAgentState) -> ReactAgentState:
    """
    主要分析节点：
    1. 组装系统提示词和历史消息，调用LLM。
    2. 解析LLM输出，判断是否需要工具调用或已生成最终答案。
    """
    logger.info("[react_agent] analyze_node: analyzing message", messages=state["messages"], tool_results=state.get("tool_results"))
    model = ChatSparkLLM(
        spark_app_id=os.getenv("APP_ID"),
        api_secret=os.getenv("API_SECRET"),
        model_name="max-32k",
        api_key=os.getenv("API_KEY"),
        temperature=0.2,
    )
    filtered_messages = [msg for msg in state["messages"] if isinstance(msg, (HumanMessage, AIMessage))]
    # 如果有tool_results，将其合并进messages，供LLM参考
    if state.get("tool_results"):
        tool_result_str = json.dumps(state["tool_results"], ensure_ascii=False)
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
            return {
                **state,
                "tool_calls": parsed["tool_calls"],  # 将LLM输出的工具调用请求写入state，供后续tool_router处理
                "final_answer": None
            }
        # 如果LLM输出包含final_answer或answer，说明已生成最终答案
        elif "final_answer" in parsed or "answer" in parsed:
            final_answer = parsed.get("final_answer") or parsed.get("answer")
            logger.info("[react_agent] analyze_node: final_answer detected", final_answer=final_answer)
            return {
                **state,
                "final_answer": final_answer,
                "tool_calls": None
            }
        else:
            logger.warning("[react_agent] analyze_node: unknown LLM output structure", output=output.content)
            return {
                **state,
                "final_answer": output.content,
                "tool_calls": None
            }
    except Exception as e:
        logger.error("[react_agent] analyze_node: failed to parse output", error=str(e), raw_output=output.content)
        return {
            **state,
            "final_answer": output.content,
            "tool_calls": None
        }

async def tool_router(state: ReactAgentState) -> ReactAgentState:
    """
    工具路由节点：
    1. 根据tool_calls分发到对应的工具节点。
    2. 收集所有工具调用结果，合并进state。
    """
    logger.info("[react_agent] tool_router: dispatching tool calls", tool_calls=state.get("tool_calls"))
    if not state.get("tool_calls"):
        return state
    tool_results = []
    for tool_call in state["tool_calls"]:
        tool_type = tool_call.get("type")
        params = tool_call.get("params", {})
        # 工具类型分发
        if tool_type == "attach real date":
            tool_node = create_current_date_query_node()
            result = await tool_node({"task": state["question"], "steps": state["steps"]})
            tool_results.append({"type": tool_type, "result": result})
        elif tool_type == "attach internal job detail":
            tool_node = create_graphrag_query_node()
            result = await tool_node({"task": state["question"], "steps": state["steps"]})
            tool_results.append({"type": tool_type, "result": result})
        else:
            logger.warning("[react_agent] tool_router: unknown tool type", tool_type=tool_type)
            tool_results.append({"type": tool_type, "result": None, "error": "Unknown tool type"})
    return {
        **state,
        "tool_results": tool_results
    }

def build_react_agent_graph() -> CompiledStateGraph:
    """
    构建React Agent的LangGraph工作流：
    - analyze_node: 判断是否需要工具调用或已生成最终答案
    - tool_router: 分发工具调用，支持多轮工具链路
    """
    sg = StateGraph(ReactAgentState)
    sg.add_node("analyze_node", analyze_node)
    sg.add_node("tool_router", tool_router)
    # analyze_node: tool_calls->tool_router, final_answer->END
    def analyze_cond(state: ReactAgentState):
        if state.get("tool_calls"):
            return "tool_router"
        else:
            return "END"  # fallback
    sg.add_conditional_edges("analyze_node", analyze_cond, {"tool_router": "tool_router", "END": END})
    # tool_router后回到analyze_node（支持多轮工具调用）
    sg.add_edge("tool_router", "analyze_node")
    sg.set_entry_point("analyze_node")
    return sg.compile()

react_agent = build_react_agent_graph()
