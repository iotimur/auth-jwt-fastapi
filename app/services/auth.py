from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException, status

from app.models import User
from app.security import create_tokens, verify_token


class AuthService:
    """Сервис для работы с аутентификацией и авторизацией"""
    
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Проверяет соответствие пароля хешу"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def hash_password(self, password: str) -> str:
        """Хеширует пароль"""
        return self.pwd_context.hash(password)
    
    async def authenticate_user(self, username: str, password: str, db: AsyncSession):
        """Аутентифицирует пользователя по username и password"""
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalars().first()
        
        if not user or not self.verify_password(password, user.hashed_password):
            return None
        return user
    
    async def register_user(self, username: str, password: str, db: AsyncSession) -> User:
        """Регистрирует нового пользователя"""
        # Проверяем, существует ли пользователь
        result = await db.execute(select(User).where(User.username == username))
        existing_user = result.scalars().first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        
        # Создаем нового пользователя
        hashed_password = self.hash_password(password)
        new_user = User(username=username, hashed_password=hashed_password)
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        return new_user
    
    async def refresh_tokens(self, refresh_token: str, db: AsyncSession) -> dict:
        """Обновляет пару токенов по refresh токену"""
        # Проверяем refresh токен
        payload = verify_token(refresh_token, token_type="refresh")
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )
        
        username = payload.get("sub")
        if not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        
        # Проверяем, что пользователь существует
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalars().first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        # Генерируем новую пару токенов
        tokens = create_tokens(data={"sub": user.username})
        return tokens
    
    def verify_access_token(self, token: str) -> dict:
        """Проверяет access токен"""
        payload = verify_token(token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        return payload


# Создаем единственный экземпляр сервиса
auth_service = AuthService()
