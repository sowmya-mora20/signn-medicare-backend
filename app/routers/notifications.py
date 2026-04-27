# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from firebase_admin import firestore

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import serialize_doc

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/notifications")
def list_notifications(unreadOnly: bool = False, limit: int = 50, user=Depends(require_auth)):
    limit = max(1, min(limit, 200))
    uid = user["uid"]

    profile_snap = db.collection("users").document(uid).get()
    role = ""
    if profile_snap.exists:
        role = str((profile_snap.to_dict() or {}).get("role", "")).strip()

    rows = [serialize_doc(x) for x in db.collection("notifications").stream()]
    filtered = []
    for row in rows:
        target_user = str(row.get("targetUserId", "")).strip()
        target_role = str(row.get("targetRole", "")).strip()
        is_broadcast = bool(row.get("broadcast", False))
        read_by = row.get("readBy") or []
        is_read = uid in read_by

        visible = is_broadcast or target_user == uid or (target_role and role and target_role == role)
        if not visible:
            continue
        if unreadOnly and is_read:
            continue

        row["isRead"] = is_read
        filtered.append(row)

    filtered.sort(key=lambda r: str(r.get("createdAt", "")), reverse=True)
    return ok(filtered[:limit])


@router.post("/notifications")
def create_notification(payload: dict[str, Any], user=Depends(require_auth)):
    ref = db.collection("notifications").document()
    ref.set(
        {
            "title": str(payload.get("title", "")).strip(),
            "message": str(payload.get("message", "")).strip(),
            "type": str(payload.get("type", "info")).strip() or "info",
            "targetUserId": str(payload.get("targetUserId", "")).strip(),
            "targetRole": str(payload.get("targetRole", "")).strip(),
            "broadcast": bool(payload.get("broadcast", False)),
            "meta": payload.get("meta") if isinstance(payload.get("meta"), dict) else {},
            "readBy": [],
            "createdAt": firestore.SERVER_TIMESTAMP,
            "createdBy": user["uid"],
        }
    )
    return ok({"id": ref.id})


@router.patch("/notifications")
def mark_notification(payload: dict[str, Any], user=Depends(require_auth)):
    notification_id = str(payload.get("notificationId", "")).strip()
    read = bool(payload.get("read", True))
    if not notification_id:
        raise HTTPException(status_code=400, detail="notificationId is required")

    ref = db.collection("notifications").document(notification_id)
    if read:
        ref.update(
            {
                "readBy": firestore.ArrayUnion([user["uid"]]),
                "updatedAt": firestore.SERVER_TIMESTAMP,
            }
        )
    else:
        ref.update(
            {
                "readBy": firestore.ArrayRemove([user["uid"]]),
                "updatedAt": firestore.SERVER_TIMESTAMP,
            }
        )
    return ok({"notificationId": notification_id, "read": read})
