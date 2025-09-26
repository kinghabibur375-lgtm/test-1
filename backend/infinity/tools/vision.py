from .registry import tool
from PIL import Image
import io, base64, json

try:
    import pytesseract
except Exception:
    pytesseract = None

@tool(name="vision.ocr", description="Extract text from an image (OCR). Accepts base64 image or bytes path.")
def ocr(args: dict):
    if pytesseract is None:
        return {"error": "pytesseract not installed or Tesseract binary missing. Install Tesseract-ocr on system."}
    img_b64 = args.get("image_base64")
    path = args.get("path")
    if img_b64:
        raw = base64.b64decode(img_b64)
        img = Image.open(io.BytesIO(raw))
    elif path and os.path.exists(path):
        img = Image.open(path)
    else:
        return {"error":"Provide image_base64 or path"}
    text = pytesseract.image_to_string(img)
    return {"text": text}

@tool(name="vision.describe", description="Very rough image analysis (size, mode) without ML.")
def describe(args: dict):
    path = args.get("path")
    if not path or not os.path.exists(path):
        return {"error":"path required"}
    img = Image.open(path)
    return {"width": img.width, "height": img.height, "mode": img.mode, "format": img.format}
