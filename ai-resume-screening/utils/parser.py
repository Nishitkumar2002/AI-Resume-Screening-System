"""
parser.py
---------
Extracts raw text from uploaded resume files (.pdf, .docx, .txt).

Design note: functions accept a file-like object (what Flask gives you
from `request.files`) rather than a path, so nothing needs to be saved
to disk before we can read it.
"""

import io
import docx
import pdfplumber


def extract_text_from_pdf(file_stream) -> str:
    """Extract text from a PDF file stream using pdfplumber."""
    text_chunks = []
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_chunks.append(page_text)
    return "\n".join(text_chunks)


def extract_text_from_docx(file_stream) -> str:
    """Extract text from a .docx file stream using python-docx."""
    document = docx.Document(file_stream)
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def extract_text_from_txt(file_stream) -> str:
    """Extract text from a plain .txt file stream."""
    raw = file_stream.read()
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="ignore")
    return raw


def extract_text(filename: str, file_stream) -> str:
    """
    Dispatch to the right extractor based on file extension.
    `file_stream` must be a fresh, unread file-like object (e.g. BytesIO).
    """
    filename_lower = filename.lower()

    # Some libraries need a real BytesIO, not Flask's SpooledTemporaryFile,
    # so we normalize here.
    if not isinstance(file_stream, io.BytesIO):
        file_stream = io.BytesIO(file_stream.read())

    if filename_lower.endswith(".pdf"):
        return extract_text_from_pdf(file_stream)
    elif filename_lower.endswith(".docx"):
        return extract_text_from_docx(file_stream)
    elif filename_lower.endswith(".txt"):
        return extract_text_from_txt(file_stream)
    else:
        raise ValueError(f"Unsupported file type: {filename}")
