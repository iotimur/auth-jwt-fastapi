"""
Модуль для работы с JWT токенами
Создание, проверка и управление access и refresh токенами
"""
from datetime import datetime, timedelta
from jose import JWTError, jwt
from app.config import settings


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Создает access токен с коротким сроком жизни
    
    Args:
        data: Данные для включения в payload токена (обычно {"sub": username})
        expires_delta: Пользовательское время жизни токена (опционально)
    
    Returns:
        str: Закодированный JWT токен
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    Создает refresh токен с длительным сроком жизни
    
    Args:
        data: Данные для включения в payload токена (обычно {"sub": username})
    
    Returns:
        str: Закодированный JWT токен
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def create_tokens(data: dict) -> dict:
    """
    Создает пару токенов: access и refresh
    
    Args:
        data: Данные для включения в payload токенов
    
    Returns:
        dict: Словарь с access_token, refresh_token и token_type
    """
    access_token = create_access_token(data)
    refresh_token = create_refresh_token(data)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


def verify_token(token: str, token_type: str = None) -> dict | None:
    """
    Проверяет токен и возвращает payload
    
    Args:
        token: JWT токен для проверки
        token_type: Ожидаемый тип токена ("access" или "refresh")
    
    Returns:
        dict | None: Payload токена или None, если токен невалиден
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        # Проверяем тип токена, если указан
        if token_type and payload.get("type") != token_type:
            return None
        return payload
    except JWTError:
        return None
