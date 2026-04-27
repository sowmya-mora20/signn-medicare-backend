# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from firebase_admin import firestore

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import normalize_date, serialize_doc, serialize_value, today_ymd

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/queue")
def list_queue(date: str | None = None, _=Depends(require_auth)):
    target = date or today_ymd()
    docs = [serialize_doc(x) for x in db.collection("queue").stream()]
    docs = [r for r in docs if normalize_date(r.get("date")) == target]
    docs.sort(key=lambda r: int(r.get("queueNumber", 0)))
    return ok(docs)


@router.post("/queue")
def add_queue(payload: dict[str, Any], user=Depends(require_auth)):
    date = str(payload.get("date") or today_ymd())
    rows = [serialize_value(x.to_dict()) for x in db.collection("queue").stream()]
    today_rows = [r for r in rows if normalize_date(r.get("date")) == date]
    ref = db.collection("queue").document()
    ref.set(
        {
            **payload,
            "queueNumber": len(today_rows) + 1,
            "status": "Waiting",
            "date": date,
            "createdAt": firestore.SERVER_TIMESTAMP,
            "createdBy": user["uid"],
        }
    )
    return ok({"id": ref.id})


@router.patch("/queue")
def patch_queue(payload: dict[str, Any], user=Depends(require_auth)):
    doc_id = str(payload.get("docId", "")).strip()
    status = str(payload.get("status", "")).strip()
    if not doc_id or not status:
        raise HTTPException(status_code=400, detail="docId and status are required")
    db.collection("queue").document(doc_id).update(
        {
            "status": status,
            "updatedAt": firestore.SERVER_TIMESTAMP,
            "updatedBy": user["uid"],
        }
    )
    return ok({"docId": doc_id, "status": status})
