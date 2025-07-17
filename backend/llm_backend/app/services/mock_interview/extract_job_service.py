import os
import json
import argparse
from datetime import datetime
import sys
llm_backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if llm_backend_path not in sys.path:
    sys.path.insert(0, llm_backend_path)
from get_response import get_response_simple
from resume_utils import (
    extract_text_from_word_via_com,
    convert_docx_to_pdf,
    pdf_to_images,
    ocr_image
)



# ========== 本地文件类型判断 + 文本提取 ==========
def extract_text_from_file(path: str) -> str:
    ext = os.path.splitext(path)[-1].lower()

    if ext in [".doc", ".docx"]:
        print("Word 文件：尝试文本提取")
        try:
            return extract_text_from_word_via_com(path)
        except Exception as e:
            print(f"Word 提取失败，将尝试转 PDF + OCR：{e}")
            pdf_path = path.replace(ext, ".pdf")
            convert_docx_to_pdf(path, pdf_path)
            images = pdf_to_images(pdf_path)
            return "\n".join(ocr_image(img) for img in images)

    elif ext in [".pdf"]:
        print("PDF 文件：直接转图像 + OCR")
        images = pdf_to_images(path)
        return "\n".join(ocr_image(img) for img in images)

    elif ext in [".png", ".jpg", ".jpeg", ".bmp"]:
        print("图像文件：OCR 提取中...")
        return ocr_image(path)

    else:
        raise ValueError(f"不支持的文件类型：{ext}")


# ========== LLM 提取岗位信息 ==========
def extract_job_info_from_text(text: str) -> dict:
    prompt = f"""
你是一位招聘系统的智能助理，请从以下文本中提取岗位信息，输出为以下 JSON 格式：

{{
  "enterprise":"",  # 必填
  "position_name": "", # 必填
  "workplace": "",
  "min_salary": 
  "max_salary": ,
  "education_level": "",
  "education_special": "",
  "responsibilities": "",
  "requirement": ""
}}

# 要求
- enterprise必填，为公司名，如没有找到，一定要写未知公司
- min_salary和max_salary无单位，纯数字，未找到或为面议则不填
- education_level仅可选：不限 / 大专 / 本科 / 硕士 / 博士
- 职责与要求需要是概括性的段落，但不要有任何的原文本没有提到的内容
- 如果岗位描述或任职要求中提及了“计算机/数学/软件工程”等相关专业，请提取出这些专业，填写到 "education_special" 字段中；若未提及，可设为 ""；
- 请不要添加额外说明或解释

以下是岗位文本：
--------------------
{text}
--------------------
请以JSON形式输出：
"""

    try:
        result = get_response_simple(prompt).strip()

        # 去除 markdown 包裹的 ```json ... ```
        if result.startswith("```json"):
            result = result.removeprefix("```json").strip()
        if result.endswith("```"):
            result = result.removesuffix("```").strip()

        # 尝试解析
        job_data = json.loads(result)

    except Exception as e:
        raise RuntimeError(f" LLM提取失败：{e}")
    return job_data


# ========== 主流程 ==========
def main():
    parser = argparse.ArgumentParser(description="提取岗位信息为结构化JSON")
    parser.add_argument(
        "--path",
        type=str,
        default="E:/project/must-find-job/tmp_resume_images/image.png",
        help="岗位JD文件路径（支持 PDF/DOCX/图像）"
    )
    parser.add_argument(
        "--save_dir",
        type=str,
        default="fixed_questions/job_info_json",
        help="输出目录（默认按输入文件名保存为 .json）"
    )
    args = parser.parse_args()

    print(f"📄 读取文件：{args.path}")
    try:
        text = extract_text_from_file(args.path)
        print(f"文本提取成功（{len(text)} 字）")
    except Exception as e:
        print(f"文本提取失败：{e}")
        return

    print("正在调用星火大模型提取岗位结构...")
    try:
        job_info = extract_job_info_from_text(text)
    except Exception as e:
        print(f"提取失败：{e}")
        return

    print("提取成功，结构化结果如下：\n")
    print(json.dumps(job_info, indent=2, ensure_ascii=False))

    os.makedirs(args.save_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(args.path))[0]
    save_path = os.path.join(args.save_dir, base_name + ".json")

    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(job_info, f, ensure_ascii=False, indent=2)
    print(f"\n已保存结构化岗位信息到：{save_path}")


if __name__ == "__main__":
    main()
