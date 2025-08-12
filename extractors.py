import os
import pytesseract  
from PIL import Image
import io
import zipfile
import tempfile
import shutil
from typing import List

# For PDF extraction
try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None
    print("[WARN] PyMuPDF (fitz) not installed. PDF extraction disabled.")

def extract_text(path: str) -> str:
    """
    Extract plain text from a file based on its extension.
    Supports: txt, md, pdf
    """

    ext = os.path.splitext(path)[1].lower()

    if ext in [".txt", ".md"]:
        return _extract_text_from_text_file(path)
    elif ext == ".pdf":
        return _extract_text_from_pdf(path)
    else:
        print(f"[WARN] Unsupported file format {ext} for file {path}. Skipping.")
        return ""

def _extract_text_from_text_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"[ERROR] Failed to read text file {path}: {e}")
        return ""

def _extract_text_from_pdf(path: str) -> str:
    if fitz is None:
        print(f"[ERROR] PDF extraction requires PyMuPDF. Skipping {path}")
        return ""
    try:
        doc = fitz.open(path)
        text = ""
        for page in doc:
            page_text = page.get_text()
            if page_text.strip():
                # Normal text-based page
                text += page_text
            else:
                # Image-based page (handwritten)
                pix = page.get_pixmap(dpi=300)  # High resolution for OCR
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                ocr_text = pytesseract.image_to_string(img)
                text += ocr_text
        return text
    except Exception as e:
        print(f"[ERROR] Failed to extract text from PDF {path}: {e}")
        return ""