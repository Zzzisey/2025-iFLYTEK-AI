"""Main agent graph.

NOTE: All thread_id references now use conversation_id, enabling multiple threads (conversations) per user.
"""

import asyncio
import os
import ssl
import traceback
from json import JSONDecodeError
from typing import (
    Any,
    Dict,
    List,
    Literal,
    Optional,
)
import websocket
from ...core import config
import structlog
from app.core.config import settings
from pathlib import Path
from asgiref.sync import sync_to_async
from langchain.output_parsers import PydanticOutputParser
from langchain.schema import (
    AIMessage,
    HumanMessage,
    SystemMessage,
)
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import (
    BaseMessage,
    messages_to_dict,
    trim_messages,
)
from langchain_community.chat_models import ChatSparkLLM
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import (
    END,
    StateGraph,
)
from langgraph.graph.state import CompiledStateGraph
from psycopg_pool import AsyncConnectionPool
from pydantic import ValidationError
from ...models import (
    User,
)
from ...schemas.agent import (
    RouterOutput,
    AgentState,
)
from .react_agent import react_agent
from . import utils
from . import prompt
from app.core.database import AsyncSessionLocal
from app.models.message import Message as MessageModel, MessageType as MessageTypeEnum
from app.models.conversation import Conversation
import datetime
from dotenv import load_dotenv

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy.future import select

router = APIRouter()
load_dotenv() 
logger = structlog.get_logger(__name__)

# @router.post("/api/v1/chat/conversation")
# async def create_conversation(request: Request):
#     try:
#         data = await request.json()
#         user_id = data.get("user_id")
#         async with AsyncSessionLocal() as session:
#             conv = Conversation(user_id=user_id)
#             session.add(conv)
#             await session.commit()
#             await session.refresh(conv)
#             return {"conversation_id": conv.id}
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"message": str(e)})

# @router.post("/api/v1/chat/message")
# async def chat_message(request: Request):
#     try:
#         data = await request.json()
#         message = data["message"]
#         user_id = data["user_id"]
#         conversation_id = int(data["conversation_id"])
#         mode = data.get("mode")
#         jobs = data.get("jobs")
#         folders = data.get("folders")

#         response = await get_graph_instance().process_message(
#             message, user_id, conversation_id, mode, jobs, folders
#         )
#         # 查询最新 AI 消息的时间戳
#         async with AsyncSessionLocal() as session:
#             result = await session.execute(
#                 select(MessageModel).where(
#                     MessageModel.conversation_id == conversation_id,
#                     MessageModel.sender == "assistant"
#                 ).order_by(MessageModel.sent_time.desc())
#             )
#             ai_msg = result.scalars().first()
#             timestamp = ai_msg.sent_time.isoformat() if ai_msg else None

#         return {"reply": response, "timestamp": timestamp}
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"message": str(e)})


