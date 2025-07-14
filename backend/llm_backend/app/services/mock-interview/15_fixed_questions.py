import os
import argparse
from llm_api.llm_wrapper import get_response_simple
from resume_utils import extract_text_from_resume_auto

# ========== 生成问题逻辑 ==========

def generate_interview_questions(resume_text: str, jd_text: str) -> list:
    prompt = f"""你是一位专业的招聘面试官，请根据以下岗位 JD 和简历内容，为该岗位设计 8 个面试问题：

- 前 4 个问题应为基于 JD 的通用型问题，体现岗位通用能力、通识知识或通用技术能力的考察；
- 后 4 个问题应基于简历内容，针对候选人的经历、项目或技能提出具体、有针对性的问题；
- 基于简历内容的提问应当与候选人实际经历相关，避免过于宽泛或模糊的问题，并且仍然考虑到岗位 JD 的要求；
- 请不要解释，不要添加前缀，直接列出问题文本即可。

以下是岗位 JD：
--------------------
{jd_text}
--------------------

以下是简历内容：
--------------------
{resume_text}
--------------------

请输出问题："""

    try:
        response = get_response_simple(prompt)
    except Exception as e:
        print(f"❌ LLM API调用失败：{e}")
        return [f"❌ LLM API调用失败：{e}"] * 8

    questions = [q.strip("12345678.、：: ") for q in response.strip().split("\n") if q.strip()]
    return questions[:8]

# ========== 主流程入口 ==========

def main():
    parser = argparse.ArgumentParser(description="根据岗位 JD 和简历生成 8 个面试问题")
    parser.add_argument("--resume", type=str, required=False,
        default="resumes/resume_1.pdf",
        help="简历路径（支持 PDF 或 DOCX）")

    parser.add_argument("--jd", type=str, required=False,
        default="fixed_questions/JD/AI.txt",
        help="岗位 JD 文件路径")

    args = parser.parse_args()

    print(f"📄 正在读取简历：{args.resume}")
    resume_text = extract_text_from_resume_auto(args.resume)
    if not resume_text.strip():
        print("⚠️ 简历提取失败或内容为空")
        return
    print(f"✅ 简历提取成功，字符数：{len(resume_text)}")

    if not os.path.exists(args.jd):
        print(f"❌ JD 文件不存在：{args.jd}")
        return

    print(f"📄 正在读取岗位 JD 文件：{args.jd}")
    with open(args.jd, "r", encoding="utf-8") as f:
        jd_text = f.read()
    print(f"✅ JD 读取成功，字符数：{len(jd_text)}")

    print(f"\n🧠 正在生成面试问题...\n")
    questions = generate_interview_questions(resume_text, jd_text)

    for i, q in enumerate(questions, 1):
        print(f"{i}. {q}")

    save_dir = os.path.join("fixed_questions", "questions")
    os.makedirs(save_dir, exist_ok=True)
    jd_filename = os.path.basename(args.jd) if args.jd else "questions.txt"
    save_path = os.path.join(save_dir, jd_filename)

    with open(save_path, "w", encoding="utf-8") as f:
        for i, q in enumerate(questions, 1):
            f.write(f"{i}. {q}\n")

    print(f"\n📝 面试问题已保存到：{save_path}")

if __name__ == "__main__":
    main()
