# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from firebase_admin import firestore

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import normalize_date, serialize_value, today_ymd

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/appointments")
def list_appointments(date: str | None = None, _=Depends(require_auth)):
    target = date or today_ymd()
    rows = [serialize_value(x.to_dict()) for x in db.collection("appointments").stream()]
    rows = [r for r in rows if normalize_date(r.get("date")) == target]
    rows.sort(key=lambda r: str(r.get("slot", "")))
    return ok(rows)


@router.post("/appointments")
def create_appointment(payload: dict[str, Any], user=Depends(require_auth)):
    patient_uid = str(payload.get("patientUid", "")).strip()
    if not patient_uid:
        raise HTTPException(status_code=400, detail="patientUid is required")

    count = sum(1 for _ in db.collection("appointments").stream())
    appt_id = f"APT-{str(count + 1).zfill(4)}"
    db.collection("appointments").document(appt_id).set(
        {
            **payload,
            "apptId": appt_id,
            "status": "Booked",
            "createdAt": firestore.SERVER_TIMESTAMP,
            "createdBy": user["uid"],
        }
    )

    patient_ref = db.collection("patients").document(patient_uid)
    patient_snap = patient_ref.get()
    if patient_snap.exists:
        visits = int((patient_snap.to_dict() or {}).get("visits", 0)) + 1
        patient_ref.update({"visits": visits, "updatedAt": firestore.SERVER_TIMESTAMP})

    return ok({"apptId": appt_id})


@router.patch("/appointments")
def patch_appointment(payload: dict[str, Any], user=Depends(require_auth)):
    appt_id = str(payload.get("apptId", "")).strip()
    status = str(payload.get("status", "")).strip()
    extra = payload.get("extra") or {}
    if not appt_id or not status:
        raise HTTPException(status_code=400, detail="apptId and status are required")

    db.collection("appointments").document(appt_id).update(
        {
            "status": status,
            **extra,
            "updatedAt": firestore.SERVER_TIMESTAMP,
            "updatedBy": user["uid"],
        }
    )
    return ok({"apptId": appt_id, "status": status})
