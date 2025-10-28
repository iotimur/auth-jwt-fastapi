"""
Модуль для работы с базой данных
Настройка подключения к PostgreSQL через SQLAlchemy
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from app.config import settings

# Создаем асинхронный движок для работы с БД
engine = create_async_engine(
    settings.database_url,
    echo=settings.db_echo,
    future=True
)

# Создаем фабрику асинхронных сессий
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Базовый класс для всех моделей SQLAlchemy
Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Зависимость FastAPI для получения сессии БД
    
    Yields:
        AsyncSession: Асинхронная сессия для работы с БД
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
