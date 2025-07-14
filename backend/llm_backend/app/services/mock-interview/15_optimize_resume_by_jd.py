import os
import argparse
from llm_api.llm_wrapper import get_response_simple
from resume_utils import extract_text_from_resume_auto

def generate_resume_optimization_suggestions(resume_text: str, jd_text: str) -> str:
    prompt = f"""你是一位专业的简历优化顾问，请根据以下岗位 JD 和候选人的简历内容，给出简洁明晰、专业中肯的优化建议。

要求如下：
- 优化建议要聚焦如何让简历更贴合该岗位 JD 中的要求；
- 可以从技能补充、项目突出、经验描述方式等方面提出具体建议；
- 不要赘述原文，不要解释 JD 或简历内容，只输出针对性建议；
- 条理清晰。

以下是岗位 JD：
--------------------
{jd_text}
--------------------

以下是候选人简历内容：
--------------------
{resume_text}
--------------------

请给出简历优化建议："""

    try:
        response = get_response_simple(prompt)
    except Exception as e:
        print(f"LLM API 调用失败：{e}")
        return f"LLM API 调用失败：{e}"
    
    return response.strip()

def main():
    parser = argparse.ArgumentParser(description="根据 JD 和简历生成简历优化建议")
    parser.add_argument("--resume", type=str, required=False,
        default="resumes/resume_1.pdf",
        help="简历路径（支持 PDF 或 DOCX）")

    parser.add_argument("--jd", type=str, required=False,
        default="fixed_questions/JD/AI.txt",
        help="岗位 JD 文件路径")

    args = parser.parse_args()

    print(f"正在读取简历：{args.resume}")
    resume_text = extract_text_from_resume_auto(args.resume)
    if not resume_text.strip():
        print("简历提取失败或内容为空")
        return
    print(f"简历提取成功，字符数：{len(resume_text)}")

    if not os.path.exists(args.jd):
        print(f"JD 文件不存在：{args.jd}")
        return

    print(f"正在读取岗位 JD 文件：{args.jd}")
    with open(args.jd, "r", encoding="utf-8") as f:
        jd_text = f.read()
    print(f"JD 读取成功，字符数：{len(jd_text)}")

    print(f"\n🧠 正在分析并生成简历优化建议...\n")
    suggestions = generate_resume_optimization_suggestions(resume_text, jd_text)
    
    print("📌 简历优化建议如下：\n")
    print(suggestions)

    save_dir = os.path.join("fixed_questions", "suggestions")
    os.makedirs(save_dir, exist_ok=True)
    jd_filename = os.path.basename(args.jd) if args.jd else "suggestion.txt"
    save_path = os.path.join(save_dir, jd_filename)

    with open(save_path, "w", encoding="utf-8") as f:
        f.write(suggestions)

    print(f"\n✅ 简历优化建议已保存至：{save_path}")

if __name__ == "__main__":
    main()
