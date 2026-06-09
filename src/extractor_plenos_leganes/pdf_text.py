from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from .models import PageText
from .text_utils import clean_page_text


def extract_pdf_pages(pdf_path: str | Path) -> list[PageText]:
    path = Path(pdf_path)
    reader = PdfReader(str(path))
    pages: list[PageText] = []
    for index, page in enumerate(reader.pages, start=1):
        pages.append(PageText(page=index, text=clean_page_text(page.extract_text() or "")))
    return pages
