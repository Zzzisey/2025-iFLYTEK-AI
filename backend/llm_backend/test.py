import asyncio
import os
import sys
from langchain.output_parsers import PydanticOutputParser
from app.schemas.agent import AgentState
# 确保可以导入上级目录下的模块
sys.path.append("E:/project/must-find-job/backend/llm_backend/app/services/graphrag")

if sys.platform.startswith('win'):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from langchain_core.messages import HumanMessage

# 测试react_agent
async def test_react_agent():
    from app.services.agent.react_agent import react_agent
    from app.schemas import AgentState
    # 构造一个简单的AgentState
    state = AgentState(messages=[HumanMessage(content="多益网络的最新社交媒体网络评价怎么样？")], user="test_user")
    config = {"configurable": {"thread_id": "1005"}}
    result = await react_agent.ainvoke(state, config)
    print("[react_agent] result:", result)

# 测试main_agent
async def test_main_agent():
    from app.services.agent.main_agent import get_graph_instance
    agent = await get_graph_instance()
    # 假设有两个不同的对话ID
    conversation_id_1 = 10003
    conversation_id_2 = 10004
    user = "test_user"
    # 对话1
    response1 = await agent.process_message("你好，我是小叶，我想知道恐龙的灭亡时期。", user=user, conversation_id=conversation_id_1)
    print(f"[main_agent] response1 (conv1): {response1}")
    # 对话2
    response2 = await agent.process_message("你知道我的名字吗？我想找工作呀。", user=user, conversation_id=conversation_id_2)
    print(f"[main_agent] response2 (conv2): {response2}")
    # 再次对话1
    response3 = await agent.process_message("你知道我的名字吗？我想找工作，多益网络的最新社交媒体网络评价怎么样？", user=user, conversation_id=conversation_id_1)
    print(f"[main_agent] response3 (conv1): {response3}")
    # 查询对话1历史
    history1 = await agent.get_chat_history(conversation_id_1)
    print(f"[main_agent] history1 (conv1): {history1}")
    # 查询对话2历史
    history2 = await agent.get_chat_history(conversation_id_2)
    print(f"[main_agent] history2 (conv2): {history2}")

if __name__ == "__main__":
    # asyncio.run(test_react_agent())
    asyncio.run(test_main_agent())
