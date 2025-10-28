from fastapi import FastAPI
from app.config import settings
from app.api import api_router

# Создаем приложение FastAPI
app = FastAPI(
    title=settings.app_title,
    debug=settings.app_debug,
    description="JWT Authentication Service with Access and Refresh Tokens",
    version="1.0.0"
)

# Подключаем роутеры API
app.include_router(api_router)


@app.get("/", tags=["Root"])
async def root():
    """Корневой эндпоинт для проверки работы API"""
    return {
        "message": "JWT Auth Service is running",
        "docs": "/docs",
        "version": "1.0.0"
    }