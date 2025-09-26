from .registry import tool, register_tool
import importlib.util, sys, os

@tool(name="plugins.load", description="Load a Python tool module from ./plugins/<file>.py at runtime.", requires_approval=True)
def plugins_load(args: dict):
    fname = args.get("file")
    if not fname: return {"error":"file required, e.g., 'mytool.py'"}
    path = os.path.join("./plugins", fname)
    if not os.path.exists(path): return {"error":"not found"}
    spec = importlib.util.spec_from_file_location("dynamic_plugin", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["dynamic_plugin"] = mod
    spec.loader.exec_module(mod)
    # Expect plugin module to call register_tool(...) during import.
    return {"ok": True, "loaded": fname}
