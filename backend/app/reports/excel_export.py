from pathlib import Path
import pandas as pd


def write_excel(path: str, sheets: dict) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, value in sheets.items():
            if isinstance(value, pd.DataFrame):
                df = value
            elif isinstance(value, list):
                df = pd.DataFrame(value)
            elif isinstance(value, dict):
                df = pd.DataFrame([value])
            else:
                df = pd.DataFrame({"value": [str(value)]})
            df.to_excel(writer, sheet_name=name[:31], index=False)
    return path
