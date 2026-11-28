
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Application
    APP_NAME: str = "AI Project Intelligence"
    APP_ENV: str = "development"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"

    # Embedding
    EMBEDDING_MODEL: str = "./models/all-MiniLM-L6-v2"
    EMBEDDING_OFFLINE: bool = True

    # Qdrant
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION: str = "portfolio_knowledge"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Freelancer
    FREELANCER_API_BASE_URL: str = ""
    FREELANCER_API_KEY: str = ""

    # Email notification settings
    EMAIL_ENABLED: bool = True
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = "narendra.panwar2025@gmail.com"
    SMTP_PASSWORD: str = "wrckudstbazeaabe"
    EMAIL_FROM: str = "Narendra Singh"
    NOTIFICATION_EMAIL: str = "fastwebsoft@gmail.com"

    # WhatsApp notification settings
    WHATSAPP_ENABLED: bool = False
    WHATSAPP_ACCESS_TOKEN: str = ""
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    WHATSAPP_RECIPIENT_NUMBER: str = ""
    WHATSAPP_API_VERSION: str = ""

    
    FREELANCER_FETCH_MODE: str = "MOCK"
    FREELANCER_OAUTH_TOKEN: str = "d43hPiO61yxKJHGd6YsxoeSbVzCdbN"
    FREELANCER_API_URL: str = "https://www.freelancer.com"
    FREELANCER_ENABLED: bool = False
    FREELANCER_SEARCH_KEYWORDS: str = "Accounting,Accounting Software,Inventory,Inventory Management,Web Application,Python,FastAPI,Artificial Intelligence,AI,AI Chatbot,ERP,CRM"
    FREELANCER_PROJECT_LIMIT: int = 10
    FREELANCER_MOCK_JSON: str = "tests/fixtures/freelancer_projects.json"


    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
