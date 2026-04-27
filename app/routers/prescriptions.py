# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from typing import Any

from fastapi import APIRouter, Depends
from firebase_admin import firestore

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import serialize_doc

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/prescriptions")
def list_prescriptions(apptId: str | None = None, doctorId: str | None = None, _=Depends(require_auth)):
    col = db.collection("prescriptions")

    if apptId:
        docs = list(col.where("apptId", "==", apptId).limit(1).stream())
        row = serialize_doc(docs[0]) if docs else None
        return ok(row)

    if doctorId:
        rows = [serialize_doc(x) for x in col.where("doctorId", "==", doctorId).stream()]
        rows.sort(key=lambda r: str(r.get("createdAt", "")), reverse=True)
        return ok(rows)

    return ok([serialize_doc(x) for x in col.stream()])


@router.post("/prescriptions")
def create_prescription(payload: dict[str, Any], user=Depends(require_auth)):
    ref = db.collection("prescriptions").document()
    ref.set(
        {
            **payload,
            "createdAt": firestore.SERVER_TIMESTAMP,
            "createdBy": user["uid"],
        }
    )
    return ok({"id": ref.id})
