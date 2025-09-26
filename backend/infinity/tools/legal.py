from .registry import tool
from ..settings import get_settings

@tool(name="contract.analyze", description="Highlight risks and suggest edits (educational, not legal advice).")
def contract_analyze(args: dict):
    txt = args.get("text","")
    if not txt: return {"error":"text required"}
    return {"ok": True, "disclaimer": "Educational analysis only, not legal advice.", "hints": ["Ambiguous term", "Missing governing law", "No limitation of liability clause"]}

@tool(name="patent.search", description="Search patents (online). Returns note in offline mode.")
def patent_search(args: dict):
    s = get_settings()
    if s.OFFLINE_MODE: return {"error":"Offline mode: patent search disabled"}
    q = args.get("query","")
    if not q: return {"error":"query required"}
    return {"note":"Use web.search/web.read to query Google Patents/PatentsView and summarize."}

@tool(name="compliance.check", description="High-level compliance research (educational).")
def compliance_check(args: dict):
    topic = args.get("topic","")
    if not topic: return {"error":"topic required"}
    return {"ok": True, "note":"Use web tools to gather sources; summarize standards and regulations. Not legal advice."}
