import hashlib
import numpy as np


class EmbeddingService:
    def __init__(self):
        self.model = None
        self.checked = False

    def _load_model(self):
        if self.checked:
            return
        self.checked = True
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            self.model = None

    def embed(self, texts: list[str]) -> np.ndarray:
        self._load_model()
        if self.model:
            return np.array(self.model.encode(texts, normalize_embeddings=True))
        vectors = []
        for text in texts:
            vec = np.zeros(384, dtype=float)
            for token in text.lower().split():
                idx = int(hashlib.md5(token.encode()).hexdigest(), 16) % len(vec)
                vec[idx] += 1
            norm = np.linalg.norm(vec) or 1
            vectors.append(vec / norm)
        return np.vstack(vectors) if vectors else np.zeros((0, 384))


embeddings = EmbeddingService()
