import json
import faiss
import numpy as np
from pathlib import Path
from fastembed import TextEmbedding

RAW_FILE = Path("data/raw/dade.txt")
INDEX_DIR = Path("data/index")
INDEX_DIR.mkdir(parents=True, exist_ok=True)

def chunk_text(text: str, max_words=300, overlap=50):
    words = text.split()
    for i in range(0, len(words), max_words - overlap):
        yield " ".join(words[i:i+max_words])

def build_index():
    print("[INFO] Loading text...")
    text = RAW_FILE.read_text(encoding="utf-8")
    chunks = list(chunk_text(text))

    print(f"[INFO] {len(chunks)} chunks created")

    embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    vecs = list(embedder.embed(chunks))
    arr = np.array(vecs, dtype="float32")
    arr = arr / (np.linalg.norm(arr, axis=1, keepdims=True) + 1e-12)

    index = faiss.IndexFlatIP(arr.shape[1])
    index.add(arr)

    faiss.write_index(index, str(INDEX_DIR / "faiss.index"))

    meta = [{"chunk": c, "id": i} for i, c in enumerate(chunks)]
    (INDEX_DIR / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    print(f"[INFO] Saved FAISS index with {len(chunks)} vectors")

if __name__ == "__main__":
    build_index()
