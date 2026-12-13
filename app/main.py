from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import api_router
from app.core.config import settings
from app.core.exceptions import BusinessError
from app.schemas.common import HealthResponse

TAGS_METADATA = [
    {
        "name": "Health",
        "description": "Ilova va server holatini tekshirish endpointi.",
    },
    {
        "name": "Auth",
        "description": "Ro'yxatdan o'tish, JWT login/refresh va foydalanuvchi profili.",
    },
    {
        "name": "Provider",
        "description": "Xizmat ko'rsatuvchi kabineti: profil, xizmatlar, ish vaqti, slotlar va navbatlar.",
    },
    {
        "name": "Catalog",
        "description": "Mijozlar va mehmonlar uchun faol provider'lar, xizmatlar va bo'sh slotlar katalogi.",
    },
    {
        "name": "Appointments",
        "description": "Mijozlar uchun navbat band qilish, tarixni ko'rish va bekor qilish.",
    },
    {
        "name": "Telegram",
        "description": "Foydalanuvchi hisobini Telegram bot bilan bog'lash endpointlari.",
    },
]

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "NavbatGo — online navbat olish tizimi REST API.\n\n"
        "Autentifikatsiya: `POST /api/v1/auth/login` orqali JWT Bearer token olinadi.\n"
        "Biznes xatolar yagona formatda qaytariladi: `{\"detail\": \"...\", \"code\": \"...\"}`."
    ),
    version="0.1.0",
    debug=settings.DEBUG,
    openapi_tags=TAGS_METADATA,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError) -> JSONResponse:
    """BusinessError xatolarini yagona JSON formatida qaytaradi."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "code": exc.code},
    )


app.include_router(api_router)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Ilova ishlayotganini tekshirish uchun health endpointi."""
    return HealthResponse(status="ok")
