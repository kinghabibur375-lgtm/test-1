from .registry import tool
import os, shutil, glob, requests, json

@tool(name="fs.organize", description="Organize files: move by extension into folders.", requires_approval=True)
def fs_organize(args: dict):
    root = args.get("root",".")
    if not os.path.isdir(root):
        return {"error":"root not found"}
    moved = 0
    for p in glob.glob(os.path.join(root, "*")):
        if os.path.isfile(p):
            ext = os.path.splitext(p)[1].lower().strip(".") or "misc"
            dst_dir = os.path.join(root, ext)
            os.makedirs(dst_dir, exist_ok=True)
            shutil.move(p, os.path.join(dst_dir, os.path.basename(p)))
            moved += 1
    return {"ok": True, "moved": moved}

@tool(name="zapier.hook", description="Trigger a Zapier webhook with a JSON payload.")
def zapier_hook(args: dict):
    url = args.get("url")
    payload = args.get("payload", {})
    if not url:
        return {"error":"url required"}
    r = requests.post(url, json=payload, timeout=15)
    return {"status": r.status_code, "text": r.text[:2000]}
