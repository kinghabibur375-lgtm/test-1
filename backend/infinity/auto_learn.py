import os, json, time, feedparser, requests
from apscheduler.schedulers.background import BackgroundScheduler
from .settings import get_settings
from .webutils import fetch_and_extract, web_search_api
AUTO_LOG_PATH = './data/auto_log.jsonl'
from .rag.index_docs import chunk
from .rag.query import _model  # to force model load if needed
from sentence_transformers import SentenceTransformer
import faiss
from typing import Dict, Any, List

def _load_sources() -> Dict[str, Any]:
    s = get_settings()
    os.makedirs(os.path.dirname(s.AUTO_LEARN_SOURCES_PATH), exist_ok=True)
    if not os.path.exists(s.AUTO_LEARN_SOURCES_PATH):
        with open(s.AUTO_LEARN_SOURCES_PATH, "w") as f:
            json.dump({"urls": [], "rss": [], "pubmed": [], "arxiv": []}, f, indent=2)
    return json.load(open(s.AUTO_LEARN_SOURCES_PATH))

def _save_sources(data: Dict[str, Any]):
    s = get_settings()
    with open(s.AUTO_LEARN_SOURCES_PATH, "w") as f:
        json.dump(data, f, indent=2)

def add_source(kind: str, value: str):
    data = _load_sources()
    if kind not in data:
        data[kind] = []
    if value not in data[kind]:
        data[kind].append(value)
        _save_sources(data)
    return data

def list_sources():
    return _load_sources()

def _ensure_index():
    from .settings import get_settings
    s = get_settings()
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(s.EMBEDDING_MODEL)
    if not os.path.exists(s.FAISS_PATH):
        index = faiss.IndexFlatIP(model.get_sentence_embedding_dimension())
        faiss.write_index(index, s.FAISS_PATH)

def _upsert_texts(texts: List[str], source_tag: str):
    from .settings import get_settings
    s = get_settings()
    _ensure_index()
    model = SentenceTransformer(s.EMBEDDING_MODEL)
    index = faiss.read_index(s.FAISS_PATH)
    chunks = []
    for t in texts:
        for c in chunk(t, size=256, overlap=32):
            chunks.append(f"[{source_tag}] {c}")
    if not chunks:
        return {"added": 0}
    embs = model.encode(chunks, normalize_embeddings=True).astype("float32")
    index.add(embs)
    faiss.write_index(index, s.FAISS_PATH)
    with open(s.FAISS_PATH + ".meta", "a", encoding="utf-8") as f:
        for c in chunks:
            f.write(source_tag + "\t" + c.replace("\n"," ")[:400] + "\n")
    return {"added": len(chunks)}

def crawl_once() -> Dict[str, Any]:
    data = _load_sources()
    added = 0
    # URLs
    for url in data.get("urls", []):
        try:
            ex = fetch_and_extract(url)
            txt = ex.get("content","")
            res = _upsert_texts([txt], source_tag=url)
            added += res.get("added",0)
        except Exception as e:
            pass
    # RSS
    for rss in data.get("rss", []):
        try:
            feed = feedparser.parse(rss)
            for entry in feed.entries[:10]:
                link = entry.get("link")
                if not link: continue
                ex = fetch_and_extract(link)
                txt = ex.get("content","")
                res = _upsert_texts([txt], source_tag=link)
                added += res.get("added",0)
        except Exception:
            pass
    # PubMed
    from .tools.science import pubmed_search
    for q in data.get("pubmed", []):
        try:
            res = pubmed_search({"query": q, "n": 5})
            for it in res.get("results", []):
                ex = fetch_and_extract(it["url"])
                res2 = _upsert_texts([ex.get("content","")], source_tag=it["url"])
                added += res2.get("added",0)
        except Exception:
            pass
    # arXiv
    from .tools.science import arxiv_search
    for q in data.get("arxiv", []):
        try:
            res = arxiv_search({"query": q, "n": 5})
            for it in res.get("results", []):
                # use summary text directly
                res2 = _upsert_texts([it.get("summary","")], source_tag=it.get("url","arxiv"))
                added += res2.get("added",0)
        except Exception:
            pass
    # write a log line
    os.makedirs(os.path.dirname(AUTO_LOG_PATH), exist_ok=True)
    with open(AUTO_LOG_PATH, 'a', encoding='utf-8') as lg:
        lg.write(json.dumps({"ts": time.time(), "added_chunks": added})+'\n')
    return {"added_chunks": added}

_scheduler = None

def start_scheduler():
    global _scheduler
    s = get_settings()
    if not s.AUTO_LEARN_ENABLED:
        return False
    if _scheduler is None:
        _scheduler = BackgroundScheduler(daemon=True)
        _scheduler.add_job(crawl_once, 'interval', minutes=s.AUTO_LEARN_INTERVAL_MIN, id="infinity_auto_learn", replace_existing=True)
        _scheduler.start()
    return True
