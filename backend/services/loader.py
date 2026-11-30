"""Document loading with an OCR fallback for scanned PDFs and images."""
from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_core.documents import Document

MIN_CHARS = 30      # a PDF page with less text than this is treated as scanned
OCR_DPI = 200       # higher = more accurate but slower
OCR_LANG = "eng"    # e.g. "eng+hin" if you installed more Tesseract language packs
IMAGE_EXTS = {".png", ".jpg", ".jpeg"}
TEXT_LOADERS = {".docx": Docx2txtLoader, ".txt": TextLoader, ".md": TextLoader}
SUPPORTED = (".pdf", *TEXT_LOADERS, *IMAGE_EXTS)


def _ocr_image(img):
    import pytesseract
    return pytesseract.image_to_string(img, lang=OCR_LANG)


def _ocr_pdf_pages(path, indexes):
    """Render the given page indexes to images and run Tesseract on each."""
    import fitz  # PyMuPDF
    from PIL import Image

    out = {}
    with fitz.open(str(path)) as pdf:
        for i in indexes:
            pix = pdf[i].get_pixmap(dpi=OCR_DPI)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            out[i] = _ocr_image(img)
    return out


def _load_pdf(path):
    pages = PyPDFLoader(str(path)).load()
    scanned = [i for i, p in enumerate(pages) if len(p.page_content.strip()) < MIN_CHARS]
    if scanned:
        for i, text in _ocr_pdf_pages(path, scanned).items():
            if text.strip():  # keep original metadata so page citations stay correct
                pages[i] = Document(page_content=text, metadata={**pages[i].metadata, "ocr": True})
    return pages


def _load_image(path):
    from PIL import Image
    return [Document(page_content=_ocr_image(Image.open(path)),
                     metadata={"source": str(path), "page": 0, "ocr": True})]


def load(path: Path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        docs = _load_pdf(path)
    elif ext in IMAGE_EXTS:
        docs = _load_image(path)
    else:
        docs = TEXT_LOADERS[ext](str(path)).load()
    docs = [d for d in docs if d.page_content.strip()]
    if not docs:
        raise ValueError("No readable text found in this file.")
    return docs
