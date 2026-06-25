from app.document_ai.vector_store import load_collection
from app.llm.prompts import document_compare_prompt
from app.llm.provider import llm


def compare_documents(left_collection: str, right_collection: str) -> dict:
    left = load_collection(left_collection).get("chunks", [])[:12]
    right = load_collection(right_collection).get("chunks", [])[:12]
    try:
        answer = llm.generate_text(document_compare_prompt(left, right))
    except Exception:
        answer = "Comparison fallback: both documents were loaded. Configure an LLM provider for deeper semantic comparison."
    return {"answer": answer, "left_chunks": len(left), "right_chunks": len(right)}
