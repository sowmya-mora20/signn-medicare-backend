# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from fastapi import APIRouter, Depends

from ..core.firebase import get_db
from ..core.http import ok
from ..core.security import require_auth
from ..core.utils import serialize_doc

router = APIRouter(prefix="/api")
db = get_db()


@router.get("/medicines")
def list_medicines(_=Depends(require_auth)):
    docs = [serialize_doc(x) for x in db.collection("medicine_products").stream()]
    return ok(docs)
