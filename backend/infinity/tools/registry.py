from pydantic import BaseModel
from typing import Callable, Any, Dict, Optional
from ..approvals import approvals_db, require_approval

class ToolCall(BaseModel):
    tool_name: Optional[str] = None
    args: Optional[dict] = None
    requires_approval: bool = False
    pending_id: Optional[str] = None

class Tool(BaseModel):
    name: str
    description: str
    func: Callable[[dict], Any]
    requires_approval: bool = False

_tool_registry: Dict[str, Tool] = {}

def tool(name: str, description: str, requires_approval: bool=False):
    def deco(fn: Callable[[dict], Any]):
        _tool_registry[name] = Tool(name=name, description=description, func=fn, requires_approval=requires_approval)
        return fn
    return deco

def list_tools():
    return {k: v.description for k,v in _tool_registry.items()}

async def run_tool_with_policy(call: ToolCall, admin_token: Optional[str] = None):
    if not call.tool_name or call.tool_name not in _tool_registry:
        return {"error": "Unknown tool", "available": list_tools()}
    tool = _tool_registry[call.tool_name]
    if tool.requires_approval and not require_approval(admin_token):
        # require explicit approval cycle
        pending_id = call.pending_id or call.tool_name
        approvals_db[pending_id] = False
        return {"pending": True, "pending_id": pending_id, "message": "Awaiting admin approval. Call /api/approve/{pending_id}."}
    result = tool.func(call.args or {})
    return {"tool": call.tool_name, "result": result}
