from .registry import tool
from ..memory import memory_store, memory_recall
from ..vault import vault_put, vault_get
import time, json

@tool(name="memory.timeline.add", description="Append an event to the King's timeline.", requires_approval=False)
def timeline_add(args: dict):
    ev = args.get("event") or ""
    if not ev: return {"error":"event required"}
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    key = f"timeline:{int(time.time())}"
    memory_store(key, ev)
    return {"ok": True, "key": key, "ts": ts}

@tool(name="memory.timeline.export", description="Export timeline to encrypted vault.", requires_approval=True)
def timeline_export(args: dict):
    # naive export of all memory keys containing 'timeline:' (memory layer is simple k/v; in real impl use DB scan)
    # Here we just snapshot a known list maintained in vault
    vault = vault_get() or {}
    lst = vault.get("timeline", [])
    lst.append({"ts": int(time.time()), "note": args.get("note","snapshot")})
    vault["timeline"] = lst
    return vault_put(vault)

@tool(name="memory.distill", description="Summarize recent memory into compact knowledge and add to RAG.")
def memory_distill(args: dict):
    # This endpoint is a stub to be completed by llm.py -> summarize memory and index via rag.index_docs
    return {"ok": True, "note": "Call LLM to summarize memory and push into RAG index."}
