"""ReAct Agent to process messages with tool calls."""

import copy
import os
from typing import Literal
from app.core.config import settings
from langchain_core.messages import (
    SystemMessage,
    ToolMessage,
    trim_messages,
)
from langchain_core.runnables import RunnableConfig
from langgraph.graph import (
    END,
    StateGraph,
)
from langgraph.graph.state import CompiledStateGraph
from langchain_core.prompts import ChatPromptTemplate
from app.schemas.agent import (
    AgentState
)
from langchain_community.chat_models import ChatSparkLLM
from .prompt import TOOL_SELECTION_SYSTEM_PROMPT,SYSTEM_PROMPT_TEMPLATE
from .tools.cypher_tool import CypherTool
from .tools.graphrag_tool import GraphragTool
tools = [
    GraphragTool.tool(),
]
model = ChatSparkLLM(
    spark_app_id="3a903efd",
    model_name="max-32k",
    api_secret=os.getenv("API_SECRET"),
    api_key=os.getenv("API_KEY"),
    temperature=0.2,
).bind_tools(tools)

tools_by_name = {tool.name: tool for tool in tools}

# Define our tool node
async def tool_node(state: AgentState) -> AgentState:
    """处理最后一条消息中的工具调用"""
    outputs = []
    for tool_call in state.messages[-1].tool_calls:
        tool_result = await tools_by_name[tool_call["name"]].ainvoke(tool_call["args"])
        outputs.append(
            ToolMessage(
                content=tool_result,
                name=tool_call["name"],
                tool_call_id=tool_call["id"],
            )
        )
    return {"messages": outputs}


async def call_model(state: AgentState,config: RunnableConfig) -> AgentState:
    """使用系统提示和工具调用来调用模型"""
    system_prompt = SystemMessage(
        SYSTEM_PROMPT_TEMPLATE.format(
            user=state.user
        )
    )

    trimmed_messages = trim_messages(
        copy.deepcopy(state.messages),
        strategy="last",
        token_counter=model,
        max_tokens=2000,
        start_on="human",
        include_system=False,
        allow_partial=False,
    )

    response = await model.ainvoke([system_prompt] + trimmed_messages, config)
    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal["end", "continue"]:
    """根据是否有调用tool，决定下一个节点"""
    if not state.messages[-1].tool_calls:
        return "end"
    else:
        return "continue"


def build_workflow() -> CompiledStateGraph:

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)

    workflow.set_entry_point("agent")
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "continue": "tools",
            "end": END,
        },
    )

    workflow.add_edge("tools", "agent")

    return workflow.compile()


react_agent = build_workflow()
