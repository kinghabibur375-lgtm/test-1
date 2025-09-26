#!/usr/bin/env python3
"""Simple hotword loop: records short chunks, posts to /api/transcribe, and prints activation state."""
import argparse, requests, sounddevice as sd, soundfile as sf, io, numpy as np, time

def record_chunk(sec=2, sr=16000):
    print("Listening...")
    data = sd.rec(int(sec*sr), samplerate=sr, channels=1, dtype='float32')
    sd.wait()
    buf = io.BytesIO()
    sf.write(buf, data, sr, format='WAV')
    buf.seek(0)
    return buf

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000/api/transcribe")
    args = ap.parse_args()
    while True:
        wav = record_chunk()
        files = {"audio": ("chunk.wav", wav.getvalue(), "audio/wav")}
        try:
            r = requests.post(args.url, files=files, timeout=20)
            j = r.json()
            print(j)
            if j.get("activated"):
                print("🔥 Hotword detected — Infinity is at your command.")
        except Exception as e:
            print("error:", e)
        time.sleep(0.2)

if __name__ == "__main__":
    main()
