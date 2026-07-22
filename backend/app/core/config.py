import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    PROJECT_NAME = os.getenv(
        "PROJECT_NAME",
        "Enterprise Knowledge Hub",
    )
    PROJECT_DESCRIPTION = os.getenv(
        "PROJECT_DESCRIPTION",
        "Enterprise knowledge management and AI Q&A platform",
    )
    PROJECT_VERSION = os.getenv(
        "PROJECT_VERSION",
        "0.1.0",
    )
    API_V1_STR = os.getenv(
        "API_V1_STR",
        "/api/v1",
    )
    DEBUG = os.getenv(
        "DEBUG",
        "true",
    ).lower() == "true"
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./enterprise_knowledge_hub.db",
    )
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "change-me-in-production-secret-key-32",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    RATE_LIMIT_PER_MINUTE = int(
        os.getenv("RATE_LIMIT_PER_MINUTE", "60")
    )
    BACKEND_CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "BACKEND_CORS_ORIGINS",
            "http://localhost:3000,http://localhost:5173,http://localhost:5174",
        ).split(",")
        if origin.strip()
    ]
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
    MAX_UPLOAD_SIZE = int(
        os.getenv("MAX_UPLOAD_SIZE", str(10 * 1024 * 1024))
    )
    LLM_ENABLED = os.getenv("LLM_ENABLED", "false").lower() == "true"
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL = os.getenv(
        "LLM_BASE_URL",
        "https://api.openai.com/v1",
    ).rstrip("/")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
    LLM_TIMEOUT_SECONDS = int(os.getenv("LLM_TIMEOUT_SECONDS", "45"))
    LLM_KNOWLEDGE_TOP_K = int(os.getenv("LLM_KNOWLEDGE_TOP_K", "5"))
    LLM_DOCUMENT_MAX_CHARS = int(
        os.getenv("LLM_DOCUMENT_MAX_CHARS", "4000")
    )


settings = Settings()
