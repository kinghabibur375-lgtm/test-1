from .settings import get_settings

approvals_db: dict[str,bool] = {}

def require_approval(admin_token: str | None) -> bool:
    return admin_token is not None and admin_token == get_settings().ADMIN_APPROVAL_TOKEN
