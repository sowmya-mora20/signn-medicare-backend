# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
import json
import os
from typing import Any

import firebase_admin
from firebase_admin import credentials, firestore

from .config import db_id


def _service_account() -> dict[str, Any]:
    full_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
    if full_json:
        return json.loads(full_json)

    project_id = os.getenv("FIREBASE_PROJECT_ID", "").strip()
    client_email = os.getenv("FIREBASE_CLIENT_EMAIL", "").strip()
    private_key = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n")
    if not (project_id and client_email and private_key):
        raise RuntimeError(
            "Missing Firebase credentials. Set FIREBASE_SERVICE_ACCOUNT_JSON "
            "or FIREBASE_PROJECT_ID/FIREBASE_CLIENT_EMAIL/FIREBASE_PRIVATE_KEY."
        )

    return {
        "type": "service_account",
        "project_id": project_id,
        "client_email": client_email,
        "private_key": private_key,
    }


def get_db():
    if not firebase_admin._apps:
        cred = credentials.Certificate(_service_account())
        firebase_admin.initialize_app(cred)
    return firestore.client(database_id=db_id())
