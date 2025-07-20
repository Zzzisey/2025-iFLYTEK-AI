import asyncio
import sys
import os

if sys.platform.startswith('win'):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# 测试 react_stream_agent
async def test_react_stream_agent():
    from app.services.agent.react_stream_agent import stream_invoke
    print("\n[react_stream_agent] 测试开始")
    user = "test_user"
    conversation_id = 20000
    message = "零一万物怎么样？最近有负面新闻吗"
    print(f"[react_stream_agent] 输入: {message}")
    async for chunk in stream_invoke(message, user, conversation_id):
        print(chunk, end="", flush=True)
    print("\n[react_stream_agent] 测试结束\n")

# 测试 stream_agent
async def test_stream_agent():
    from app.services.agent.stream_agent import StreamAgentGraph
    print("\n[stream_agent] 测试开始")
    user = "test_user"
    conversation_id = 20002
    message = "你好，我想了解阿里巴巴的最新评价。"
    agent = StreamAgentGraph()
    print(f"[stream_agent] 输入: {message}")
    async for chunk in agent.stream_invoke(message, user, conversation_id):
        print(chunk, end="", flush=True)
    print("\n[stream_agent] 测试结束\n")

if __name__ == "__main__":
    asyncio.run(test_react_stream_agent())
    # asyncio.run(test_stream_agent()) 