from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font

from app.services.compliance_engine import calculate_compliance_check


def get_status_fill(status: str):
    if status == "OK":
        return PatternFill("solid", fgColor="C6EFCE")  # green
    if status == "AT LIMIT":
        return PatternFill("solid", fgColor="FFEB9C")  # yellow
    if status == "BREACH":
        return PatternFill("solid", fgColor="FFC7CE")  # red

    return PatternFill("solid", fgColor="FFFFFF")


def generate_excel_report(file_path: str, firm: str = "A"):
    firm = firm.upper()

    template_path = Path("../data/report_template.xlsx")
    output_dir = Path("../reports")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / f"firm_{firm}_report.xlsx"

    if not template_path.exists():
        raise FileNotFoundError(f"Template tidak ditemukan: {template_path}")

    compliance_data = calculate_compliance_check(file_path, firm)
    results = compliance_data["results"]

    workbook = load_workbook(template_path)
    sheet = workbook.active

    # Header template:
    # A Section
    # B Metric
    # C Value
    # D Limit
    # E Utilization
    # F Status
    # G Source

    start_row = 2

    for index, item in enumerate(results, start=start_row):
        sheet.cell(row=index, column=1).value = item["section"]
        sheet.cell(row=index, column=2).value = item["metric"]
        sheet.cell(row=index, column=3).value = item["value"]
        sheet.cell(row=index, column=4).value = item["limit"]
        sheet.cell(row=index, column=5).value = item["utilization"]
        sheet.cell(row=index, column=6).value = item["status"]
        sheet.cell(row=index, column=7).value = item["source"]

        status_cell = sheet.cell(row=index, column=6)
        status_cell.fill = get_status_fill(item["status"])
        status_cell.font = Font(bold=True)

    # Auto width sederhana
    for column_cells in sheet.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter

        for cell in column_cells:
            value = str(cell.value) if cell.value is not None else ""
            if len(value) > max_length:
                max_length = len(value)

        sheet.column_dimensions[column_letter].width = max_length + 3

    workbook.save(output_path)

    return {
        "firm": firm,
        "file_name": output_path.name,
        "file_path": str(output_path),
        "summary": compliance_data["summary"]
    }


def generate_excel_report_from_uploaded_file(file_path: str, firm: str = "A"):
    firm = firm.upper()

    template_path = Path("../data/report_template.xlsx")
    output_dir = Path("../reports")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / f"uploaded_firm_{firm}_report.xlsx"

    if not template_path.exists():
        raise FileNotFoundError(f"Template tidak ditemukan: {template_path}")

    compliance_data = calculate_compliance_check(file_path, firm)
    results = compliance_data["results"]

    workbook = load_workbook(template_path)
    sheet = workbook.active

    start_row = 2

    for index, item in enumerate(results, start=start_row):
        sheet.cell(row=index, column=1).value = item["section"]
        sheet.cell(row=index, column=2).value = item["metric"]
        sheet.cell(row=index, column=3).value = item["value"]
        sheet.cell(row=index, column=4).value = item["limit"]
        sheet.cell(row=index, column=5).value = item["utilization"]
        sheet.cell(row=index, column=6).value = item["status"]
        sheet.cell(row=index, column=7).value = item["source"]

        status_cell = sheet.cell(row=index, column=6)
        status_cell.fill = get_status_fill(item["status"])
        status_cell.font = Font(bold=True)

    for column_cells in sheet.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter

        for cell in column_cells:
            value = str(cell.value) if cell.value is not None else ""
            max_length = max(max_length, len(value))

        sheet.column_dimensions[column_letter].width = max_length + 3

    workbook.save(output_path)

    return {
        "firm": firm,
        "file_name": output_path.name,
        "file_path": str(output_path),
        "summary": compliance_data["summary"]
    }