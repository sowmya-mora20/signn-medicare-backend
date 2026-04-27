# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends
from firebase_admin import firestore

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import serialize_value

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/patients")
def list_patients(q: str = "", _=Depends(require_auth)):
    rows = [serialize_value(x.to_dict()) for x in db.collection("patients").stream()]
    qv = q.strip().lower()
    if qv:
        rows = [
            p
            for p in rows
            if qv in str(p.get("name", "")).lower()
            or qv in str(p.get("uid", "")).lower()
            or qv in str(p.get("phone", ""))
        ]
    rows.sort(key=lambda r: str(r.get("createdAt", "")), reverse=True)
    return ok(rows)


@router.post("/patients")
def create_patient(payload: dict[str, Any], user=Depends(require_auth)):
    count = sum(1 for _ in db.collection("patients").stream())
    uid = f"PT-{datetime.now().year}-{str(count + 1).zfill(4)}"
    db.collection("patients").document(uid).set(
        {
            **payload,
            "uid": uid,
            "visits": 0,
            "createdAt": firestore.SERVER_TIMESTAMP,
            "createdBy": user["uid"],
        }
    )
    return ok({"uid": uid})
