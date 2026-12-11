"""PDF report generation."""

from pathlib import Path
from typing import Mapping


def generate_pdf(filename: str, title: str, lines: Mapping[str, str]) -> Path:
    try:
        from fpdf import FPDF
        from fpdf.enums import XPos, YPos
    except ImportError:
        raise RuntimeError("fpdf2 is required to generate PDF reports")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 11)
    for label, value in lines.items():
        pdf.cell(0, 8, f"{label}: {value}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(path))
    return path


def generate_excel(filename: str, title: str, rows: Mapping[str, str]) -> Path:
    """Write a simple, editable calculation summary workbook."""
    try:
        from openpyxl import Workbook
    except ImportError as error:
        raise RuntimeError("openpyxl is required to generate Excel workbooks") from error
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Synthese"
    sheet.append([title])
    sheet.append(["Parametre", "Resultat"])
    for label, value in rows.items():
        sheet.append([label, value])
    sheet.column_dimensions["A"].width = 38
    sheet.column_dimensions["B"].width = 64
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
    return path
