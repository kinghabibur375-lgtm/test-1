from .registry import tool
from ..settings import get_settings
from youtube_transcript_api import YouTubeTranscriptApi
import re, os, tempfile, json
from moviepy.editor import VideoFileClip
import subprocess

def _yt_id(url: str):
    m = re.search(r"v=([A-Za-z0-9_-]{6,})", url)
    if m: return m.group(1)
    m = re.search(r"youtu\.be/([A-Za-z0-9_-]{6,})", url)
    return m.group(1) if m else None

@tool(name="video.youtube_transcript", description="Fetch and return YouTube transcript if available.")
def yt_transcript(args: dict):
    s = get_settings()
    if s.OFFLINE_MODE:
        return {"error":"Offline mode: network calls disabled"}
    url = args.get("url")
    vid = _yt_id(url or "")
    if not vid:
        return {"error":"Provide a valid YouTube URL"}
    try:
        s = YouTubeTranscriptApi.get_transcript(vid)
        text = " ".join([t['text'] for t in s])
        return {"text": text[:20000]}
    except Exception as e:
        return {"error": str(e)}

@tool(name="video.transcribe_local", description="Transcribe local video file audio using Whisper through /api/transcribe (client must split to audio).")
def local_transcribe(args: dict):
    # Guidance tool only; actual STT handled by /api/transcribe
    return {"note":"Extract audio track (e.g., ffmpeg -i file.mp4 -vn -ac 1 -ar 16000 out.wav) and POST to /api/transcribe."}
