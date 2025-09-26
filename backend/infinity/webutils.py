from .settings import get_settings
import requests, os, datetime, json
import trafilatura

def web_search_api(query: str):
    s = get_settings()
    results = []
    if s.OFFLINE_MODE:
        results.append({"title":"[Offline] Web search disabled","link":"","snippet":"Enable OFFLINE_MODE=false for live results."})
        return results
    if s.SERPAPI_KEY:
        # Minimal SerpAPI call (Google Search)
        url = "https://serpapi.com/search.json"
        resp = requests.get(url, params={"q": query, "api_key": s.SERPAPI_KEY})
        if resp.ok:
            data = resp.json()
            for item in data.get("organic_results", [])[:5]:
                results.append({"title": item.get("title"), "link": item.get("link"), "snippet": item.get("snippet")})
    elif s.BING_SEARCH_KEY:
        endpoint = "https://api.bing.microsoft.com/v7.0/search"
        resp = requests.get(endpoint, params={"q": query}, headers={"Ocp-Apim-Subscription-Key": s.BING_SEARCH_KEY})
        if resp.ok:
            data = resp.json()
            for item in data.get("webPages",{}).get("value",[])[:5]:
                results.append({"title": item.get("name"), "link": item.get("url"), "snippet": item.get("snippet")})
    else:
        results.append({"title":"[Mock] Provide SERPAPI_KEY or BING_SEARCH_KEY in .env", "link":"", "snippet":""})
    return results

def fetch_and_extract(url: str):
    resp = requests.get(url, timeout=20, headers={"User-Agent":"Infinity/1.0"})
    resp.raise_for_status()
    downloaded = trafilatura.extract(resp.text, include_formatting=False, include_links=False)
    return {"url": url, "content": downloaded[:4000] if downloaded else ""}
