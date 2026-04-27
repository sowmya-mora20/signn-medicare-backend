# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from fastapi import APIRouter

from ..core.http import ok

router = APIRouter()


@router.get("/health")
def health():
    return ok({"status": "ok"})
