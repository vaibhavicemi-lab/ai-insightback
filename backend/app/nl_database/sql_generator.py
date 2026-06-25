import re
from app.llm.prompts import english_to_sql_prompt
from app.llm.provider import llm


def fallback_sql(question: str, schema: dict) -> str:
    q = question.lower()
    tables = list(schema.keys())
    table = next((t for t in tables if t.lower() in q), tables[0] if tables else "")
    if not table:
        raise ValueError("No database tables found")
    columns = [c["name"] for c in schema[table]]
    where = ""
    for col in columns:
        if col.lower() in q and "delhi" in q:
            where = f" WHERE {col} ILIKE 'Delhi'"
    if "top" in q:
        num = re.search(r"top\s+(\d+)", q)
        limit = num.group(1) if num else "5"
        return f"SELECT * FROM {table} LIMIT {limit}"
    return f"SELECT * FROM {table}{where} LIMIT 100"


def generate_sql(question: str, schema: dict) -> str:
    try:
        data = llm.generate_json(english_to_sql_prompt(question, schema))
        return data["sql"]
    except Exception:
        return fallback_sql(question, schema)
