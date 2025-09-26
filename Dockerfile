# Dockerfile — Infinity v13.1 (stable base + clean apt install)
FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive     PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1

# System deps: ffmpeg (Whisper), tesseract (OCR), sox (audio), and common libs
RUN apt-get update && apt-get install -y --no-install-recommends     ffmpeg tesseract-ocr tesseract-ocr-eng sox     curl ca-certificates git build-essential pkg-config     libgl1 libglib2.0-0 libsm6 libxext6 libxrender1  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for better layer caching
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

EXPOSE 8000

# Health check (Render/Fly-friendly)
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3   CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health').read()" || exit 1

CMD ["python","main.py","--host","0.0.0.0","--port","8000"]
