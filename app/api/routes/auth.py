from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import UserCreate, Token, RefreshTokenRequest
from app.services.auth import auth_service
from app.security import create_tokens

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Регистрация нового пользователя
    """
    user = await auth_service.register_user(
        username=user_data.username,
        password=user_data.password,
        db=db
    )
    return {
        "message": "User created successfully",
        "username": user.username
    }


@router.post("/token", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    Аутентификация пользователя и получение пары токенов
    Возвращает access и refresh токены
    """
    user = await auth_service.authenticate_user(
        username=form_data.username,
        password=form_data.password,
        db=db
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Создаем пару токенов
    tokens = create_tokens(data={"sub": user.username})
    return tokens


@router.post("/refresh", response_model=Token)
async def refresh(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Обновление access токена с помощью refresh токена
    Возвращает новую пару токенов (access + refresh)
    """
    tokens = await auth_service.refresh_tokens(
        refresh_token=request.refresh_token,
        db=db
    )
    return tokens


@router.get("/verify")
async def verify(token: str = Depends(oauth2_scheme)):
    """
    Проверка валидности access токена
    
    Автоматически извлекает токен из заголовка Authorization
    
    Возвращает информацию о пользователе, если токен валиден
    """
    payload = auth_service.verify_access_token(token)
    return {
        "user": payload["sub"],
        "status": "valid"
    }
