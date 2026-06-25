def normalize_report_payload(report_type: str, payload: dict) -> dict:
    return {"Report Type": report_type, **payload}
