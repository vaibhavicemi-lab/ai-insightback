import json
from pathlib import Path
import numpy as np
from app.config import get_settings
from app.document_ai.embeddings import embeddings


def collection_path(name: str) -> Path:
    path = Path(get_settings().chroma_path)
    path.mkdir(parents=True, exist_ok=True)
    return path / f"{name}.json"


def save_collection(name: str, chunks: list[dict]) -> None:
    vectors = embeddings.embed([c["text"] for c in chunks]).tolist()
    collection_path(name).write_text(json.dumps({"chunks": chunks, "vectors": vectors}, default=str))


def load_collection(name: str) -> dict:
    path = collection_path(name)
    if not path.exists():
        return {"chunks": [], "vectors": []}
    return json.loads(path.read_text())


def search_collection(name: str, question: str, k: int = 5) -> list[dict]:
    data = load_collection(name)
    chunks, vectors = data.get("chunks", []), np.array(data.get("vectors", []), dtype=float)
    if not chunks or vectors.size == 0:
        return []
    q = embeddings.embed([question])[0]
    scores = vectors @ q
    top = np.argsort(scores)[::-1][:k]
    return [{**chunks[i], "score": float(scores[i])} for i in top if scores[i] > 0]
