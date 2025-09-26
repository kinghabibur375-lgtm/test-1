#!/usr/bin/env python3
"""Infinity — single-file launcher.

Usage:
  python main.py            # runs on 0.0.0.0:8000
  python main.py --port 9000
  python main.py --host 127.0.0.1 --reload
"""
import argparse, uvicorn, os, sys
# Make sure backend is on path
sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))
from infinity.app import app

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--reload", action="store_true")
    return p.parse_args()

if __name__ == "__main__":
    ns = parse_args()
    uvicorn.run(app, host=ns.host, port=ns.port, reload=ns.reload)
