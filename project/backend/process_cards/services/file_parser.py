from pathlib import Path

import fitz
from docx import Document
from openpyxl import load_workbook


SUPPORTED_EXTENSIONS = {"docx", "xlsx", "pdf", "txt"}


def parse_file(file_path):
    path = Path(file_path)
    suffix = path.suffix.lower().lstrip(".")
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")

    parser_map = {
        "docx": _parse_docx,
        "xlsx": _parse_xlsx,
        "pdf": _parse_pdf,
        "txt": _parse_txt,
    }
    return parser_map[suffix](path)


def _parse_docx(path):
    document = Document(path)
    texts = [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]
    return "\n".join(texts)


def _parse_xlsx(path):
    workbook = load_workbook(filename=path, data_only=True)
    lines = []
    for sheet in workbook.worksheets:
        lines.append(f"[Sheet] {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            cells = [
                str(cell).strip()
                for cell in row
                if cell is not None and str(cell).strip()
            ]
            if cells:
                lines.append(" | ".join(cells))
    return "\n".join(lines)


def _parse_pdf(path):
    texts = []
    with fitz.open(path) as document:
        for page in document:
            page_text = page.get_text().strip()
            if page_text:
                texts.append(page_text)
    return "\n".join(texts)


def _parse_txt(path):
    return path.read_text(encoding="utf-8", errors="ignore")
