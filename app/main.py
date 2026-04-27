# Developed by DeployH AI Technologies Private Limited, Hyderabad as part of SIGNN Readiness Platform (SIGNN.co)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import read_origins
from .core.http import register_exception_handlers
from .routers.appointments import router as appointments_router
from .routers.health import router as health_router
from .routers.medicines import router as medicines_router
from .routers.notifications import router as notifications_router
from .routers.patients import router as patients_router
from .routers.prescriptions import router as prescriptions_router
from .routers.profile import router as profile_router
from .routers.queue import router as queue_router
from .routers.reviews import router as reviews_router
from .routers.sarvam import router as sarvam_router

app = FastAPI(title="SIGNN FastAPI Backend", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=read_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)

# Public health route
app.include_router(health_router)

# Protected feature routes
app.include_router(profile_router)
app.include_router(patients_router)
app.include_router(appointments_router)
app.include_router(queue_router)
app.include_router(medicines_router)
app.include_router(prescriptions_router)
app.include_router(reviews_router)
app.include_router(notifications_router)
app.include_router(sarvam_router)
