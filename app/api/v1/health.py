
from fastapi import APIRouter

from app.core.config import settings


router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
async def health_check():

    return {
        "status": "success",
        "message": "AI Project Intelligence is running",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV
    }


@router.get("/configuration")
async def configuration_check():

    return {
        "application": settings.APP_NAME,
        "ai_model": settings.OLLAMA_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
        "offline_embedding": settings.EMBEDDING_OFFLINE,
        "database_configured": bool(settings.DATABASE_URL),
        "email_enabled": settings.EMAIL_ENABLED,
        "whatsapp_enabled": settings.WHATSAPP_ENABLED
    }
