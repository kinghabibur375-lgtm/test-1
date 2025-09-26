from .registry import tool
from ..auto_learn import crawl_once

@tool(name="trainer.practice", description="Run a daily practice session to improve Infinity's knowledge (uses auto-ingestion).")
def trainer_practice(args: dict):
    res = crawl_once()
    return {"ok": True, "ingested_chunks": res.get("added_chunks",0)}
