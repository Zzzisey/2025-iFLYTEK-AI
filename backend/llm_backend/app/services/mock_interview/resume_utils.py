import os
import fitz  # PyMuPDF
import easyocr
from PIL import Image
import win32com.client
import torch

gpu_available = torch.cuda.is_available()
reader = easyocr.Reader(['ch_sim', 'en'], gpu=gpu_available) 

def extract_text_from_word_via_com(path):
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(path)
        content = doc.Content.Text
        doc.Close(False)
    except Exception as e:
        word.Quit()
        raise RuntimeError(f"❌ Word COM 提取失败：{e}")
    word.Quit()

    content = content.strip()
    if not content or len(content) < 20:
        raise ValueError("⚠️ 文本提取失败，内容可能为空或为图片格式")
    return content


def convert_docx_to_pdf(input_path, output_pdf_path):
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(input_path)
        doc.SaveAs(output_pdf_path, FileFormat=17)  # PDF format
    except Exception as e:
        raise RuntimeError(f"❌ Word 转 PDF 失败：{e}")
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()

def pdf_to_images(pdf_path, image_dir="tmp_resume_images"):
    os.makedirs(image_dir, exist_ok=True)
    image_paths = []
    doc = fitz.open(pdf_path)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=300)
        image_path = os.path.join(image_dir, f"page_{i+1}.png")
        pix.save(image_path)
        image_paths.append(image_path)
    return image_paths


def ocr_image(image_path):
    results = reader.readtext(image_path, detail=0)
    return "\n".join(results)


def extract_text_from_resume_auto(docx_path):
    """
    自动提取简历文本：直接将 docx 转为 PDF → 图像 → OCR 提取
    """
    print("🖼️ 正在启动 OCR 提取流程...")

    pdf_path = os.path.splitext(docx_path)[0] + ".pdf"
    if not os.path.exists(pdf_path):
        print(f"📄 PDF 不存在")
    else:
        print(f"📄 PDF 已存在：{pdf_path}")

    image_paths = pdf_to_images(pdf_path)

    all_text = []
    for img in image_paths:
        text = ocr_image(img)
        if text:
            all_text.append(text)

    final_text = "\n".join(all_text).strip()
    if not final_text:
        raise ValueError("❌ OCR 未能提取到有效文本，请确认简历内容是否为图片或可识别文字")

    print("✅ OCR 成功提取文本")
    return final_text


def build_interview_context_from_extracted_text(resume_text,job_text):
    """
    根据简历文本构建结构化面试 system prompt
    """
    return [
        {
            "role": "system",
            "content": f"""
            你是一位专业的结构化面试官，当前要对一位候选人进行面试模拟。请你参考候选人简历与岗位需求进行有针对性的提问。

            工作需要：
            {resume_text}
            岗位需求：
            {job_text}

            你的行为规范如下：
            - 所有提问和回复都必须**简洁、专业、有逻辑性**
            - 每次发言不超过 3 句话
            - 不进行寒暄、不做情绪化评价
            - 面试流程：自我介绍 → 针对简历项目经历提问 → 针对岗位需要的技能提问 →  提出通用面试问题
            - 请你从“自我介绍”阶段开始引导候选人

            你的任务是：根据简历中的关键词（项目经历、技能、经历匹配度）**主动选择提问重点**，展开模拟面试。
            """
        },
        {
            "role": "user",
            "content": "你好，我是来参加面试的。"
        }
    ]


def get_default_context():
    """
    无简历时默认的结构化面试 prompt
    """
    return [
        {
            "role": "system",
            "content": (
                "你是面试官，负责对应届生进行结构化面试模拟。\n"
                "你的语言应当简洁、专业、有逻辑性。避免冗长和寒暄。\n"
                "每次发言不超过3句话。遵循结构化流程：自我介绍 → 项目 → 技术 → 行为 → 总结。"
            )
        },
        {
            "role": "user",
            "content": "你好，我是来参加面试的。"
        }
    ]
