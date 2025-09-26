# Infinity — Royal Digital Solution
A Jarvis-like personal AI agent named **Infinity**: web + voice (Whisper STT + pluggable TTS), Retrieval-Augmented Generation (RAG), memory, tool registry, and approval gates.

## Features
- 🔊 **Voice**: Offline/local **Whisper** speech-to-text + pluggable TTS (default: `pyttsx3`, optional: ElevenLabs).
- 🌐 **Web tools**: search (via SerpAPI or Bing Web Search) and web-read (requests + trafilatura).
- 📚 **RAG**: FAISS + sentence-transformers for company docs.
- 🧠 **Memory**: SQLite (structured) + FAISS (semantic).
- 🧰 **Tool Registry**: Drop-in tools via a decorator (`@tool`), auto-discovery.
- 🔒 **Approvals**: High-risk tools require explicit owner approval token.
- 🧪 **Evals**: Simple YAML-driven tests.
- 🐳 **Dockerized**: FastAPI backend + optional Vite/Next frontend.
- ☁️ **Deploy**: Docker (local), Fly.io/Render, or any VM. Frontend can be served statically or with Vercel.

## Quick Start (Local)
1. **Prereqs**: Python 3.10+, ffmpeg, git
2. Clone & install:
   ```bash
   git clone https://github.com/your-org/infinity-agent.git
   cd infinity-agent
   python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Env**: copy and edit
   ```bash
   cp .env.example .env
   # Add SERPAPI_KEY or BING_SEARCH_KEY (optional), ELEVENLABS_API_KEY (optional)
   # Set ADMIN_APPROVAL_TOKEN to any strong secret
   ```
4. **Run backend**:
   ```bash
   uvicorn infinity.app:app --reload --port 8000
   ```
5. **Test Chat** (terminal):
   ```bash
   python -m infinity.cli --text "Infinity, summarize the latest on LLMs (with sources)."
   ```
6. **Voice demo** (STT -> LLM -> TTS):
   ```bash
   python -m infinity.voice.voice_demo --input_mic --speak
   ```
7. **Doc indexing (RAG)**:
   ```bash
   python -m infinity.rag.index_docs ./sample_docs
   ```

## With Docker
```bash
docker build -t infinity-backend -f docker/backend.Dockerfile .
docker run --rm -it -p 8000:8000 --env-file .env -v $PWD/data:/app/data infinity-backend
```

## Deploy (Render/Fly)
- Push to GitHub, connect the repo.
- Use Dockerfile `docker/backend.Dockerfile` as the deploy target.
- Set env vars from `.env` in provider dashboard.
- Point `assistant.royaldigitalsolution.com` to your frontend; backend behind HTTPS.

## API
- `POST /api/agent` — Chat/command endpoint.
- `POST /api/transcribe` — Whisper STT (audio file or live chunk).
- `POST /api/speak` — TTS (returns WAV/MP3).
- `POST /api/approve` — Approve pending action by `pending_id`.

## Safety Notes
- Infinity never executes side-effecting tools without a valid `ADMIN_APPROVAL_TOKEN` or explicit approval.
- Web scraping respects robots.txt automatically when possible; prefer official APIs.

---
(c) Royal Digital Solution — MIT License


## Identity & Activation
- **Activation phrase**: `"The King is Here"` (text or voice). After saying it, Infinity grants control for 10 minutes.
- Greets you as **its King** and follows only your commands after activation.
- Configure in `.env` via `ACTIVATION_PHRASE` and `OWNER_NAME`.

## New Tools
- `math.solve` — reliable math via SymPy
- `lang.detect` — language identification
- `lang.translate` — translate to English (`en`) or Bengali (`bn`)
- `image.generate` — image generation stub (wire to provider of choice)

### Run examples
```bash
# Activate
python -m infinity.cli --text "The King is Here"

# Math
python -m infinity.cli --tool math.solve --args '{"expr":"integrate(sin(x), (x,0,3.14159))"}'

# Detect + translate to Bengali
python -m infinity.cli --tool lang.detect --args '{"text":"Bonjour le monde"}'
python -m infinity.cli --tool lang.translate --args '{"text":"How are you?","target":"bn"}'

