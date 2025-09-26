
from .memory import memory_store, memory_recall

def update_mode(user_message: str) -> str:
    msg = (user_message or '').lower()
    mode = "general"
    if any(k in msg for k in ["code","python","bug","compile","refactor"]):
        mode = "coding"
    elif any(k in msg for k in ["deploy","docker","kubernetes","server","fly.io","render"]):
        mode = "devops"
    elif any(k in msg for k in ["contract","legal","law","compliance"]):
        mode = "legal"
    elif any(k in msg for k in ["study","paper","arxiv","pubmed","research"]):
        mode = "research"
    memory_store("last_mode", mode)
    return mode