class AgentGraph:

    def __init__(self):
        """初始化工具和模型"""
        logger.info("初始化AgentGraph")

        self.model = ChatSparkLLM(
            streaming=True,
            spark_app_id=os.getenv("APP_ID"),
            spark_api_secret=os.getenv("API_SECRET"),
            spark_api_key=os.getenv("API_KEY"),
            spark_llm_domain="4.0Ultra",
            temperature=0.2,
            request_timeout=120,
        )
        self.conn_pool = None
        self.checkpointer = None
        self.graph = None
        logger.info("AgentGraph成功初始化")


    async def setup(self):
        # Get the current event loop
        current_loop = asyncio.get_running_loop()
        logger.debug("Setting up agent graph in event loop", loop_id=id(current_loop))

        # Close existing resources if they exist
        if self.conn_pool is not None:
            try:
                await self.conn_pool.close()
            except Exception as e:
                logger.warning("Error closing existing connection pool", error=e)

        # Initialize the checkpointer
        self.conn_pool = await self.get_pool()
        self.checkpointer = AsyncPostgresSaver(self.conn_pool)
        await self.checkpointer.setup()

        # Build the graph
        self.graph = self.build_graph()
        logger.info("Agent graph setup completed")


    async def get_pool(self) -> AsyncConnectionPool:
        logger.info("Initializing database connection pool")
        # Get the current event loop
        current_loop = asyncio.get_running_loop()
        logger.debug("Creating connection pool in event loop", loop_id=id(current_loop))

        # Create a new connection pool in the current event loop
        conn_pool = AsyncConnectionPool(
            conninfo=settings.PSYCOPG2_DATABASE_URL,
            max_size=None,
            min_size=1,
            timeout=60,
            open=False,  # Don't open in constructor to avoid deprecation warning
            kwargs={"autocommit": True},  # Set autocommit to True to allow CREATE INDEX CONCURRENTLY
        )

        # Open the pool explicitly as recommended in the deprecation warning
        await conn_pool.open()

        return conn_pool


    async def route_message(self, state: AgentState) -> AgentState:
        """
            进行路由分类
        """
        try:
            logger.info("Routing message", message_content=state.messages[-1].content)
            output_parser = PydanticOutputParser(pydantic_object=RouterOutput)
            # logger.info("format_instructions:", instructions=output_parser.get_format_instructions())
            print("format_instructions:", output_parser.get_format_instructions())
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
                print("[DEBUG] LLM原始输出:", output.content)
                # Extract routing keywords if present in the output
                for route in ["irrelevant_query", "general_query", "complex_query","image_query","file_query"]:
                    if route in output.content:
                        output = RouterOutput(type=route)
                        break
                
            logger.info("Message routed successfully", router_result=output.type)
            return {"router": output}
        except Exception as e:
            logger.error("Error routing message", error=e, traceback=traceback.format_exc())
            raise


    @staticmethod
    def router_condition(
        state: AgentState,
    ) -> str:
        """根据state的路由分类，转到对应的节点进行处理
        """
        _type = state.router.type
        try:
            if _type == "irrelevant_query":
                logger.info("Router condition: irrelevant_query")
                return "static_irrelevant_reply"
            elif _type == "general_query":
                logger.info("Router condition: general_query")
                return "non_tool_calls_reply"
            elif _type == "complex_query":
                logger.info("Router condition: complex_query")
                return "tool_calls_reply"
            else:
                # image_query、file_query 也 fallback 到 non_tool_calls_reply
                logger.info(f"Router condition fallback: {_type}")
                return "non_tool_calls_reply"
        except Exception as e:
            logger.error("Error in router condition", error=e, traceback=traceback.format_exc())
            return "non_tool_calls_reply"


    @staticmethod
    def static_irrelevant_reply(state: AgentState) -> AgentState:
        """当路由器将查询分类为与求职不相关问题一类时，将调用该节点，回复静态内容
        """
        logger.info("Generating static not relevant reply")

        STATIC_REPLY = "不好意思，我只知道回答和求职相关的问题~"

        return {
            "messages": state.messages + [AIMessage(content=STATIC_REPLY)]
        }


    async def non_tool_calls_reply(self, state: AgentState) -> AgentState:
        logger.info("Generating non-tool calls reply")
        output_parser = PydanticOutputParser(pydantic_object=AgentState)
        filtered_messages = self._prepare_messages_for_model(state.messages)
        output = await self.model.ainvoke(
                [
                    SystemMessage(
                        content=prompt.GENERAL_QUERY_SYSTEM_PROMPT.format(
                            format_instructions=output_parser.get_format_instructions()
                        )
                    ),
                    *filtered_messages,
                ]
            )
        return {"messages": state.messages + [output]}
    

    async def image_reply(self, state: AgentState) -> AgentState:
        logger.info("Generating reply for image query")    
        image_path = config.get("configurable", {}).get("image_path", None)
        image_data = utils._compress_image(image_path)

        if not image_path or not Path(image_path).exists():
            logger.warning(f"User Upload Image Not Found: {image_path}")
            return {"messages": [AIMessage(content="抱歉，我无法查看这张图片，请重新上传。")]}
        
        api_key = os.environ.get('VISION_API_KEY')
        imageunderstanding_url = "wss://spark-api.cn-huabei-1.xf-yun.com/v2.1/image"#
        app_id = os.environ.get('APP_ID')
        api_secret = os.environ.get('VISION_API_SECRET')

        params = utils.Ws_Param(app_id,api_key,api_secret,imageunderstanding_url)
        websocket.enableTrace(False)
        ws_url = params.create_url()
        ws = websocket.WebSocketApp(ws_url, on_message=utils.on_message, on_error=utils.on_error, on_close=utils.on_close, on_open=utils.on_open)
        
        logger.info(f"generate url:{ws_url}")
        ws.appid = app_id
        ws.imagedata = image_data
        ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE})
        image_description = utils.answer
        logger.info(f"Successfully processed image and generated description")
        filtered_messages = self._prepare_messages_for_model(state.messages)
        output = await self.model.ainvoke(
            [
                SystemMessage(
                    content=prompt.GET_IMAGE_SYSTEM_PROMPT.format(image_description=image_description)
                ),
                *filtered_messages,
            ]
        )

        return {"messages": state.messages + [output]}    
            

    async def file_reply(self, state: AgentState) -> AgentState:
        pass

    def _prepare_messages_for_model(self, messages: List[BaseMessage]) -> List[BaseMessage]:
        """对历史消息进行裁剪和格式化，确保输入 LLM 的消息不过长且格式正确。

        Args:
            messages: The list of messages to prepare.

        Returns:
            List[BaseMessage]: A list of the prepared messages.
        """

        # 设定消息的格式如最大token数、开始方等
        trimmed_messages = trim_messages(
            messages,
            strategy="last",
            token_counter=self.model,
            max_tokens=200000,
            start_on="human",
            include_system=False,
            allow_partial=False,
        )
        # 只保留用户消息和ai消息
        return [msg for msg in trimmed_messages if isinstance(msg, HumanMessage) or isinstance(msg, AIMessage)]


    def build_graph(self) -> CompiledStateGraph:
        logger.info("Building agent graph")
        try:
            graph = StateGraph(AgentState)

            graph.add_node("route_message", self.route_message)
            graph.add_node("tool_calls_reply", react_agent)
            graph.add_node("non_tool_calls_reply", self.non_tool_calls_reply)
            graph.add_node("static_irrelevant_reply", self.static_irrelevant_reply)

            graph.add_conditional_edges(
                "route_message",
                self.router_condition,
                {
                    "static_irrelevant_reply": "static_irrelevant_reply",
                    "non_tool_calls_reply": "non_tool_calls_reply",
                    "tool_calls_reply": "tool_calls_reply",
                },
            )

            graph.add_edge("tool_calls_reply", END)
            graph.add_edge("non_tool_calls_reply", END)
            graph.add_edge("static_irrelevant_reply", END)

            graph.set_entry_point("route_message")

            compiled_graph = graph.compile(checkpointer=self.checkpointer)
            logger.info("Agent graph built successfully")
            return compiled_graph
        except Exception as e:
            logger.error("Error building agent graph", error=e, traceback=traceback.format_exc())
            raise

    async def invoke(self, message: str, user: Any, conversation_id: str) -> Dict[str, Any]:
        """
        Invoke the agent graph for a specific conversation (thread).

        Args:
            message: The message to process.
            user: The user who sent the message.
            conversation_id: The conversation (thread) id for this message. (str)

        Returns:
            The result of the agent graph invocation.
        """
        try:
            logger.info("Invoking agent graph", message=message, conversation_id=conversation_id)

            # Create initial state
            initial_state: AgentState = {
                "messages": [HumanMessage(content=message)],
                "user": user,
            }

            config = {
                "configurable": {
                    "thread_id": str(conversation_id),
                },
            }

            # Ensure we're in the right event loop context
            current_loop = asyncio.get_running_loop()
            logger.debug("Using event loop", loop_id=id(current_loop))

            # Invoke the graph
            result = await self.graph.ainvoke(initial_state, config)

            logger.info("Agent graph execution completed successfully")
            return result
        except RuntimeError as e:
            logger.error("Runtime error in agent graph", error=e, traceback=traceback.format_exc())
            raise
        except Exception as e:
            logger.error("Error in agent graph", error=e, traceback=traceback.format_exc())
            raise

    async def _background_add_example(self, result: Dict[str, Any]):
        """在后台线程中，将对话结果添加到评估数据集"""
        try:
            # Use the synchronous version to avoid async issues
            import threading

            def run_in_thread():
                try:
                    self.evaluator.add_example_sync(result)
                    logger.info("Successfully added example to dataset in background thread")
                except Exception as e:
                    logger.error(
                        "Error adding example to dataset in background thread",
                        error=e,
                        traceback=traceback.format_exc(),
                    )

            # Start a new thread to handle the synchronous operation
            thread = threading.Thread(target=run_in_thread)
            thread.daemon = True  # Allow the thread to exit when the main program exits
            thread.start()

            logger.info("Started background thread for adding example to dataset")
        except Exception as e:
            logger.error(
                "Error setting up background thread for adding example", error=e, traceback=traceback.format_exc()
            )

    @staticmethod
    def extract_response(result: Dict[str, Any]) -> Optional[str]:
        """提取最后一个 AI 回复的内容。"""
        try:
            messages = result.get("messages", [])
            if not messages:
                logger.warning("No messages found in agent result")
                return None

            # Find the last AI message
            for message in reversed(messages):
                if isinstance(message, BaseMessage) and not isinstance(message, HumanMessage):
                    logger.info("Extracted final response from agent output")
                    return message.content

            logger.warning("No AI message found in agent result")
            return None
        except Exception as e:
            logger.error("Error extracting response from agent output", error=e, traceback=traceback.format_exc())
            return None

    async def process_message_stream(self, message: str, user_id: int, conversation_id: int, mode: str = None, jobs: list = None, folders: list = None):
        """
        先完整跑 agent graph，拿到最终回复，再用 LLM 的 stream 方法流式输出该回复。
        """
        try:
            logger.info("Processing message (stream, agent graph first)", message=message, conversation_id=conversation_id)

            # 拼接上下文
            context = ""
            if mode == "job" and jobs:
                context = f"\n[岗位ID]: {','.join([str(j) for j in jobs])}"
            elif mode == "folder" and folders:
                context = f"\n[文件夹ID]: {','.join([str(f) for f in folders])}"

            # 1. 写入用户消息到 MySQL
            async with AsyncSessionLocal() as session:
                conv = await session.get(Conversation, conversation_id)
                if not conv:
                    raise Exception(f"Conversation {conversation_id} not found")
                user_msg = MessageModel(
                    conversation_id=conversation_id,
                    sender=str(user_id),
                    content=message,
                    message_type=MessageTypeEnum.TEXT,
                    sent_time=datetime.datetime.utcnow(),
                )
                session.add(user_msg)
                await session.commit()

            # 2. 跑完整个 agent graph，拿到最终回复
            result = await self.invoke(message + context, user_id, conversation_id)
            response = self.extract_response(result)

            if not response:
                logger.warning("No response generated for message (agent graph)")
                yield "[ERROR] Agent未生成回复。"
                return

            # 3. 用 LLM 的 stream 方法流式输出最终回复
            full_response = ""
            for chunk in (response):
                content = getattr(chunk, "content", str(chunk))
                full_response += content
                yield content

            # 4. 流式结束后写入 AI 回复到 MySQL
            if full_response:
                async with AsyncSessionLocal() as session:
                    conv = await session.get(Conversation, conversation_id)
                    if not conv:
                        raise Exception(f"Conversation {conversation_id} not found")
                    ai_msg = MessageModel(
                        conversation_id=conversation_id,
                        sender="assistant",
                        content=full_response,
                        message_type=MessageTypeEnum.TEXT,
                        sent_time=datetime.datetime.utcnow(),
                    )
                    session.add(ai_msg)
                    await session.commit()
                logger.info("Streamed message processed and saved (agent graph)", response=full_response)
            else:
                logger.warning("No response generated for streamed message (agent graph)")

        except Exception as e:
            logger.error("Error processing streamed message (agent graph)", error=e, traceback=traceback.format_exc())
            yield "[ERROR] " + str(e)

    async def process_message(self, message: str, user_id: int, conversation_id: int, mode: str = None, jobs: list = None, folders: list = None) -> Optional[str]:
        """Process a message and return just the response.

        Args:
            message: The message to process.
            user: The user who sent the message.
            conversation_id: The conversation (thread) id for this message. (str)
            mode: 分析模式
            jobs: 岗位id列表
            folders: 文件夹id列表

        Returns:
            Optional[str]: The content of the last AI message, or None if no AI message is found.

        Raises:
            Exception: If there's an error during processing.
        """
        try:
            logger.info("Processing message", message=message, conversation_id=conversation_id)

            # 拼接上下文
            context = ""
            if mode == "job" and jobs:
                context = f"\n[岗位ID]: {','.join([str(j) for j in jobs])}"
            elif mode == "folder" and folders:
                context = f"\n[文件夹ID]: {','.join([str(f) for f in folders])}"
            # global 模式 context 为空

            # 1. 写入用户消息到 MySQL
            async with AsyncSessionLocal() as session:
                # 检查 conversation 是否存在
                conv = await session.get(Conversation, conversation_id)
                if not conv:
                    raise Exception(f"Conversation {conversation_id} not found")
                user_msg = MessageModel(
                    conversation_id=conversation_id,
                    sender=str(user_id),
                    content=message,
                    message_type=MessageTypeEnum.TEXT,
                    sent_time=datetime.datetime.utcnow(),
                )
                session.add(user_msg)
                await session.commit()

            # Invoke the graph
            result = await self.invoke(message + context, user_id, conversation_id)

            # Extract the response
            response = self.extract_response(result)

            # 2. 写入 AI 回复到 MySQL
            if response:
                async with AsyncSessionLocal() as session:
                    conv = await session.get(Conversation, conversation_id)
                    if not conv:
                        raise Exception(f"Conversation {conversation_id} not found")
                    ai_msg = MessageModel(
                        conversation_id=conversation_id,
                        sender="assistant",
                        content=response,
                        message_type=MessageTypeEnum.TEXT,
                        sent_time=datetime.datetime.utcnow(),
                    )
                    session.add(ai_msg)
                    await session.commit()
                logger.info("Message processed successfully", response=response)
            else:
                logger.warning("No response generated for message")

            return response
        except Exception as e:
            logger.error("Error processing message", error=e, traceback=traceback.format_exc())
            raise

    async def get_chat_history(self, conversation_id: str) -> List[BaseMessage]:
        """Retrieve the chat history for a given conversation (thread) ID.

        Args:
            conversation_id: The ID of the conversation (thread) to fetch history for. (str)

        Returns:
            List[BaseMessage]: List of chat messages in the conversation history.

        Raises:
            Exception: If there's an error fetching the chat history.
        """
        try:
            await self.get_pool()

            # Get the current event loop
            current_loop = asyncio.get_running_loop()
            logger.debug("Getting chat history in event loop", loop_id=id(current_loop))

            # Make sure the graph is initialized in the current event loop
            if self.graph is None:
                logger.info("Graph not initialized, setting up now")
                await self.setup()

            # Use a thread-sensitive sync_to_async to ensure proper event loop handling
            async def get_state():
                try:
                    @sync_to_async(thread_sensitive=True)
                    def _get_state():
                        try:
                            return self.graph.get_state(config={"configurable": {"thread_id": str(conversation_id)}})
                        except Exception as e:
                            logger.error("Error getting graph state", error=e, traceback=traceback.format_exc())
                            return None
                    return await _get_state()
                except RuntimeError as e:
                    logger.error("Event loop error during state retrieval", error=e, traceback=traceback.format_exc())
                    return None

            state = await get_state()

            if not state:
                return []

            # 直接返回消息列表
            return state.values.get("messages", [])

        except Exception as e:
            logger.error("Failed to fetch chat history", type="error", error=str(e), traceback=traceback.format_exc())
            raise

    async def clear_chat_history(self, conversation_id: str) -> None:
        """Clear all chat history for a given conversation (thread) ID.

        Args:
            conversation_id: The ID of the conversation (thread) to clear history for. (str)

        Raises:
            Exception: If there's an error clearing the chat history.
        """
        try:
            # Get the current event loop
            current_loop = asyncio.get_running_loop()
            logger.debug("Clearing chat history in event loop", loop_id=id(current_loop))

            # Make sure the pool is initialized in the current event loop
            conn_pool = await self.get_pool()

            # Use a new connection for this specific operation
            async with conn_pool.connection() as conn:
                for table in [["checkpoint_blobs", "checkpoint_writes", "checkpoints"]]:
                    try:
                        await conn.execute(f"DELETE FROM {table} WHERE thread_id = %s", (str(conversation_id),))
                        logger.info(f"Cleared {table} for conversation {conversation_id}")
                    except Exception as e:
                        logger.error(f"Error clearing {table}", error=e, traceback=traceback.format_exc())
                        raise

        except Exception as e:
            logger.error("Failed to clear chat history", error=str(e), traceback=traceback.format_exc())
            raise