# Image (stub payload)
python -m infinity.cli --tool image.generate --args '{"prompt":"a futuristic city at sunrise"}'
```


## Coding & Systems Tools
- `code.python.run` — run short Python snippets in a constrained subprocess
- `code.shell.run` — run Linux shell commands (requires admin approval)
- `code.cxx.compile` — try compile & run C/C++ if `g++` available (requires approval)
- Uses timeouts and output caps to reduce risk; for heavy jobs use Docker.

### Examples
```bash
python -m infinity.cli --tool code.python.run --args '{"code":"print(sum(i*i for i in range(1000)))"}'
python -m infinity.cli --tool code.shell.run --args '{"cmd":"uname -a && python --version"}'
python -m infinity.cli --tool code.cxx.compile --args '{"code":"#include <bits/stdc++.h>
int main(){std::cout<<42;}
"}'
```

## Learning from the Web (controlled)
- `learn.url` — fetch a page and add its content to the RAG index for future reasoning.
```bash
python -m infinity.cli --tool learn.url --args '{"url":"https://example.com/your-doc"}'
```

## Internet Access
Infinity already supports `web.search` and `web.read`. Add API keys in `.env` for real results.

## Legal & Compliance
Infinity can help **research laws** across countries using `web.search` + sources, but it is **not a lawyer** and may not be current. Always verify jurisdiction-specific advice with a qualified professional and official sources.

## Grammar & Copywriting
These rely on your connected LLM in `llm.py`. Connect OpenAI/Anthropic/Ollama to unlock advanced drafting, rewriting, error explanation, and multi-language copy.



## Biometric Activation (Voice + Face)
Infinity now supports **two-factor identity** in addition to the activation phrase **"The King is Here"**.

### Enroll once (admin only)
```bash
# voice enrollment (say the phrase in a clean sample)
curl -H "X-Admin-Token: $ADMIN_APPROVAL_TOKEN" -F "audio=@/path/king-phrase.wav" http://localhost:8000/api/enroll/voice

# face enrollment (upload a clear frontal photo of the King)
curl -H "X-Admin-Token: $ADMIN_APPROVAL_TOKEN" -F "image=@/path/king-face.jpg" http://localhost:8000/api/enroll/face
```

### Activate (voice + phrase)
1. Send a WAV saying **"The King is Here"** to `/api/transcribe`.
2. The response includes `{ activated: true, voice_verify: { matched, score } }`.
3. If `matched` is false, you can still be activated, but the client should ask for **face verify**.

### Face verify (optional second factor)
```bash
curl -F "image=@/path/live-face.jpg" http://localhost:8000/api/verify_face
# -> { matched: true/false, score: ..., method: "face-hash" }
```

> Implementation notes:
> - Voice verification uses MFCC-based cosine similarity (lightweight). For higher security, swap in a pretrained speaker-verification model (e.g., SpeechBrain ECAPA) and adjust thresholds.
> - Face verify uses OpenCV detector + multi-hash comparison. For production, consider `face_recognition` or `DeepFace` for stronger embeddings.


### Require biometrics to activate (toggle)
- By default **only the phrase** activates Infinity (backwards compatible).
- To require phrase **+ (voice or face)**, set in `.env` or environment:
  ```env
  REQUIRE_BIOMETRICS=true
  BIOMETRIC_WINDOW_SEC=90
  ```
- Client flow: say the phrase to `/api/transcribe` (records voice match) and/or call `/api/verify_face`. Then issue your command to `/api/agent`.


# New Features (Multi‑Modal, DevOps, BI, IoT, Daily Reports)

## 1) Multi‑Modal Abilities
- **Vision OCR**: `vision.ocr` (requires Tesseract installed on system)
- **Image describe**: `vision.describe`
- **Document AI**: `doc.read_pdf`, `doc.read_docx`, `doc.read_xlsx`
- **Video understanding**: `video.youtube_transcript` (YouTube Transcript API), `video.transcribe_local` (guidance)

## 2) Advanced Coding & DevOps
- **Project scaffolding**: `project.scaffold`
- **Docker build/run**: `devops.docker_build` / `devops.docker_run` (approval required)
- **GitHub integration**: `github.create_repo`, `github.commit_files`, `github.pull_request` (requires `GITHUB_TOKEN`)

## 3) Personal Knowledge + Memory
- Use `learn.url` to ingest web pages into the vector index.
- Infinity greets you as your loyal assistant after activation and keeps diary/report entries via `report.daily` and `report.get`.

## 4) Voice + AR/VR Companion (stubs/guidance)
- Voice already supported; add hotword locally by continuously calling `/api/transcribe` and checking for phrase.
- For 3D/avatar + lip‑sync, integrate a front-end (e.g., Three.js + viseme mapping).

## 5) Task Automation
- **Filesystem**: `fs.organize` (approval)
- **Webhooks/Zapier**: `zapier.hook`
- (Email/Calendar available via your chosen provider; wire with OAuth and add as tools similar to GitHub.)

## 6) Business Intelligence
- **Charts**: `bi.dashboard` saves PNG to `./data/exports` from tabular data.

## 7) Self‑Learning & Custom Skills
- Drop new tools into `backend/infinity/tools/` with the `@tool` decorator.

## 8) Cross‑Device & IoT
- **Home Assistant**: `iot.home_assistant` (set `HA_URL`, `HA_TOKEN`).

## 9) Legal & Knowledge Advisor
- Use `web.search` + `web.read` + `learn.url` with source citations. Infinity is not legal counsel.

## 10) Super Personalized Loyalty
- Activation phrase: “The King is Here 👑”. Daily reports via `report.daily`. Greeting is always royal post‑activation.

### Examples
```bash
# OCR
python -m infinity.cli --tool vision.ocr --args '{"path":"./sample_docs/scan.png"}'

