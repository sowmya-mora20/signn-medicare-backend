# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
import os


def read_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "*").strip()
    if raw == "*":
        return ["*"]
    return [x.strip() for x in raw.split(",") if x.strip()]


def db_id() -> str:
    return os.getenv("FIREBASE_DATABASE_ID", "signn-medicare")


def sarvam_key() -> str:
    return os.getenv("SARVAM_API_KEY", "").strip()


def sarvam_url() -> str:
    return os.getenv("SARVAM_STT_URL", "https://api.sarvam.ai/speech-to-text").strip()
