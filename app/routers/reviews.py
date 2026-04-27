# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from typing import Any

from fastapi import APIRouter, Depends
from firebase_admin import firestore

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import serialize_value

router = APIRouter(prefix="/api")
db = get_db()


@router.post("/md-reviews")
def create_md_review(payload: dict[str, Any], user=Depends(require_auth)):
    ref = db.collection("md_reviews").document()
    ref.set(
        {
            **payload,
            "createdAt": firestore.SERVER_TIMESTAMP,
            "createdBy": user["uid"],
        }
    )
    return ok({"id": ref.id})


@router.get("/pending-reviews")
def pending_reviews(_=Depends(require_auth)):
    docs = (
        db.collection("appointments")
        .where("status", "==", "Completed")
        .where("mdReviewed", "==", False)
        .stream()
    )
    rows = [serialize_value(x.to_dict()) for x in docs]
    return ok(rows)
