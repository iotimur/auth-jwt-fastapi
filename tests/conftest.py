"""
Конфигурация pytest и общие фикстуры для тестов
"""
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.database import Base, get_db
from app.config import settings


# Тестовая база данных (используем shared cache для SQLite in-memory)
TEST_DATABASE_URL = "sqlite+aiosqlite:///file::memory:?cache=shared&uri=true"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Создает event loop для всей сессии тестов"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def test_db_engine():
    """Создает тестовый движок БД"""
    from sqlalchemy.pool import StaticPool
    
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=StaticPool,  # Используем StaticPool для shared cache
        connect_args={"check_same_thread": False}
    )
    
    # Создаем таблицы
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Удаляем таблицы после теста
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture(scope="function")
async def test_db_session(test_db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Создает тестовую сессию БД"""
    async_session = async_sessionmaker(
        test_db_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session


@pytest.fixture(scope="function")
async def client(test_db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Создает тестовый HTTP клиент с использованием ASGITransport"""
    from httpx import ASGITransport
    
    async def override_get_db():
        yield test_db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    # Используем ASGITransport для httpx >= 0.27.0
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    """Тестовые данные пользователя"""
    return {
        "username": "testuser",
        "password": "testpassword123"
    }


@pytest.fixture
def another_user_data():
    """Данные второго тестового пользователя"""
    return {
        "username": "anotheruser",
        "password": "anotherpassword456"
    }


@pytest.fixture
async def registered_user(client: AsyncClient, test_user_data):
    """Создает зарегистрированного пользователя"""
    response = await client.post("/register", json=test_user_data)
    assert response.status_code == 201
    return test_user_data


@pytest.fixture
async def auth_tokens(client: AsyncClient, registered_user):
    """Получает токены для зарегистрированного пользователя"""
    response = await client.post(
        "/token",
        data={
            "username": registered_user["username"],
            "password": registered_user["password"]
        }
    )
    assert response.status_code == 200
    return response.json()


@pytest.fixture
def auth_headers(auth_tokens):
    """Создает заголовки авторизации"""
    return {
        "Authorization": f"Bearer {auth_tokens['access_token']}"
    }
