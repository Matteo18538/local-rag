"""Liest Dokumente (Markdown, Text, PDF) aus einem Ordner ein."""

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

SUPPORTED = {".md", ".txt", ".pdf"}


@dataclass
class Page:
    source: str          # Pfad relativ zum Dokumentordner
    page: int | None     # Seitennummer bei PDFs, sonst None
    text: str


def load_documents(folder: Path) -> list[Page]:
    pages: list[Page] = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED:
            continue
        rel = path.relative_to(folder).as_posix()
        if path.suffix.lower() == ".pdf":
            for number, pdf_page in enumerate(PdfReader(path).pages, start=1):
                text = pdf_page.extract_text() or ""
                if text.strip():
                    pages.append(Page(rel, number, text))
        else:
            text = path.read_text(encoding="utf-8", errors="replace")
            if text.strip():
                pages.append(Page(rel, None, text))
    return pages
