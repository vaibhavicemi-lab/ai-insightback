from pathlib import Path
import fitz
from docx import Document as DocxDocument


def load_pdf(path: str) -> tuple[list[dict], int]:
    doc = fitz.open(path)
    chunks = []
    for index, page in enumerate(doc, start=1):
        text = page.get_text().strip()
        if text:
            chunks.append({"text": text, "page": index, "source": Path(path).name})
    return chunks, len(doc)


def load_docx(path: str) -> tuple[list[dict], int]:
    doc = DocxDocument(path)
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return ([{"text": text, "page": None, "source": Path(path).name}] if text else []), 1


def extract_document_text(path: str) -> tuple[list[dict], int]:
    if path.lower().endswith(".pdf"):
        return load_pdf(path)
    if path.lower().endswith(".docx"):
        return load_docx(path)
    raise ValueError("Only PDF and DOCX files are supported")
