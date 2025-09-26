import os, glob
import faiss
from sentence_transformers import SentenceTransformer
from ..settings import get_settings

def load_docs(path: str):
    docs = []
    for p in glob.glob(os.path.join(path, "**/*.*"), recursive=True):
        try:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            docs.append({"path": p, "text": txt})
        except Exception:
            continue
    return docs

def chunk(text, size=512, overlap=64):
    words = text.split()
    i=0
    while i < len(words):
        yield " ".join(words[i:i+size])
        i += size - overlap

def main(dirpath: str):
    s = get_settings()
    os.makedirs(os.path.dirname(s.FAISS_PATH), exist_ok=True)
    model = SentenceTransformer(s.EMBEDDING_MODEL)
    chunks, metas = [], []
    for doc in load_docs(dirpath):
        for c in chunk(doc["text"]):
            chunks.append(c)
            metas.append(doc["path"])
    embs = model.encode(chunks, show_progress_bar=True, normalize_embeddings=True)
    index = faiss.IndexFlatIP(embs.shape[1])
    index.add(embs.astype("float32"))
    faiss.write_index(index, s.FAISS_PATH)
    with open(s.FAISS_PATH + ".meta", "w", encoding="utf-8") as f:
        for m,c in zip(metas, chunks):
            f.write(m + "\t" + c.replace("\n"," ")[:400] + "\n")
    print("Indexed", len(chunks), "chunks to", s.FAISS_PATH)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m infinity.rag.index_docs <folder>")
        sys.exit(1)
    main(sys.argv[1])
