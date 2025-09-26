from .registry import tool
from ..memory import memory_store, memory_recall

@tool(name="memory.save", description="Save a key/value to memory")
def memory_save(args: dict):
    k = args.get("key"); v = args.get("value")
    if not k or v is None:
        return {"error":"key and value required"}
    memory_store(k,v)
    return {"ok":True}

@tool(name="memory.get", description="Get a value from memory")
def memory_get(args: dict):
    k = args.get("key")
    if not k:
        return {"error":"key required"}
    return {"value": memory_recall(k)}
