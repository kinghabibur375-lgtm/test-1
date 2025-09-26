import os
from .settings import get_settings

# Minimal stub that you can wire to OpenAI/Anthropic or local model server.
def llm_complete(prompt: str) -> str:
    s = get_settings()
    # For a real deployment, call your chosen provider here.
    # Below is a tiny mock so the repo runs without keys.
    return "Mocked Infinity response (connect your LLM provider in llm.py)."
