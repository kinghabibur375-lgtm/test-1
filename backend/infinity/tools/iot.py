from .registry import tool
import os, requests

@tool(name="iot.home_assistant", description="Call a Home Assistant service (requires HA_URL and HA_TOKEN).", requires_approval=True)
def ha_call(args: dict):
    url = os.getenv("HA_URL")
    token = os.getenv("HA_TOKEN")
    domain = args.get("domain")  # e.g., light
    service = args.get("service")  # e.g., turn_on
    entity_id = args.get("entity_id")
    data = args.get("data", {})
    if not url or not token:
        return {"error":"Set HA_URL and HA_TOKEN in environment"}
    endpoint = f"{url}/api/services/{domain}/{service}"
    payload = {"entity_id": entity_id} | data
    r = requests.post(endpoint, headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=10)
    return {"status": r.status_code, "text": r.text[:1000]}
