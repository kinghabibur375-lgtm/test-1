from .registry import tool
from ..settings import get_settings
import requests, html
from typing import List

# --- PubMed ---
@tool(name="science.pubmed_search", description="Search PubMed for biomedical articles (returns top N titles & links).")
def pubmed_search(args: dict):
    s = get_settings()
    if s.OFFLINE_MODE:
        return {"error":"Offline mode: network calls disabled"}
    q = args.get("query","")
    n = int(args.get("n", 5))
    if not q:
        return {"error":"query required"}
    esearch = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    r = requests.get(esearch, params={"db":"pubmed","retmode":"json","retmax": n, "term": q}, timeout=20)
    if not r.ok:
        return {"error": f"pubmed search failed {r.status_code}"}
    ids = r.json().get("esearchresult",{}).get("idlist",[])
    if not ids:
        return {"results":[]}
    esummary = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    r2 = requests.get(esummary, params={"db":"pubmed","retmode":"json","id":",".join(ids)}, timeout=20)
    if not r2.ok:
        return {"error": f"pubmed summary failed {r2.status_code}"}
    res = r2.json().get("result",{})
    out = []
    for pid in ids:
        it = res.get(pid, {})
        title = it.get("title","")
        url = f"https://pubmed.ncbi.nlm.nih.gov/{pid}/"
        out.append({"id": pid, "title": title, "url": url})
    return {"results": out}

# --- arXiv ---
@tool(name="science.arxiv_search", description="Search arXiv for papers (title/summary/links).")
def arxiv_search(args: dict):
    q = args.get("query","")
    n = int(args.get("n", 5))
    if not q:
        return {"error":"query required"}
    url = "http://export.arxiv.org/api/query"
    r = requests.get(url, params={"search_query": f"all:{q}", "start":0, "max_results": n}, timeout=20)
    if not r.ok:
        return {"error": f"arxiv search failed {r.status_code}"}
    # Very light Atom parsing
    text = r.text
    items = text.split("<entry>")[1:]
    out = []
    for it in items[:n]:
        def _tag(t):
            a = it.split(f"<{t}>")
            if len(a)>1:
                return html.unescape(a[1].split(f"</{t}>")[0]).strip()
            return ""
        title = _tag("title")
        summary = _tag("summary")
        link = ""
        if "<link" in it:
            for line in it.splitlines():
                if 'rel="alternate"' in line and "href=" in line:
                    link = line.split('href="',1)[1].split('"',1)[0]
                    break
        out.append({"title": title, "summary": summary[:1000], "url": link})
    return {"results": out}

# --- Wikipedia ---
@tool(name="science.wikipedia_summary", description="Get a summary from Wikipedia for a topic.")
def wikipedia_summary(args: dict):
    topic = args.get("topic","")
    if not topic:
        return {"error":"topic required"}
    r = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{topic}", timeout=15)
    if not r.ok:
        return {"error": f"wikipedia failed {r.status_code}"}
    data = r.json()
    return {"title": data.get("title"), "extract": data.get("extract"), "url": data.get("content_urls",{}).get("desktop",{}).get("page")}
