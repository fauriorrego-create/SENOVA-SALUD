from fastapi import APIRouter

from app.presentation.api.v1.endpoints.health import router as health_router
from app.presentation.api.v1.endpoints.lab import router as lab_router
from app.presentation.api.v1.endpoints.xray import router as xray_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(xray_router)
api_v1_router.include_router(lab_router)
