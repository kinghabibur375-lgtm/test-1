import requests, os, time
from .registry import tool
from ..webutils import web_search_api, fetch_and_extract

@tool(name="web.search", description="Web search via SerpAPI/Bing")
def web_search_tool(args: dict):
    query = args.get("query") or ""
    return web_search_api(query)

@tool(name="web.read", description="Fetch and extract main text from a URL")
def web_read_tool(args: dict):
    url = args.get("url")
    if not url:
        return {"error":"url required"}
    return fetch_and_extract(url)
