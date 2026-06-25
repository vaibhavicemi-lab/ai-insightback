def dataset_plan_prompt(question: str, columns: list[str]) -> str:
    return f"""Return only JSON for a safe pandas analysis plan.
Allowed tasks: summary, missing_values, duplicates, top_n, chart, trend, aggregate, anomalies.
Columns: {columns}
Question: {question}
JSON keys may include task, chart_type, x_column, y_column, group_by, aggregation, limit, date_column."""


def insight_prompt(profile: dict, result: dict) -> str:
    return f"Write concise business insights from this dataset profile and result.\nProfile: {profile}\nResult: {result}"


def english_to_sql_prompt(question: str, schema: dict) -> str:
    return f"""Generate one PostgreSQL SELECT query only. Return JSON: {{"sql":"SELECT ..."}}.
Schema: {schema}
Question: {question}
Use LIMIT when appropriate. Never modify data."""


def sql_explanation_prompt(question: str, sql: str, rows: list[dict]) -> str:
    return f"Explain the result simply.\nQuestion: {question}\nSQL: {sql}\nRows: {rows[:20]}"


def rag_answer_prompt(question: str, chunks: list[dict]) -> str:
    return f"""Answer using only the provided document chunks. If absent say exactly:
I could not find this information in the uploaded document.
Question: {question}
Chunks: {chunks}"""


def document_summary_prompt(chunks: list[dict]) -> str:
    return f"Summarize the document using only these chunks: {chunks[:20]}"


def important_points_prompt(chunks: list[dict]) -> str:
    return f"Extract important points and dates using only these chunks: {chunks[:30]}"


def document_compare_prompt(left: list[dict], right: list[dict]) -> str:
    return f"Compare these two documents using only the chunks. Left: {left[:15]} Right: {right[:15]}"
