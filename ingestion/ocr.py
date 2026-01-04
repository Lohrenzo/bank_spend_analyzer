"""
OCR fallback for scanned PDFs
"""
from pdf2image import convert_from_path
import pytesseract

def extract_text_ocr(path: str) -> str:
    images = convert_from_path(path)
    text = ""
    for img in images:
        text += pytesseract.image_to_string(img)
    return text