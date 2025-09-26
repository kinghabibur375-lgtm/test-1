import faiss, os
from sentence_transformers import SentenceTransformer
from ..settings import get_settings

_index = None
_meta = None
_model = None

def _load():
    global _index,_meta,_model
    if _index is not None:
        return
    s = get_settings()
    if not os.path.exists(s.FAISS_PATH):
        return
    _index = faiss.read_index(s.FAISS_PATH)
    _meta = []
    meta_path = s.FAISS_PATH + ".meta"
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8", errors="ignore") as f:
            _meta = [line.strip().split("\t",1) for line in f.readlines()]
    _model = SentenceTransformer(s.EMBEDDING_MODEL)

def rag_query(q: str, k: int = 5):
    _load()
    if _index is None:
        return []
    qv = _model.encode([q], normalize_embeddings=True)
    D,I = _index.search(qv.astype("float32"), k)
    out = []
    for idx,score in zip(I[0], D[0]):
        if idx < 0 or idx >= len(_meta):
            continue
        path, preview = _meta[idx] if len(_meta[idx])==2 else (_meta[idx][0], "")
        out.append({"path": path, "preview": preview, "score": float(score)})
    return out
