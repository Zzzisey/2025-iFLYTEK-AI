import time
from typing import List
from fastapi.concurrency import run_in_threadpool
from app.services.mock_interview.get_response import get_response

async def generate_report_from_log(interview_log: List[dict]) -> str:
    """
    根据面试日志（字典列表），调用大模型生成面试报告。
    """
    if not interview_log:
        return "面试记录为空，无法生成报告。"

    # 1. 整理问答内容
    qa_text = ""
    for i, qa in enumerate(interview_log, 1):
        qa_text += f"### Q{i}: {qa.get('question', 'N/A')}\nA{i}: {qa.get('answer', 'N/A')}\n\n"

    # 2. 构造带维度评分的 prompt
    prompt = f"""
        你是一位专业的面试官，请根据以下面试记录，为候选人撰写一份中文面试总结报告，包括以下内容：

        1. **总体表现**
        2. **维度分析**（每项满分 10 分，首先给出分数）：
        - 内容完整度
        - 亮点突出度
        - 逻辑清晰度
        - 表达能力
        - 岗位契合度
        请逐项打分并给出简短分析。
        3. **对答拆解** （列出回答的最不好的5个问题， 告知问题所在和改进策略）
        4. **综合建议**（包括可改进方向）

        请用正式、专业的语言进行撰写。以下是候选人与 AI 的面试问答记录（共 {len(interview_log)} 轮）：

        {qa_text}
        """

    # 3. 调用大模型生成报告
    text_context = [{"role": "system", "content": "你是一位专业的中文面试总结分析师"}]
    report = await run_in_threadpool(get_response, prompt, text_context=text_context)
    
    # 4. 格式化最终报告文本
    full_report = full_report = report.strip()
    return full_report
