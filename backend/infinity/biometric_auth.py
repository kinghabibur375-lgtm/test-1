
import os, json, io, math, numpy as np
from dataclasses import dataclass
from typing import Optional, Tuple

# Audio
import librosa

# Vision
import cv2
from PIL import Image
import imagehash

DATA_DIR = "./data/biometrics"
VOICE_FILE = os.path.join(DATA_DIR, "voice_fp.npy")
FACE_FILE = os.path.join(DATA_DIR, "face_sig.json")

os.makedirs(DATA_DIR, exist_ok=True)

@dataclass
class VerifyResult:
    score: float
    matched: bool
    method: str

# -------- Voice (speaker verification, lightweight) --------
def _voice_embed_from_wav_bytes(wav_bytes: bytes, sr: int = 16000) -> np.ndarray:
    # Load audio
    import soundfile as sf
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(wav_bytes)
        path = f.name
    y, sr = librosa.load(path, sr=sr, mono=True)
    # Feature: MFCCs + deltas
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
    dm = librosa.feature.delta(mfcc)
    ddm = librosa.feature.delta(mfcc, order=2)
    feat = np.vstack([mfcc, dm, ddm])  # (60, T)
    emb = np.mean(feat, axis=1)        # (60,)
    # L2 normalize
    emb = emb / (np.linalg.norm(emb) + 1e-9)
    return emb.astype("float32")

def enroll_voice(wav_bytes: bytes) -> dict:
    emb = _voice_embed_from_wav_bytes(wav_bytes)
    np.save(VOICE_FILE, emb)
    return {"ok": True, "path": VOICE_FILE}

def verify_voice(wav_bytes: bytes, threshold: float = 0.80) -> VerifyResult:
    if not os.path.exists(VOICE_FILE):
        return VerifyResult(score=0.0, matched=False, method="voice-cosine")
    probe = _voice_embed_from_wav_bytes(wav_bytes)
    ref = np.load(VOICE_FILE)
    score = float(np.dot(probe, ref))  # cosine similarity (normed)
    return VerifyResult(score=score, matched=(score >= threshold), method="voice-cosine")

# -------- Face (hash+landmarks fallback) --------
def _read_image_bytes(img_bytes: bytes):
    img_array = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    return img

def _detect_face_bbox(img):
    # Use Haar cascade (lightweight) as a fallback detector
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(64,64))
    # return the largest box
    if len(faces) == 0:
        return None
    faces = sorted(faces, key=lambda b: b[2]*b[3], reverse=True)
    return faces[0]

def _crop_face(img, bbox):
    x,y,w,h = bbox
    pad = int(0.2*max(w,h))
    x0 = max(0, x-pad); y0 = max(0, y-pad)
    x1 = min(img.shape[1], x+w+pad); y1 = min(img.shape[0], y+h+pad)
    face = img[y0:y1, x0:x1]
    return face

def _face_sig_from_bytes(img_bytes: bytes) -> Optional[dict]:
    img = _read_image_bytes(img_bytes)
    if img is None:
        return None
    bbox = _detect_face_bbox(img)
    if bbox is None:
        return None
    face = _crop_face(img, bbox)
    face_rgb = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
    pil = Image.fromarray(face_rgb).resize((256,256))
    ahash = str(imagehash.average_hash(pil))
    phash = str(imagehash.phash(pil))
    dhash = str(imagehash.dhash(pil))
    whash = str(imagehash.whash(pil))
    return {"a": ahash, "p": phash, "d": dhash, "w": whash}

def enroll_face(img_bytes: bytes) -> dict:
    sig = _face_sig_from_bytes(img_bytes)
    if not sig:
        return {"ok": False, "error": "No face detected"}
    with open(FACE_FILE, "w") as f:
        json.dump(sig, f)
    return {"ok": True, "path": FACE_FILE}

def _hamming(a: str, b: str) -> int:
    return sum(ch1 != ch2 for ch1, ch2 in zip(a, b))

def verify_face(img_bytes: bytes, max_bits: int = 16) -> VerifyResult:
    if not os.path.exists(FACE_FILE):
        return VerifyResult(score=0.0, matched=False, method="face-hash")
    probe = _face_sig_from_bytes(img_bytes)
    if not probe:
        return VerifyResult(score=0.0, matched=False, method="face-hash")
    ref = json.load(open(FACE_FILE))
    # compute inverse-hamming similarity (0..1) across 4 hashes
    distances = []
    for k in ("a","p","d","w"):
        distances.append(_hamming(probe[k], ref[k]))
    # normalize assuming 64-bit hashes represented as 16 hex chars => 64 bits
    # lower distance = better; convert to similarity
    bits = 64
    sims = [1.0 - (d / bits) for d in distances]
    score = float(sum(sims) / len(sims))
    matched = all(d <= max_bits for d in distances)
    return VerifyResult(score=score, matched=matched, method="face-hash")


from .memory import memory_store, memory_recall
from .settings import get_settings
import time

VOICE_KEY = "recent_voice_match"
FACE_KEY  = "recent_face_match"

def set_recent_voice_match(matched: bool, score: float):
    memory_store(VOICE_KEY, json.dumps({"matched": bool(matched), "score": float(score), "ts": time.time()}))

def set_recent_face_match(matched: bool, score: float):
    memory_store(FACE_KEY, json.dumps({"matched": bool(matched), "score": float(score), "ts": time.time()}))

def recent_biometric_ok() -> bool:
    s = get_settings()
    now = time.time()
    def ok(key):
        raw = memory_recall(key)
        if not raw: return False
        try:
            d = json.loads(raw)
        except Exception:
            return False
        return d.get("matched") and (now - float(d.get("ts",0))) <= s.BIOMETRIC_WINDOW_SEC
    return ok(VOICE_KEY) or ok(FACE_KEY)
