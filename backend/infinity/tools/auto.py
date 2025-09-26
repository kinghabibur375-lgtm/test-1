from .registry import tool
from ..auto_learn import add_source, list_sources, crawl_once, start_scheduler
from ..settings import get_settings

@tool(name="auto.add_source", description="Add an auto-learn source. kind in ['urls','rss','pubmed','arxiv']")
def add_src(args: dict):
    kind = args.get("kind")
    value = args.get("value")
    if kind not in ("urls","rss","pubmed","arxiv"):
        return {"error":"kind must be one of urls|rss|pubmed|arxiv"}
    if not value:
        return {"error":"value required"}
    data = add_source(kind, value)
    return {"ok": True, "sources": data}

@tool(name="auto.list_sources", description="List current auto-learn sources.")
def list_src(args: dict):
    return list_sources()

@tool(name="auto.run_once", description="Run the auto-learn crawler once now.")
def run_once(args: dict):
    return crawl_once()

@tool(name="auto.enable", description="Enable scheduler if AUTO_LEARN_ENABLED in settings is true.")
def auto_enable(args: dict):
    ok = start_scheduler()
    return {"enabled": ok, "note": "Set AUTO_LEARN_ENABLED=true in .env to allow scheduled runs."}
