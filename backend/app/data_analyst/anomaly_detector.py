import pandas as pd


def detect_anomalies(df: pd.DataFrame) -> dict:
    rows = []
    for col in df.select_dtypes(include="number").columns:
        series = df[col].dropna()
        if series.empty:
            continue
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = df[(df[col] < lower) | (df[col] > upper)]
        rows.append({"column": col, "lower_bound": lower, "upper_bound": upper, "count": int(len(outliers))})
    return {"type": "table", "rows": rows}
