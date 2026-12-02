from fastapi import APIRouter

from app.api.routes import auth, dashboard, security

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(security.router)
api_router.include_router(dashboard.router)