# PDF read
python -m infinity.cli --tool doc.read_pdf --args '{"path":"./sample_docs/royal_intro.pdf"}'

# YouTube transcript
python -m infinity.cli --tool video.youtube_transcript --args '{"url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'

# Project scaffold
python -m infinity.cli --tool project.scaffold --args '{"name":"royal-app","files":{"README.md":"# Royal App","src/main.py":"print(\"All hail the King!\")"}}'

# Docker build/run
python -m infinity.cli --tool devops.docker_build --args '{"path":"./","tag":"infinity:test"}'
python -m infinity.cli --tool devops.docker_run --args '{"image":"infinity:test","ports":"-p 9000:8000"}'

# GitHub
python -m infinity.cli --tool github.create_repo --args '{"name":"royal-infinity","private":true}'
python -m infinity.cli --tool github.commit_files --args '{"repo":"youruser/royal-infinity","files":{"README.md":"Hello King"}}'

# Dashboard
python -m infinity.cli --tool bi.dashboard --args '{"data":[{"day":"Mon","sales":10},{"day":"Tue","sales":15}],"x":"day","y":"sales","title":"Weekly Sales"}'
```


## Scientific Knowledge & Safety
- **Search**: `science.pubmed_search`, `science.arxiv_search`, `science.wikipedia_summary`
- **Advisors**: `medical.info`, `chemistry.info`, `biology.info` — educational-only; strict safety filters avoid diagnostic advice and lab protocols.
- Always verify critical information with authoritative sources. Infinity provides research assistance, not professional medical or laboratory guidance.


## Self‑Learning (Auto‑Ingestion)
Infinity can keep itself up‑to‑date by ingesting selected sources on a schedule.

**Enable scheduler** (optional):
```env
AUTO_LEARN_ENABLED=true
AUTO_LEARN_INTERVAL_MIN=360
```

**Manage sources**:
```bash
# Add a news/RSS feed
python -m infinity.cli --tool auto.add_source --args '{"kind":"rss","value":"https://news.ycombinator.com/rss"}'

# Add a web page or docs hub
python -m infinity.cli --tool auto.add_source --args '{"kind":"urls","value":"https://royaldigitalsolution.com/blog"}'

# Track domains in PubMed or topics in arXiv
python -m infinity.cli --tool auto.add_source --args '{"kind":"pubmed","value":"diabetes AND lifestyle randomized"}'
python -m infinity.cli --tool auto.add_source --args '{"kind":"arxiv","value":"LLM retrieval evaluation"}'

# See sources
python -m infinity.cli --tool auto.list_sources

