from .registry import tool
from ..memory import memory_store, memory_recall
import time, json

@tool(name="report.daily", description="Store a daily summary for the King.")
def report_daily(args: dict):
    date = args.get("date") or time.strftime("%Y-%m-%d")
    summary = args.get("summary","")
    key = f"diary:{date}"
    memory_store(key, summary)
    return {"ok": True, "date": date}

@tool(name="report.get", description="Get a stored daily summary.")
def report_get(args: dict):
    date = args.get("date") or time.strftime("%Y-%m-%d")
    key = f"diary:{date}"
    return {"date": date, "summary": memory_recall(key)}
