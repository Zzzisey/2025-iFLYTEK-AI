from pydantic import BaseModel, Field
from typing import Annotated, Literal, List, Any, Optional
from langchain_core.messages import AnyMessage, ToolCall
from langgraph.graph import add_messages


class RouterOutput(BaseModel):
    logic: Optional[str] = None
    type: Optional[Literal["irrelevant_query", "general_query", "complex_query", "image_query", "file_query"]] = None
    question: Optional[str] = None


class AgentState(BaseModel):
    """
    Unified state for all agent graphs (main_agent, react_agent, etc).
    All fields needed by any node/graph should be included here.
    """
    # Conversation history (append-only, managed by LangGraph)
    messages: Annotated[List[AnyMessage], add_messages] = Field(default_factory=list)
    # Routing output (for main_agent)
    router: Optional[RouterOutput] = None
    # Steps taken (for tool chains, etc)
    steps: List[str] = Field(default_factory=list)
    # User's question (current turn)
    question: Optional[str] = None
    # Final answer (for all agents, with or without tool_call)
    answer: Optional[str] = None
    # Tool calls requested by LLM (for react agent)
    tool_calls: Optional[List[dict[str, Any]]] = None
    # Tool call results (for react agent)
    tool_results: Optional[List[Any]] = None
    # User info (optional, for context)
    user: Optional[str] = None


class ToolSelectionInputState(BaseModel):
    question: str
    context: Any


class ToolSelectionOutputState(BaseModel):
    tool_selection_task: str
    tool_call: Optional[ToolCall] = None
    steps: List[str] = Field(default_factory=list)


