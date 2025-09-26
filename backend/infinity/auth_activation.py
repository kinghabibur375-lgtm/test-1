import time
from .settings import get_settings
from .memory import memory_store, memory_recall

ACTIVATE_KEY = "activation_ts"

def is_activated() -> bool:
    ts = memory_recall(ACTIVATE_KEY)
    if not ts:
        return False
    try:
        ts = float(ts)
    except Exception:
        return False
    # valid for 10 minutes
    return (time.time() - ts) < 600

def try_activate_from_text(text: str) -> bool:
    phrase = get_settings().ACTIVATION_PHRASE.lower().strip()
    if phrase in (text or "").lower():
        memory_store(ACTIVATE_KEY, str(time.time()))
        return True
    return False
