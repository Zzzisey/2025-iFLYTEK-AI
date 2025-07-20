import os
from app.services.mock_interview.resume_utils import extract_text_from_resume_auto
from app.services.mock_interview.get_response import get_response_simple


def generate_interview_questions(resume_text: str, jd_text: str) -> list:
    prompt = f"""你是一位专业的招聘面试官，请根据以下岗位信息和简历内容，为该岗位设计 8 个面试问题：
        - 前 5 个问题应基于简历内容，针对候选人的经历、项目或技能提出具体、有针对性的问题；
        - 后 3 个问题仅仅基于岗位信息的问题，对岗位要求的技能、能力进行提问；
        - 基于简历内容的提问应当与候选人实际经历相关，避免过于宽泛或模糊的问题，并且仍然考虑到岗位 JD 的要求；
        - 请不要解释，不要添加前缀，直接列出问题文本即可。

        以下是岗位信息：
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
        print(f"LLM API调用失败：{e}")
        return [f"LLM API调用失败：{e}"] * 8

    questions = [q.strip("12345678.、：: ") for q in response.strip().split("\n") if q.strip()]
    return questions[:8]


def generate_fixed_questions_from_files(resume_path: str, jd_path: str) -> list:
    """
    读取简历和JD文件，生成8个面试问题。
    """
    print(f"📄 正在读取简历：{resume_path}")
    resume_text = extract_text_from_resume_auto(resume_path)
    if not resume_text.strip():
        print("简历提取失败或内容为空")
        return ["简历提取失败或内容为空"] * 8
    print(f"简历提取成功，字符数：{len(resume_text)}")

    if not os.path.exists(jd_path):
        print(f"JD 文件不存在：{jd_path}")
        return [f"JD 文件不存在：{jd_path}"] * 8

    print(f"正在读取岗位 JD 文件：{jd_path}")
    with open(jd_path, "r", encoding="utf-8") as f:
        jd_text = f.read()
    print(f"JD 读取成功，字符数：{len(jd_text)}")

    print(f"\n正在生成面试问题...\n")
    questions = generate_interview_questions(resume_text, jd_text)
    return questions