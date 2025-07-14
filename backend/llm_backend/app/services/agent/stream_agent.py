"""Stream-enabled AgentGraph for streaming LLM responses node-by-node.

This agent is designed for streaming output, avoiding double-generation of responses.
"""
import os
import traceback


from typing import Any, Dict, List, AsyncGenerator
import structlog
from pathlib import Path
from langchain.output_parsers import PydanticOutputParser
from langchain.schema import (
    AIMessage,
    HumanMessage,
    SystemMessage,
)
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import (
    BaseMessage,
    trim_messages,
)
from langchain_community.chat_models import ChatSparkLLM
from ...schemas.agent import (
    RouterOutput,
    AgentState,
)
from . import prompt
from .react_stream_agent import stream_invoke as react

logger = structlog.get_logger(__name__)
from dotenv import load_dotenv
load_dotenv() 

class StreamAgentGraph:
    def __init__(self):
        logger.info("初始化StreamAgentGraph")
        self.model = ChatSparkLLM(
            streaming=True,
            spark_app_id=os.getenv("APP_ID"),
            spark_api_secret=os.getenv("API_SECRET"),
            spark_api_key=os.getenv("API_KEY"),
            spark_llm_domain="4.0Ultra",
            temperature=0.2,
            request_timeout=120,
        )
        logger.info("StreamAgentGraph成功初始化")

    async def route_message(self, state: AgentState) -> RouterOutput:
        """
        路由分类，直接返回 RouterOutput
        """
        try:
            logger.info("Routing message", message_content=state.messages[-1].content)
            output_parser = PydanticOutputParser(pydantic_object=RouterOutput)
            filtered_messages = self._prepare_messages_for_model(state.messages)
            output = await self.model.ainvoke(
                [
                    SystemMessage(
                        content=prompt.ROUTER_SYSTEM_PROMPT.format(
                            format_instructions=output_parser.get_format_instructions(),
                        )
                    ),
                    *filtered_messages,
                ]
            )
            try:
                output = output_parser.parse(output.content)
            except OutputParserException as e:
                logger.error("Error parsing output", error=e, traceback=traceback.format_exc())
                for route in ["irrelevant_query", "general_query", "complex_query", "image_query", "file_query"]:
                    if route in output.content:
                        output = RouterOutput(type=route)
                        break
            logger.info("Message routed successfully", router_result=output.type)
            return output
        except Exception as e:
            logger.error("Error routing message", error=e, traceback=traceback.format_exc())
            raise

    @staticmethod
    def router_condition(router: RouterOutput) -> str:
        _type = router.type
        if _type == "irrelevant_query":
            return "static_irrelevant_reply"
        elif _type == "general_query":
            return "non_tool_calls_reply"
        elif _type == "complex_query":
            return "tool_calls_reply"
        else:
            return "non_tool_calls_reply"

    @staticmethod
    async def static_irrelevant_reply(state: AgentState) -> AsyncGenerator[str, None]:
        yield "不好意思，我只会与求职相关的问题~"

    async def non_tool_calls_reply(self, state: AgentState) -> AsyncGenerator[str, None]:
        output_parser = PydanticOutputParser(pydantic_object=AgentState)
        filtered_messages = self._prepare_messages_for_model(state.messages)
        # 直接用流式输出
        stream = self.model.stream(
            [
                SystemMessage(
                    content=prompt.GENERAL_QUERY_SYSTEM_PROMPT.format(
                        format_instructions=output_parser.get_format_instructions()
                    )
                ),
                *filtered_messages,
            ]
        )
        import asyncio
        for chunk in stream:
            content = getattr(chunk, "content", str(chunk))
            yield content
            await asyncio.sleep(0)

    def _prepare_messages_for_model(self, messages: List[BaseMessage]) -> List[BaseMessage]:
        trimmed_messages = trim_messages(
            messages,
            strategy="last",
            token_counter=self.model,
            max_tokens=1000,
            start_on="human",
            include_system=False,
            allow_partial=False,
        )
        return [msg for msg in trimmed_messages if isinstance(msg, HumanMessage) or isinstance(msg, AIMessage)]

    async def stream_invoke(self, message: str, user: Any, conversation_id: str) -> AsyncGenerator[str, None]:
        """
        Stream the agent graph for a specific conversation (thread).
        """
        try:
            logger.info("Streaming agent graph", message=message, conversation_id=conversation_id)
            # 保证 state 为 AgentState 实例
            state = AgentState(messages=[HumanMessage(content=message)], user=user)
            # 2. 路由
            router_output = await self.route_message(state)
            # 3. 跳转到对应节点并流式输出
            node = self.router_condition(router_output)
            if node == "static_irrelevant_reply":
                async for chunk in self.static_irrelevant_reply(state):
                    yield chunk
            elif node == "non_tool_calls_reply":
                async for chunk in self.non_tool_calls_reply(state):
                    yield chunk
            elif node == "tool_calls_reply":
                message = state.messages[0].content if state.messages else ""
                user = getattr(state, "user", None)
                conversation_id = getattr(state, "conversation_id", None)
                async for chunk in react(message, user, conversation_id):
                    yield chunk
            else:
                yield "[ERROR] Unknown node type."
        except Exception as e:
            logger.error("Error in stream_invoke", error=e, traceback=traceback.format_exc())
            yield "[ERROR] " + str(e) 