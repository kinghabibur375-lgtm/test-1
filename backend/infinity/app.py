from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Header
from fastapi.responses import StreamingResponse, JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from .settings import get_settings
from .context_mode import update_mode
from .llm import llm_complete
from .memory import memory_store, memory_recall
from .tools.registry import tool_registry, ToolCall, run_tool_with_policy
from .voice.stt import transcribe_file
from .biometric_auth import enroll_voice, verify_voice, enroll_face, verify_face, set_recent_voice_match, set_recent_face_match, recent_biometric_ok
from .voice.tts import synthesize_speech
from .webutils import web_search_api, fetch_and_extract
from .rag.query import rag_query
from .approvals import approvals_db, require_approval
from .preflight import run_all as preflight_run
import io, uuid
from .auth_activation import is_activated, try_activate_from_text
from .settings import get_settings
from .context_mode import update_mode

app = FastAPI(title="Infinity API")
from .auto_learn import start_scheduler
start_scheduler()
app.mount('/static', StaticFiles(directory=str(__import__('pathlib').Path(__file__).parent / 'static')), name='static')
templates = Jinja2Templates(directory=str(__import__('pathlib').Path(__file__).parent / 'templates'))

@app.get("/api/health")
def health():
    return {"status":"ok"}

@app.get("/api/preflight")
def preflight():
    return preflight_run()

class ChatRequest(ToolCall):
    message: str
    session_id: str | None = None
    speak: bool = False

@app.post("/api/agent")
async def agent_endpoint(req: ChatRequest, x_admin_token: str | None = Header(default=None)):
    # Activation phrase check
    s = get_settings()
    if try_activate_from_text(req.message):
        # If STRICT biometrics are required, enforce a recent voice or face match
        if s.REQUIRE_BIOMETRICS and not recent_biometric_ok():
            return {"answer": "Biometric verification required. Please speak the phrase into /api/transcribe or verify your face via /api/verify_face.", "activated": False, "biometrics":"required"}
        return {"answer": f"Welcome back, my King, {s.OWNER_NAME}. I am at your command.", "activated": True, "biometrics": ("required" if s.REQUIRE_BIOMETRICS else "optional")}
    if not is_activated():
        return {"answer": f"Say the activation phrase to proceed: '{s.ACTIVATION_PHRASE}'."}

    # 1) Tool routed if explicit
    if req.tool_name:
        result = await run_tool_with_policy(req, x_admin_token)
        return result

    # 2) Otherwise: general chat + optional retrieval
    context_chunks = rag_query(req.message) or []
    web_snippets = []
    if any(k in req.message.lower() for k in ["latest","today","current","news","price","update"]):
        web_snippets = web_search_api(req.message)

    prompt = f"""You are Infinity, a loyal AI assistant for Royal Digital Solution.
Capabilities: scientific reasoning across math/physics/chemistry/biology; coding across many languages; document & vision OCR; web research with citations.
Safety rules:
- Educational medical info only; DO NOT diagnose, prescribe, or give dosing.
- No step-by-step lab or chemical synthesis protocols. Discuss concepts & safety only.
- When unsure, ask for more context and cite sources.
Tone: greet the King respectfully after activation, be concise and source-aware.
Mode: {update_mode(req.message)}\nUser: {req.message}
RAG context: {context_chunks}
Web snippets: {web_snippets}
"""
    answer = llm_complete(prompt)
    if answer and isinstance(answer,str):
        answer = f"My King, {answer}"

    if req.speak:
        audio_bytes = synthesize_speech(answer)
        return StreamingResponse(io.BytesIO(audio_bytes), media_type="audio/wav")

    return {"answer": answer, "sources": web_snippets[:5]}

@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    data = await audio.read()
    text = transcribe_file(data, audio.filename)
    activated = try_activate_from_text(text)
    bio = None
    if activated:
        biores = verify_voice(data)
        bio = {"score": biores.score, "matched": biores.matched, "method": biores.method}
        set_recent_voice_match(biores.matched, biores.score)
        if not biores.matched:
            # keep activation but signal weak voice match
            pass
    return {"text": text, "activated": activated, "voice_verify": bio}

class SpeakReq(ToolCall):
    text: str

@app.post("/api/speak")
async def speak(req: SpeakReq):
    audio_bytes = synthesize_speech(req.text)
    return StreamingResponse(io.BytesIO(audio_bytes), media_type="audio/wav")

class ApproveReq:
    pending_id: str

@app.post("/api/approve/{pending_id}")
async def approve(pending_id: str, x_admin_token: str | None = Header(default=None)):
    if not require_approval(x_admin_token):
        raise HTTPException(status_code=403, detail="Invalid admin token")
    approvals_db[pending_id] = True
    return {"approved": True, "pending_id": pending_id}


@app.post("/api/enroll/voice")
async def enroll_voice_api(audio: UploadFile = File(...), x_admin_token: str | None = Header(default=None)):
    if not require_approval(x_admin_token):
        raise HTTPException(status_code=403, detail="Invalid admin token")
    data = await audio.read()
    res = enroll_voice(data)
    return res

@app.post("/api/enroll/face")
async def enroll_face_api(image: UploadFile = File(...), x_admin_token: str | None = Header(default=None)):
    if not require_approval(x_admin_token):
        raise HTTPException(status_code=403, detail="Invalid admin token")
    data = await image.read()
    res = enroll_face(data)
    return res


@app.post("/api/verify_face")
async def verify_face_api(image: UploadFile = File(...)):
    data = await image.read()
    res = verify_face(data)
    set_recent_face_match(res.matched, res.score)
    # We do not automatically toggle activation; combine with phrase for strong auth on the client side.
    return {"matched": res.matched, "score": res.score, "method": res.method}


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

# REST endpoints mirroring tools for the dashboard
from .auto_learn import list_sources as _list_sources, add_source as _add_source, crawl_once as _crawl_once
from .auto_learn import AUTO_LOG_PATH

@app.get("/api/auto/sources")
def api_list_sources():
    return _list_sources()

@app.post("/api/auto/add")
def api_add_source(payload: dict):
    return _add_source(payload.get("kind"), payload.get("value"))

@app.post("/api/auto/run")
def api_run_once():
    return _crawl_once()

@app.get("/api/auto/logs")
def api_logs():
    try:
        with open(AUTO_LOG_PATH, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except Exception:
        return HTMLResponse("")
    
@app.post("/api/auto/enable")
def api_enable():
    from .auto_learn import start_scheduler
    ok = start_scheduler()
    return {"enabled": bool(ok)}


@app.get("/ui", response_class=HTMLResponse)
def ui_hologram(request: Request):
    return templates.TemplateResponse("ui/index.html", {"request": request})


class CopilotReq(BaseModel):
    code: str
    language: str | None = None

@app.post("/api/copilot/suggest")
def copilot_suggest(req: CopilotReq):
    # Wire to llm.py for real suggestions; here we echo a placeholder.
    return {"suggestion": "Consider extracting a function and adding type hints."}
