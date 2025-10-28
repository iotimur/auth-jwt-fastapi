# app/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from app.config import settings

# создаём движок
engine = create_async_engine(settings.database_url, echo=settings.db_echo)

# создаём фабрику сессий
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

# базовый класс моделей
Base = declarative_base()

# зависимость для FastAPI
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
