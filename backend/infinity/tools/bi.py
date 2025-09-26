from .registry import tool
import pandas as pd
import matplotlib.pyplot as plt
import os, io, base64, time

EXPORT_DIR = "./data/exports"
os.makedirs(EXPORT_DIR, exist_ok=True)

@tool(name="bi.dashboard", description="Generate a simple chart from tabular data (list of dicts) and save PNG.")
def bi_dashboard(args: dict):
    data = args.get("data", [])
    x = args.get("x")
    y = args.get("y")
    title = args.get("title","Infinity Chart")
    if not data or not x or not y:
        return {"error":"Provide data (list of dicts) and x/y keys"}
    df = pd.DataFrame(data)
    if x not in df.columns or y not in df.columns:
        return {"error":"x/y not in data"}
    plt.figure()
    df.plot(x=x, y=y)  # matplotlib default styling; one plot only
    plt.title(title)
    out = os.path.join(EXPORT_DIR, f"chart_{int(time.time())}.png")
    plt.savefig(out, bbox_inches='tight')
    plt.close()
    return {"ok": True, "path": out}
