import pandas as pd


def load_dataframe(path: str) -> pd.DataFrame:
    if path.lower().endswith(".csv"):
        return pd.read_csv(path)
    if path.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path)
    raise ValueError("Only CSV and Excel files are supported")


def preview(df: pd.DataFrame, limit: int = 20) -> dict:
    return {
        "columns": list(df.columns),
        "rows": df.head(limit).where(pd.notnull(df), None).to_dict(orient="records"),
    }
