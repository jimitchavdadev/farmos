from fastapi import APIRouter

from app.api.v1.endpoints import auth, fields, finance, health, operations

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(fields.router)
api_router.include_router(operations.router)
api_router.include_router(finance.router)
