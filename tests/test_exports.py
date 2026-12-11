from openpyxl import load_workbook

from exports.report_generator import generate_excel, generate_pdf


def test_pdf_and_excel_reports_are_written(tmp_path):
    rows = {"Projet": "Atelier test", "Puissance": "12.5 kW"}
    pdf_path = generate_pdf(str(tmp_path / "report.pdf"), "ElecCalc", rows)
    excel_path = generate_excel(str(tmp_path / "report.xlsx"), "ElecCalc", rows)

    assert pdf_path.is_file() and pdf_path.stat().st_size > 0
    workbook = load_workbook(excel_path, read_only=True)
    assert workbook.active["A3"].value == "Projet"
    assert workbook.active["B3"].value == "Atelier test"
    workbook.close()
