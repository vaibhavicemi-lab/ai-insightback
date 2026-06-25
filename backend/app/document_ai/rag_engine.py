from app.document_ai.vector_store import search_collection
from app.llm.prompts import document_summary_prompt, important_points_prompt, rag_answer_prompt
from app.llm.provider import llm

NOT_FOUND = "I could not find this information in the uploaded document."


def answer_question(collection: str, question: str) -> dict:
    chunks = search_collection(collection, question)
    if not chunks:
        return {"answer": NOT_FOUND, "citations": []}
    try:
        answer = llm.generate_text(rag_answer_prompt(question, chunks))
    except Exception:
        answer = "\n".join(c["text"] for c in chunks[:2])[:1200]
    citations = [{"page": c.get("page"), "source": c.get("source"), "score": c.get("score")} for c in chunks]
    return {"answer": answer or NOT_FOUND, "citations": citations}


def summarize(collection: str) -> dict:
    chunks = search_collection(collection, "summary overview key points", k=8)
    try:
        answer = llm.generate_text(document_summary_prompt(chunks))
    except Exception:
        answer = " ".join(c["text"] for c in chunks)[:1500] or NOT_FOUND
    return {"answer": answer, "citations": [{"page": c.get("page"), "source": c.get("source")} for c in chunks]}


def important_points(collection: str) -> dict:
    chunks = search_collection(collection, "important dates risks clauses key points", k=10)
    try:
        answer = llm.generate_text(important_points_prompt(chunks))
    except Exception:
        answer = "\n".join(f"- {c['text'][:220]}" for c in chunks) or NOT_FOUND
    return {"answer": answer, "citations": [{"page": c.get("page"), "source": c.get("source")} for c in chunks]}
