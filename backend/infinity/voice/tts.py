import io
import pyttsx3
import wave
import tempfile

def synthesize_speech(text: str) -> bytes:
    # Simple local TTS using pyttsx3 -> WAV buffer
    engine = pyttsx3.init()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    engine.save_to_file(text, tmp)
    engine.runAndWait()
    with open(tmp, "rb") as r:
        data = r.read()
    return data
