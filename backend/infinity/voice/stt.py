import io, os, tempfile, soundfile as sf
import whisper
from ..settings import get_settings
import os

_model_cache = {}

def _get_model(name: str = "base"):
    if name in _model_cache:
        return _model_cache[name]
    s = get_settings()
    os.makedirs(s.WHISPER_MODEL_DIR, exist_ok=True)
    m = whisper.load_model(name, download_root=s.WHISPER_MODEL_DIR)
    _model_cache[name] = m
    return m

def transcribe_file(data: bytes, filename: str | None = None) -> str:
    # Ensure wav
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(data)
        f.flush()
        path = f.name
    model = _get_model("base")
    result = model.transcribe(path)
    try:
        os.remove(path)
    except OSError:
        pass
    return result.get("text","").strip()
