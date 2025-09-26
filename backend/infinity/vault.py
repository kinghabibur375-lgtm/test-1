import os, json
from cryptography.fernet import Fernet, InvalidToken
from .settings import get_settings

VAULT_PATH = "./data/vault.enc"
KEY_PATH = "./data/vault.key"

def _get_key() -> bytes:
    s = get_settings()
    # Derive from ADMIN_APPROVAL_TOKEN for simplicity (not best-practice KDF)
    token = (os.getenv("ADMIN_APPROVAL_TOKEN") or "changeme").encode("utf-8")
    # Pad/crop to 32 bytes and urlsafe base64 encode
    import base64, hashlib
    h = hashlib.sha256(token).digest()
    return base64.urlsafe_b64encode(h)

def vault_put(obj: dict):
    os.makedirs("./data", exist_ok=True)
    key = _get_key()
    f = Fernet(key)
    payload = json.dumps(obj).encode("utf-8")
    enc = f.encrypt(payload)
    with open(VAULT_PATH, "wb") as fp:
        fp.write(enc)
    return {"ok": True, "path": VAULT_PATH}

def vault_get():
    key = _get_key()
    f = Fernet(key)
    try:
        data = open(VAULT_PATH, "rb").read()
    except FileNotFoundError:
        return {}
    try:
        dec = f.decrypt(data)
        return json.loads(dec.decode("utf-8"))
    except InvalidToken:
        return {"error":"Invalid key/token for vault"}
