from fastapi import APIRouter
from .routes import auth

api_router = APIRouter()

# Подключаем роутеры
api_router.include_router(auth.router, tags=["Authentication"])

__all__ = ["api_router"]
