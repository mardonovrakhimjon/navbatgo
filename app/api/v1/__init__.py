from fastapi import APIRouter

from app.api.v1.appointments import router as appointments_router
from app.api.v1.auth import router as auth_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.provider import router as provider_router
from app.api.v1.telegram import router as telegram_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(catalog_router)
api_router.include_router(provider_router)
api_router.include_router(appointments_router)
api_router.include_router(telegram_router)
