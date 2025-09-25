import json, sys
from pathlib import Path
import numpy as np
import faiss
from fastembed import TextEmbedding

META = Path("data/meta.json")
INDEX_DIR = Path("data/index")
INDEX_DIR.mkdir(parents=True, exist_ok=True)

def main():
    items = json.loads(META.read_text(encoding="utf-8"))
    texts = [f"{x['heading']}: {x['text']}" for x in items]
    ids = [x["id"] for x in items]

    embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    X = list(embedder.embed(texts))
    X = np.array(X).astype("float32")
    X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)

    index = faiss.IndexFlatIP(X.shape[1])
    index.add(X)

    faiss.write_index(index, str(INDEX_DIR / "faiss.index"))
    (INDEX_DIR / "meta.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"? Built FAISS with {len(items)} entries")

if __name__ == "__main__":
    sys.exit(main())
