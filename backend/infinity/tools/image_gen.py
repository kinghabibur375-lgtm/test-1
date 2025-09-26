from .registry import tool
from ..settings import get_settings

@tool(name="image.generate", description="Generate an image from a prompt using your configured provider (stub).", requires_approval=False)
def image_generate(args: dict):
    prompt = args.get("prompt","")
    size = args.get("size","1024x1024")
    if not prompt:
        return {"error":"prompt required"}
    # Stub returns the intended payload. Wire to your image API in production.
    return {
        "status": "stub",
        "message": "Connect to an image API (e.g., OpenAI or SD WebUI) to actually generate images.",
        "request": {"prompt": prompt, "size": size}
    }
