import shutil, os, sys, subprocess, json
from .settings import get_settings

def which(cmd):
    return shutil.which(cmd) is not None

def check_port(port=8000):
    try:
        import socket
        with socket.socket() as s:
            s.bind(("0.0.0.0", port))
        return True
    except Exception:
        return False

def whisper_model_ok():
    s = get_settings()
    p = os.path.join(s.WHISPER_MODEL_DIR, s.WHISPER_MODEL_NAME)
    # heuristic: existence of files in dir
    return os.path.isdir(s.WHISPER_MODEL_DIR) and len(os.listdir(s.WHISPER_MODEL_DIR)) > 0

def run_all():
    s = get_settings()
    checks = {
        "python_version": sys.version,
        "ffmpeg": which("ffmpeg"),
        "tesseract": which("tesseract"),
        "sox": which("sox"),
        "port_8000_free": check_port(8000),
        "whisper_model_present": whisper_model_ok(),
        "offline_mode": s.OFFLINE_MODE,
    }
    advice = []
    if not checks["ffmpeg"]: advice.append("Install ffmpeg (required for Whisper audio).")
    if not checks["tesseract"]: advice.append("Install tesseract-ocr for OCR (vision.ocr).")
    if not checks["port_8000_free"]: advice.append("Port 8000 is in use; run with --port or free it.")
    if not checks["whisper_model_present"]:
        advice.append("Whisper model not found in WHISPER_MODEL_DIR; it will auto-download online. For offline, prefetch via scripts/download_models.py.")
    return {"checks": checks, "advice": advice}