# Initialize graph instance lazily when needed
graph = None
_graph_instance = None


async def get_graph_instance():
    """Get or create an instance of the AgentGraph class.

    NOTE: All thread_id references now use conversation_id, enabling multiple threads (conversations) per user.

    This factory function ensures the graph is properly initialized
    in the current event loop context.

    Returns:
        AgentGraph: An initialized instance of the AgentGraph.
    """
    global _graph_instance

    try:
        # Get the current event loop
        current_loop = asyncio.get_running_loop()
        logger.debug("Getting graph instance in event loop", loop_id=id(current_loop))

        # If instance doesn't exist or was created in a different event loop, create a new one
        if _graph_instance is None:
            logger.info("Creating new AgentGraph instance")
            _graph_instance = AgentGraph()
            await _graph_instance.setup()
        else:
            # Check if we need to reinitialize due to event loop changes
            try:
                # Try a simple operation to check if the instance is usable
                await _graph_instance.get_pool()
            except (RuntimeError, asyncio.InvalidStateError) as e:
                error_msg = str(e)
                if "is bound to a different event loop" in error_msg or "Event loop is closed" in error_msg:
                    logger.warning("Existing graph instance has event loop issues, reinitializing", error=error_msg)
                    _graph_instance = AgentGraph()
                    await _graph_instance.setup()
                else:
                    logger.error("Error checking graph instance", error=e, traceback=traceback.format_exc())
                    raise

        return _graph_instance
    except Exception as e:
        logger.error("Error getting graph instance", error=e, traceback=traceback.format_exc())
        raise


# Function to get the graph instance synchronously if needed
def get_graph():
    """Get the graph instance, initializing it if necessary.

    Returns:
        AgentGraph: The graph instance.
    """
    global graph
    if graph is None:
        # This will be initialized properly when first accessed asynchronously
        logger.info("Graph instance not yet initialized, will be created on first async access")
    return graph
