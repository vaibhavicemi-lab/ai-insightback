import re

BLOCKED = {"delete", "update", "insert", "drop", "alter", "truncate", "create", "grant", "revoke", "copy"}


def validate_select_sql(sql: str, max_limit: int = 500) -> str:
    cleaned = sql.strip().rstrip(";")
    lowered = re.sub(r"\s+", " ", cleaned.lower())
    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not allowed")
    if not lowered.startswith("select "):
        raise ValueError("Only SELECT queries are allowed")
    if any(re.search(rf"\b{kw}\b", lowered) for kw in BLOCKED):
        raise ValueError("Destructive SQL keywords are not allowed")
    if not re.search(r"\blimit\s+\d+\b", lowered):
        cleaned = f"{cleaned} LIMIT {max_limit}"
    else:
        cleaned = re.sub(r"\blimit\s+\d+\b", f"LIMIT {max_limit}", cleaned, flags=re.I) if int(re.search(r"\blimit\s+(\d+)\b", lowered).group(1)) > max_limit else cleaned
    return cleaned
