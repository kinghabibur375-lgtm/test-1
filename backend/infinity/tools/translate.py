from .registry import tool
from langdetect import detect
from deep_translator import GoogleTranslator

@tool(name="lang.detect", description="Detect the language of input text")
def lang_detect(args: dict):
    text = args.get("text","")
    if not text.strip():
        return {"error":"text required"}
    try:
        code = detect(text)
        return {"language": code}
    except Exception as e:
        return {"error": str(e)}

@tool(name="lang.translate", description="Translate text to English or Bengali (bn)")
def lang_translate(args: dict):
    text = args.get("text","")
    target = args.get("target","en")
    if target not in ("en","bn"):
        return {"error":"target must be 'en' or 'bn'"}
    try:
        out = GoogleTranslator(source="auto", target=("bn" if target=="bn" else "en")).translate(text)
        return {"translated": out, "target": target}
    except Exception as e:
        return {"error": str(e)}