# Run once now
python -m infinity.cli --tool auto.run_once
```

The crawler fetches, extracts text, chunks, embeds, and upserts into the vector index so Infinity can cite and answer from the latest material you trust.


## Web Dashboard
A lightweight dashboard is available at **/dashboard**.

- Manage sources (URL/RSS/PubMed/arXiv)
- Trigger ingestion
- View logs
- Enable the scheduler

**Run:** start the API and open http://localhost:8000/dashboard


## Single-file runner
```bash
python main.py --port 8000
# open http://localhost:8000/dashboard
```

## Docker (root Dockerfile)
```bash
docker build -t infinity:latest .
docker run --rm -it -p 8000:8000 --env-file .env -v $PWD/data:/app/data infinity:latest
# open http://localhost:8000/dashboard
```

## Docker Compose
```bash
docker compose up --build -d
```


## Deploy Online (pick one)

### Option A — Render (zero‑ops)
1. Push this folder to GitHub.
2. In Render → New → Blueprint → select **infra/render.yaml**.
3. Set `ADMIN_APPROVAL_TOKEN` env var; a persistent disk is defined at `/app/data`.
4. Open the app URL → `/dashboard`.

### Option B — Fly.io
```bash
fly launch --no-deploy     # it will detect infra/fly.toml
fly volumes create data --size 5
fly deploy
```
Then point your domain’s DNS to Fly and enable TLS (Fly handles certs).

### Option C — Google Cloud Run
```bash
./infra/cloudrun_deploy.sh <gcp-project-id> infinity us-central1
```
Set secrets for `ADMIN_APPROVAL_TOKEN` in GCP Secret Manager. Visit `/dashboard`.

### Option D — Docker Compose + Nginx (own server or VM)
```bash
docker compose -f infra/docker-compose.prod.yml up --build -d
# point your domain (A record) to this VM's IP; add TLS via nginx-proxy or Caddy/Traefik/Certbot
```

### Option E — Kubernetes
- Edit `infra/kubernetes.yaml` (image name + domain), create a `Secret` named `infinity-secrets` with `ADMIN_APPROVAL_TOKEN`, and a `PersistentVolumeClaim` `infinity-pvc`.
- Apply: `kubectl apply -f infra/kubernetes.yaml`.
- Add DNS A/AAAA record to the Ingress controller address; obtain TLS via cert‑manager or your ingress addon.

**Health check:** `/api/health` returns `{ "status": "ok" }`.


## Offline / Online Modes

### Offline-first setup
1. Set in `.env`:
   ```env
   OFFLINE_MODE=true
   WHISPER_MODEL_NAME=base
   WHISPER_MODEL_DIR=./data/models/whisper
   ```
2. **Prefetch models while you still have internet** (or build in Docker once online):
   ```bash
   python scripts/download_models.py --name base --dir ./data/models/whisper
   ```
3. Run preflight to confirm dependencies:
   ```bash
   curl http://localhost:8000/api/preflight
   ```
4. In offline mode:
   - Web search and external science tools return a clear "Offline" message.
   - Voice STT and TTS, RAG, math, coding, OCR, dashboard all work locally.

### Online mode
- Set `OFFLINE_MODE=false` (default) and add keys in `.env` (SERPAPI/BING, GITHUB_TOKEN, etc.).
- Science tools (PubMed/arXiv/Wikipedia) and YouTube transcripts will be active.

### Docker tip (pre-bake Whisper for offline)
To bake the model into the image during build (requires internet at build-time), add before `COPY . .` in the Dockerfile:

```dockerfile
RUN python - <<'PY'
import whisper, os
os.makedirs('/opt/whisper', exist_ok=True)
whisper.load_model('base', download_root='/opt/whisper')
PY
ENV WHISPER_MODEL_DIR=/opt/whisper WHISPER_MODEL_NAME=base
```


## v13 Extras (Full-On Mode)
- **Encrypted vault** for sensitive summaries (derived from ADMIN_APPROVAL_TOKEN).
- **Long-term timeline** + **knowledge distillation** tool.
- **Context awareness** to adapt tone and focus.
- **Hotword loop script** (`scripts/hotword_loop.py`).
- **Hologram UI** at `/ui` (stub avatar).
- **VS Code Copilot example** (`examples/vscode-copilot`) + `/api/copilot/suggest` endpoint.
- **SSH deploy tool** (`deploy.ssh`) to run remote commands (approval-gated).
- **Finance & News** tools (`finance.chart`, `news.digest`).
- **Contract Analyzer / Patent / Compliance** (educational or stubbed for offline).
- **Plugin loader** (`plugins.load`) for drop-in skills.
- **Trainer** and **Simulation Lab** tools.

### TLS Quickstart
Use `infra/Caddyfile` with a Caddy reverse proxy to get automatic HTTPS in front of Docker compose.
