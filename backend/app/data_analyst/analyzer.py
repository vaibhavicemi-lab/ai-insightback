import pandas as pd


def profile_dataframe(df: pd.DataFrame) -> dict:
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": [{"name": c, "dtype": str(df[c].dtype), "missing": int(df[c].isna().sum())} for c in df.columns],
        "missing_values": {c: int(v) for c, v in df.isna().sum().items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_summary": df.describe(include="number").fillna(0).to_dict(),
    }


def infer_plan(question: str, columns: list[str]) -> dict:
    q = question.lower()
    numeric_hint = next((c for c in columns if any(w in c.lower() for w in ["amount", "sales", "revenue", "price", "quantity", "total"])), None)
    date_hint = next((c for c in columns if "date" in c.lower() or "month" in c.lower()), None)
    group_hint = next((c for c in columns if any(w in q for w in c.lower().replace("_", " ").split())), None)
    if "missing" in q:
        return {"task": "missing_values"}
    if "duplicate" in q:
        return {"task": "duplicates"}
    if "anomal" in q:
        return {"task": "anomalies"}
    if "trend" in q or "month" in q:
        return {"task": "trend", "date_column": date_hint, "y_column": numeric_hint, "aggregation": "sum"}
    if "chart" in q or "bar" in q or "compare" in q or "by " in q:
        return {"task": "chart", "chart_type": "bar", "x_column": group_hint or columns[0], "y_column": numeric_hint, "aggregation": "sum"}
    if "top" in q:
        return {"task": "top_n", "group_by": group_hint or columns[0], "y_column": numeric_hint, "aggregation": "sum", "limit": 10}
    return {"task": "summary"}


def execute_plan(df: pd.DataFrame, plan: dict) -> dict:
    task = plan.get("task", "summary")
    if task == "summary":
        return {"type": "profile", "data": profile_dataframe(df)}
    if task == "missing_values":
        return {"type": "table", "rows": [{"column": c, "missing": int(v)} for c, v in df.isna().sum().sort_values(ascending=False).items()]}
    if task == "duplicates":
        return {"type": "metric", "duplicate_rows": int(df.duplicated().sum())}
    if task in {"top_n", "aggregate", "chart"}:
        group = plan.get("group_by") or plan.get("x_column")
        y = plan.get("y_column")
        agg = plan.get("aggregation", "sum")
        if not group or group not in df.columns:
            raise ValueError("A valid group column is required")
        if y and y in df.columns and pd.api.types.is_numeric_dtype(df[y]):
            grouped = getattr(df.groupby(group)[y], agg)().reset_index().sort_values(y, ascending=False)
        else:
            grouped = df.groupby(group).size().reset_index(name="count").sort_values("count", ascending=False)
        limit = int(plan.get("limit", 20))
        return {"type": "table", "rows": grouped.head(limit).where(pd.notnull(grouped), None).to_dict(orient="records")}
    if task == "trend":
        date_col, y = plan.get("date_column"), plan.get("y_column")
        if not date_col or date_col not in df.columns or not y or y not in df.columns:
            raise ValueError("Trend analysis requires date and numeric columns")
        tmp = df.copy()
        tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
        tmp = tmp.dropna(subset=[date_col])
        tmp["month"] = tmp[date_col].dt.to_period("M").astype(str)
        rows = tmp.groupby("month")[y].sum().reset_index().to_dict(orient="records")
        return {"type": "table", "rows": rows}
    raise ValueError(f"Unsupported analysis task: {task}")
