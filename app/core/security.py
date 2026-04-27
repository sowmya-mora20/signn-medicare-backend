# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from fastapi import Header, HTTPException
from firebase_admin import auth


def _parse_bearer(authorization: str | None) -> str:
    if not authorization:
        return ""
    parts = authorization.split(" ")
    if len(parts) != 2 or parts[0] != "Bearer":
        return ""
    return parts[1]


def require_auth(authorization: str | None = Header(default=None)):
    token = _parse_bearer(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Missing auth token")
    try:
        return auth.verify_id_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid auth token")
