from app.llm.prompts import sql_explanation_prompt
from app.llm.provider import llm


def explain_result(question: str, sql: str, rows: list[dict]) -> str:
    if not rows:
        return "The query ran successfully but returned no rows."
    try:
        return llm.generate_text(sql_explanation_prompt(question, sql, rows))
    except Exception:
        return f"The query returned {len(rows)} row(s). Review the table for details."
