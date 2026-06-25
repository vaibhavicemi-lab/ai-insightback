from app.reports.pdf_export import write_pdf_report
from app.reports.excel_export import write_excel


def data_pdf(path: str, title: str, payload: dict) -> str:
    return write_pdf_report(path, title, payload)


def data_excel(path: str, sheets: dict) -> str:
    return write_excel(path, sheets)
