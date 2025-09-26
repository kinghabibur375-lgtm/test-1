from .registry import tool
from ..settings import get_settings
import pandas as pd, time

@tool(name="news.digest", description="Summarize latest items from ingested sources (RAG-based).")
def news_digest(args: dict):
    # Placeholder: in practice, query RAG index with 'today' topics and return top items
    return {"ok": True, "note": "Query RAG for latest ingested items and summarize."}

@tool(name="finance.chart", description="Generate quick CSV-based chart (offline-friendly).")
def finance_chart(args: dict):
    path = args.get("csv")
    if not path: return {"error":"csv required"}
    import matplotlib.pyplot as plt, os
    df = pd.read_csv(path)
    x = args.get("x") or df.columns[0]
    y = args.get("y") or df.columns[1]
    plt.figure(); df.plot(x=x, y=y)
    out = f"./data/exports/fin_{int(time.time())}.png"
    os.makedirs("./data/exports", exist_ok=True)
    plt.savefig(out, bbox_inches='tight'); plt.close()
    return {"ok": True, "path": out}
