import faiss
import json
import numpy as np
from pathlib import Path
from fastembed import TextEmbedding

INDEX_DIR = Path("data/index")

class Retriever:
    def __init__(self, k: int = 3, threshold: float = 0.25):
        self.k = k
        self.threshold = threshold
        self.index = faiss.read_index(str(INDEX_DIR / "faiss.index"))
        self.metas = json.loads((INDEX_DIR / "meta.json").read_text(encoding="utf-8"))
        self.embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")

    def embed(self, text: str) -> np.ndarray:
        vec = list(self.embedder.embed([text]))
        arr = np.array(vec, dtype="float32")
        return arr / (np.linalg.norm(arr, axis=1, keepdims=True) + 1e-12)

    def search(self, query: str):
        qv = self.embed(query)
        D, I = self.index.search(qv, min(20, len(self.metas)))  # get top 20
        raw_hits = []
        for idx, score in zip(I[0], D[0]):
            if idx < 0:
                continue
            meta = self.metas[idx]
            raw_hits.append({
                "text": meta.get("text") or meta.get("chunk", ""),
                "heading": meta.get("heading", ""),
                "section": meta.get("section", ""),
                "source_url": meta.get("source_url", ""),
                "score": float(score)
            })

        # If nothing or too low score ? fallback
        if not raw_hits or raw_hits[0]["score"] < self.threshold:
            return []

        # Apply simple MMR (diversity rerank)
        selected = []
        used_vecs = []
        lam = 0.7
        for _ in range(self.k):
            best, best_gain = None, -1
            for h in raw_hits:
                vec = self.embed(h["text"])
                sim = h["score"]
                diversity = 0
                if used_vecs:
                    sims = [float(np.dot(vec, u.T)) for u in used_vecs]
                    diversity = max(sims)
                gain = lam * sim - (1 - lam) * diversity
                if gain > best_gain:
                    best_gain, best = gain, h
            if best:
                selected.append(best)
                used_vecs.append(self.embed(best["text"]))
                raw_hits.remove(best)
        return selected

    def build_context(self, query: str) -> str:
        results = self.search(query)
        if not results:
            return ""  # Alba should trigger fallback
        context_blocks = []
        for r in results:
            block = f"[{r['heading']}] {r['text']}\n(Source: {r['source_url']})"
            context_blocks.append(block)
        return "\n\n".join(context_blocks)
