def chart_from_result(result: dict, plan: dict) -> dict | None:
    rows = result.get("rows") or result.get("data", {}).get("rows")
    if not rows or not isinstance(rows, list):
        return None
    keys = list(rows[0].keys())
    if len(keys) < 2:
        return None
    x_key = plan.get("x_column") or plan.get("group_by") or keys[0]
    y_key = plan.get("y_column") if plan.get("y_column") in keys else keys[1]
    return {
        "data": [{"type": plan.get("chart_type", "bar"), "x": [r.get(x_key) for r in rows], "y": [r.get(y_key) for r in rows]}],
        "layout": {"title": f"{y_key} by {x_key}", "xaxis": {"title": x_key}, "yaxis": {"title": y_key}},
    }
