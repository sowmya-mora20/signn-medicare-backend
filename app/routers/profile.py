# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import serialize_value

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/profile")
def get_profile(uid: str | None = None, user=Depends(require_auth)):
    target_uid = uid or user["uid"]
    if target_uid != user["uid"]:
        raise HTTPException(status_code=403, detail="Forbidden")
    snap = db.collection("users").document(target_uid).get()
    return ok(serialize_value(snap.to_dict()) if snap.exists else None)


@router.put("/profile")
def upsert_profile(payload: dict[str, Any], user=Depends(require_auth)):
    ref = db.collection("users").document(user["uid"])
    ref.set(payload, merge=True)
    snap = ref.get()
    return ok(serialize_value(snap.to_dict()) if snap.exists else None)
