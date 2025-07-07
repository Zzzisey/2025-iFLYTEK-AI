from pydantic import BaseModel, Field
from dataclasses import dataclass, field
from typing import Annotated, Literal, TypedDict, List, Any, Optional
from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages


from langchain_core.messages import ToolCall

class RouterOutput(TypedDict):
    logic: str
    type: Literal["irrelevant_query", "general_query", "complex_query","image_query","file_query"]
    question: str = field(default_factory=str)


@dataclass(kw_only=True)
class InputState:
    """输入是agent的历史消息记录"""
    messages: Annotated[list[AnyMessage], add_messages]


@dataclass(kw_only=True)
class AgentState(InputState):
    """State of the retrieval graph / agent."""
    router: RouterOutput = field(default_factory=lambda: RouterOutput(type="general-query", logic=""))
    steps: list[str] = field(default_factory=list)
    """Populated by the retriever. This is a list of documents that the agent can reference."""
    question: str = field(default_factory=str) 
    answer: str = field(default_factory=str)  


class ToolSelectionInputState(TypedDict):
    """The input state for the Tool Selection node."""
    question: str
    parent_task: str
    context: Any


class ToolSelectionOutputState(TypedDict):
    tool_selection_task: str
    tool_call: Optional[ToolCall]
    steps: List[str]


