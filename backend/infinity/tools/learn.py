from .registry import tool
from ..webutils import fetch_and_extract
from ..rag.index_docs import chunk
from ..settings import get_settings
import faiss, os
from sentence_transformers import SentenceTransformer
import numpy as np

@tool(name="learn.url", description="Fetch a web page and ingest its text into Infinity's knowledge for future queries.")
def learn_url(args: dict):
    url = args.get("url")
    if not url:
        return {"error":"url required"}
    data = fetch_and_extract(url)
    text = data.get("content","")
    if not text:
        return {"error":"no text extracted"}
    s = get_settings()
    os.makedirs(os.path.dirname(s.FAISS_PATH), exist_ok=True)
    model = SentenceTransformer(s.EMBEDDING_MODEL)
    chs = list(chunk(text, size=256, overlap=32))
    if not os.path.exists(s.FAISS_PATH):
        index = faiss.IndexFlatIP(model.get_sentence_embedding_dimension())
    else:
        index = faiss.read_index(s.FAISS_PATH)
    embs = model.encode(chs, normalize_embeddings=True).astype("float32")
    index.add(embs)
    faiss.write_index(index, s.FAISS_PATH)
    # append minimal meta
    with open(s.FAISS_PATH + ".meta", "a", encoding="utf-8") as f:
        for c in chs:
            f.write(url + "\t" + c.replace("\n"," ")[:400] + "\n")
    return {"ok": True, "url": url, "chunks": len(chs)}
