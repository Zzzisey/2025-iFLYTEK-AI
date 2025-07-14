# extract_resume_text_full.py

import os
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import win32com.client
import easyocr
reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)


# 如果你在 Windows 安装了 Tesseract，需要指定路径：
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_from_word_via_com(path):
    """
    使用 Word COM 接口提取 .docx/.doc 文件中的所有可见文本（包含文本框内容）
    """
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
    """
    使用 Word COM 接口将 .docx 文件转为 .pdf，异常保护更健壮
    """
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(input_path)
        doc.SaveAs(output_pdf_path, FileFormat=17)  # 17 = PDF
    except Exception as e:
        raise RuntimeError(f"❌ Word 转 PDF 失败：{e}")
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


def pdf_to_images(pdf_path, image_dir="tmp_resume_images"):
    """
    将 PDF 的每一页转为 PNG 图像，返回图像路径列表
    """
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
    """
    使用 EasyOCR 提取图像中文字
    """
    results = reader.readtext(image_path, detail=0)
    return "\n".join(results)


def extract_text_from_resume_auto(docx_path):
    """
    自动提取简历内容：
    1. 优先使用 Word COM 接口读取文本
    2. 若失败，则转为 PDF，再做 OCR 识别
    """
    print("📝 正在尝试提取 Word 简历内容...")

    try:
        text = extract_text_from_word_via_com(docx_path)
        print("✅ 成功提取文本内容（无需 OCR）")
        return text
    except Exception as e:
        print(f"⚠️ Word 文本提取失败：{e}")
        print("🖼️ 启动 OCR 备选方案...")

    # OCR fallback
    pdf_path = os.path.splitext(docx_path)[0] + ".pdf"

    if not os.path.exists(pdf_path):
        print(f"📄 PDF 不存在，正在从 Word 转换：{pdf_path}")
        convert_docx_to_pdf(docx_path, pdf_path)
    else:
        print(f"📄 PDF 已存在，跳过转换：{pdf_path}")

    image_paths = pdf_to_images(pdf_path)

    all_text = []
    for img in image_paths:
        text = ocr_image(img)
        if text:
            all_text.append(text)

    final_text = "\n".join(all_text).strip()
    if not final_text:
        raise ValueError("❌ OCR 也未提取到有效文本，请确认简历内容是否为图片")

    print("✅ OCR 成功提取文本")
    return final_text


# ==== 测试入口 ====
if __name__ == "__main__":
    resume_path = r"E:\Z_VMIP\Spark\ASR-LLM-TTS\resumes\resume_1.docx"

    try:
        result = extract_text_from_resume_auto(resume_path)
        print("\n🎉 最终提取结果（前1000字符）：\n")
        print(result[:1000])
    except Exception as e:
        print(f"\n❌ 最终失败：{e}")
