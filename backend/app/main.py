import logging
from time import perf_counter

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.api.main import api_router
from app.core.config import settings
from app.core.exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
)

logger = logging.getLogger("enterprise_knowledge_hub")

tags_metadata = [
    {
        "name": "utils",
        "description": "Utility endpoints such as health checks.",
    },
    {
        "name": "auth",
        "description": "Authentication and account access endpoints.",
    },
    {
        "name": "users",
        "description": "User management related endpoints.",
    },
    {
        "name": "documents",
        "description": "Document listing and knowledge source endpoints.",
    },
    {
        "name": "dashboard",
        "description": "Dashboard summary and statistics endpoints.",
    },
    {
        "name": "ai",
        "description": "AI question answering endpoints.",
    },
    {
        "name": "audit-logs",
        "description": "Administrative audit trail endpoints.",
    },
]

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
    openapi_tags=tags_metadata,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request, call_next):
    start_time = perf_counter()
    response = await call_next(request)
    duration = perf_counter() - start_time

    logger.info(
        "%s %s -> %s (%.3fs)",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )

    return response


app.add_exception_handler(
    HTTPException,
    http_exception_handler,
)
app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.include_router(
    api_router,
    prefix=settings.API_V1_STR,
)
