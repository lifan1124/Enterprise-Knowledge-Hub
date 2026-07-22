from fastapi import APIRouter

from app.api.routes import ai, audit, auth, dashboard, documents, users, utils

api_router = APIRouter()

api_router.include_router(utils.router)
api_router.include_router(auth.router)
api_router.include_router(audit.router)
api_router.include_router(users.router)
api_router.include_router(documents.router)
api_router.include_router(dashboard.router)
api_router.include_router(ai.router)
