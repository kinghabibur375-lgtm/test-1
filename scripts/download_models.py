#!/usr/bin/env python3
"""Download Whisper model ahead of time for offline use."""
import os, argparse, whisper
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=os.environ.get("WHISPER_MODEL_NAME","base"))
    ap.add_argument("--dir", default=os.environ.get("WHISPER_MODEL_DIR","./data/models/whisper"))
    ns = ap.parse_args()
    Path(ns.dir).mkdir(parents=True, exist_ok=True)
    print(f"Downloading Whisper model '{ns.name}' into {ns.dir} ...")
    whisper.load_model(ns.name, download_root=ns.dir)
    print("Done.")
if __name__ == "__main__":
    main()
