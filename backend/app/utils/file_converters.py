import csv
import html
import mimetypes
from pathlib import Path


def _esc(value: object) -> str:
    return html.escape(str(value)) if value is not None else ""


def convert_xlsx_to_html(file_path: str) -> str:
    import openpyxl

    wb = openpyxl.load_workbook(file_path, data_only=True)
    parts: list[str] = ['<div style="font-family:sans-serif;padding:16px">']
    for sheet_name in wb.sheetnames[:10]:
        ws = wb[sheet_name]
        if len(wb.sheetnames) > 1:
            parts.append(f"<h3>{_esc(sheet_name)}</h3>")
        parts.append(
            '<table style="border-collapse:collapse;width:100%;margin:8px 0">'
        )
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            parts.append("</table>")
            continue
        parts.append("<thead><tr>")
        for cell in rows[0]:
            parts.append(
                f'<th style="border:1px solid #ccc;padding:8px;background:#f5f5f5">'
                f"{_esc(cell)}</th>"
            )
        parts.append("</tr></thead><tbody>")
        for row in rows[1:]:
            parts.append("<tr>")
            for cell in row:
                parts.append(
                    f'<td style="border:1px solid #ccc;padding:6px">'
                    f"{_esc(cell)}</td>"
                )
            parts.append("</tr>")
        parts.append("</tbody></table>")
    parts.append("</div>")
    return "".join(parts)


def convert_csv_to_html(file_path: str) -> str:
    with open(file_path, newline="", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return "<p>Empty file</p>"
    parts = [
        '<div style="font-family:sans-serif;padding:16px">',
        '<table style="border-collapse:collapse;width:100%">',
        "<thead><tr>",
    ]
    for cell in rows[0]:
        parts.append(
            f'<th style="border:1px solid #ccc;padding:8px;background:#f5f5f5">'
            f"{_esc(cell)}</th>"
        )
    parts.append("</tr></thead><tbody>")
    for row in rows[1:]:
        parts.append("<tr>")
        for cell in row:
            parts.append(
                f'<td style="border:1px solid #ccc;padding:6px">{_esc(cell)}</td>'
            )
        parts.append("</tr>")
    parts.append("</tbody></table></div>")
    return "".join(parts)


def convert_docx_to_html(file_path: str) -> str:
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(file_path)
    parts = ['<div style="font-family:sans-serif;padding:16px;max-width:900px">']
    for elem in doc.element.body:
        tag = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
        if tag == "p":
            from docx.text.paragraph import Paragraph
            para = Paragraph(elem, doc)
            style = para.style.name if para.style else ""
            text = _esc(para.text)
            if style.startswith("Heading"):
                level = style[-1] if style[-1].isdigit() else "2"
                parts.append(f"<h{level}>{text}</h{level}>")
            elif text.strip():
                parts.append(f"<p>{text}</p>")
        elif tag == "tbl":
            from docx.table import Table
            tbl = Table(elem, doc)
            parts.append('<table style="border-collapse:collapse;width:100%;margin:8px 0">')
            for row in tbl.rows:
                parts.append("<tr>")
                for cell in row.cells:
                    parts.append(
                        f'<td style="border:1px solid #ccc;padding:6px">'
                        f"{_esc(cell.text)}</td>"
                    )
                parts.append("</tr>")
            parts.append("</table>")
    parts.append("</div>")
    return "".join(parts)


def convert_pptx_to_html(file_path: str) -> str:
    from pptx import Presentation

    prs = Presentation(file_path)
    parts = ['<div style="font-family:sans-serif;padding:16px">']
    for i, slide in enumerate(prs.slides, 1):
        parts.append(
            f'<div style="border:1px solid #ddd;border-radius:6px;'
            f'padding:16px;margin:12px 0">'
            f'<strong style="color:#888">Slide {i}</strong>'
        )
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                parts.append(f"<p>{_esc(shape.text)}</p>")
        parts.append("</div>")
    parts.append("</div>")
    return "".join(parts)


_CONVERTERS = {
    "xlsx": convert_xlsx_to_html,
    "xls": convert_xlsx_to_html,
    "csv": convert_csv_to_html,
    "docx": convert_docx_to_html,
    "doc": convert_docx_to_html,
    "pptx": convert_pptx_to_html,
}

PREVIEWABLE_EXTENSIONS = frozenset(_CONVERTERS.keys())


def to_html(file_path: str) -> str:
    ext = Path(file_path).suffix.lower().lstrip(".")
    converter = _CONVERTERS.get(ext)
    if converter is None:
        raise ValueError(f"No HTML converter for extension: {ext!r}")
    return converter(file_path)
