from pydantic import BaseModel, Field


class Token(BaseModel):
    """Схема ответа с токенами"""
    access_token: str = Field(..., description="Access токен для доступа к API")
    refresh_token: str = Field(..., description="Refresh токен для обновления access токена")
    token_type: str = Field(default="bearer", description="Тип токена")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }


class RefreshTokenRequest(BaseModel):
    """Схема запроса для обновления токена"""
    refresh_token: str = Field(..., description="Refresh токен для получения новой пары токенов")
    
    class Config:
        json_schema_extra = {
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            }
        }
