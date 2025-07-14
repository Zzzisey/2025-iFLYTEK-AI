import os
import json
from datetime import datetime
from llm_api.llm_wrapper import get_response # 你的调用接口

def generate_interview_report(json_path):
    # 提取文件名（不含扩展名），如 interview_log_2025-06-28_18-03-45
    base_filename = os.path.splitext(os.path.basename(json_path))[0]
    
    # 设置保存路径（相对路径）
    output_dir = "interview_report"
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, f"{base_filename}.md")

    # 读取面试记录
    if not os.path.exists(json_path):
        print(f"❌ 找不到文件：{json_path}")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        interview_log = json.load(f)

    if not interview_log:
        print("⚠️ 面试记录为空，无法生成报告")
        return

    # 整理问答内容
    qa_text = ""
    for i, qa in enumerate(interview_log, 1):
        qa_text += f"### Q{i}: {qa['question']}\nA{i}: {qa['answer']}\n\n"

    # 构造带维度评分的 prompt
    prompt = f"""
你是一位专业的面试官，请根据以下面试记录，为候选人撰写一份中文面试总结报告，包括以下内容：

1. **总体表现总结**
2. **维度打分与分析说明**（每项满分 10 分）：
   - 内容完整度
   - 亮点突出度
   - 逻辑清晰度
   - 表达能力
   - 岗位契合度
   请逐项打分并给出简短分析。
3. **综合建议**（包括可改进方向）
4. 指出具体哪个问题的回答表现较差，并给出具体建议。

请用正式、专业的语言进行撰写。以下是候选人与 AI 的面试问答记录（共 {len(interview_log)} 轮）：

{qa_text}
"""

    print("🤖 正在向大语言模型请求生成总结，请稍候...")
    text_context = [{"role": "system", "content": "你是一位专业的中文面试总结分析师"}]
    report = get_response(prompt, text_context=text_context)

    # 写入 markdown 文件
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"# 面试总结报告\n\n")
        f.write(f"生成时间：{timestamp}\n\n")
        f.write(report.strip())
    print(f"✅ 面试报告已保存到：{output_path}")

# 如果你想单独运行这个脚本
if __name__ == "__main__":
    import sys

    # 从命令行读取参数，如果没有就用默认文件
    json_file = sys.argv[1] if len(sys.argv) > 1 else "interview_log/interview_log.json"
    generate_interview_report(json_path=json_file)
