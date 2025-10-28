from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    """Схема для создания нового пользователя"""
    username: str = Field(..., min_length=3, max_length=50, description="Имя пользователя")
    password: str = Field(..., min_length=6, description="Пароль пользователя")
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "testuser",
                "password": "securepassword123"
            }
        }
