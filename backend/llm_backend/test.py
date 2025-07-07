import asyncio
import os
import sys

# 确保可以导入上级目录下的模块
sys.path.append("E:/project/must-find-job/backend/llm_backend/app/services/graphrag")

from langchain_core.messages import HumanMessage

# 测试react_agent
async def test_react_agent():
    from app.services.agent.react_agent import react_agent
    from app.schemas import AgentState
    # 构造一个简单的AgentState
    state = AgentState(messages=[HumanMessage(content="哈哈哈哈我不找工作")], user="test_user")
    config = {"configurable": {"thread_id": "test_user"}}
    result = await react_agent.ainvoke(state, config)
    print("[react_agent] result:", result)

# 测试main_agent
async def test_main_agent():
    from app.services.agent.main_agent import get_graph_instance
    agent = await get_graph_instance()
    response = await agent.process_message("哈哈哈哈我不找工作", user="test_user")
    print("[main_agent] response:", response)

if __name__ == "__main__":
    # asyncio.run(test_react_agent())
    asyncio.run(test_main_agent())
