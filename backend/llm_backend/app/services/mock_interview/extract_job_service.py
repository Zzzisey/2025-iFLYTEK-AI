import os
import json
import argparse
from json_repair import loads as repair_json
from datetime import datetime
import sys
llm_backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if llm_backend_path not in sys.path:
    sys.path.insert(0, llm_backend_path)
from app.services.mock_interview.prompt import EXTRACT_JOB_PROMPT,CORRECT_JSON_PROMPT
from app.services.mock_interview.get_response import get_response_simple
from app.services.mock_interview.resume_utils import (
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
    try:
        result = get_response_simple(EXTRACT_JOB_PROMPT.format(text=text))
        # 去除 markdown 包裹的 ```json ... ```
        if result.startswith("```json"):
            result = result.removeprefix("```json").strip()
        if result.endswith("```"):
            result = result.removesuffix("```").strip()
        # 尝试解析
        print("LLM原始输出:", result)
        job_data = repair_json(result)

    except Exception as e:
        raise RuntimeError(f" LLM提取失败：{e}")
    return job_data


# ========== 主流程 ==========
def main():
    parser = argparse.ArgumentParser(description="提取岗位信息为结构化JSON")
    parser.add_argument(
        "--path",
        type=str,
        default="image.png",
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
