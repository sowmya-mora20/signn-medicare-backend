# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from ..core.config import sarvam_key, sarvam_url
from ..core.http import ok
from ..core.security import require_auth

router = APIRouter(prefix="/api")


@router.post("/sarvam/stt")
async def sarvam_stt(
    file: UploadFile = File(...),
    language_code: str | None = Form(default=None),
    model: str = Form(default="saaras:v3"),
    with_timestamps: str = Form(default="false"),
    _=Depends(require_auth),
):
    api_key = sarvam_key()
    if not api_key:
        raise HTTPException(status_code=500, detail="SARVAM_API_KEY not configured on backend")

    file_bytes = await file.read()
    files = {"file": (file.filename or "recording.webm", file_bytes, file.content_type or "audio/webm")}
    data = {"model": model, "with_timestamps": with_timestamps}
    if language_code:
        data["language_code"] = language_code

    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(
            sarvam_url(),
            headers={"api-subscription-key": api_key},
            data=data,
            files=files,
        )

    if response.status_code >= 400:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"Sarvam API error {response.status_code}: {response.text}",
        )

    payload = response.json()
    return ok({"transcript": payload.get("transcript", ""), "raw": payload})
