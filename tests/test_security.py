"""
Тесты для модуля security.py
"""
import pytest
from datetime import timedelta
from app.security import (
    create_access_token,
    create_refresh_token,
    create_tokens,
    verify_token
)


@pytest.mark.unit
class TestTokenCreation:
    """Тесты создания токенов"""
    
    def test_create_access_token(self):
        """Тест создания access токена"""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_access_token_with_custom_expiry(self):
        """Тест создания access токена с кастомным временем жизни"""
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=15)
        token = create_access_token(data, expires_delta)
        
        assert token is not None
        payload = verify_token(token)
        assert payload is not None
        assert payload["sub"] == "testuser"
        assert payload["type"] == "access"
    
    def test_create_refresh_token(self):
        """Тест создания refresh токена"""
        data = {"sub": "testuser"}
        token = create_refresh_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_tokens_pair(self):
        """Тест создания пары токенов"""
        data = {"sub": "testuser"}
        tokens = create_tokens(data)
        
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert "token_type" in tokens
        assert tokens["token_type"] == "bearer"
        assert tokens["access_token"] != tokens["refresh_token"]


@pytest.mark.unit
class TestTokenVerification:
    """Тесты проверки токенов"""
    
    def test_verify_valid_access_token(self):
        """Тест проверки валидного access токена"""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        payload = verify_token(token)
        
        assert payload is not None
        assert payload["sub"] == "testuser"
        assert payload["type"] == "access"
    
    def test_verify_valid_refresh_token(self):
        """Тест проверки валидного refresh токена"""
        data = {"sub": "testuser"}
        token = create_refresh_token(data)
        payload = verify_token(token)
        
        assert payload is not None
        assert payload["sub"] == "testuser"
        assert payload["type"] == "refresh"
    
    def test_verify_token_with_type_check(self):
        """Тест проверки токена с указанием типа"""
        data = {"sub": "testuser"}
        access_token = create_access_token(data)
        refresh_token = create_refresh_token(data)
        
        # Проверка access токена как access
        assert verify_token(access_token, token_type="access") is not None
        
        # Проверка refresh токена как refresh
        assert verify_token(refresh_token, token_type="refresh") is not None
        
        # Проверка access токена как refresh (должна провалиться)
        assert verify_token(access_token, token_type="refresh") is None
        
        # Проверка refresh токена как access (должна провалиться)
        assert verify_token(refresh_token, token_type="access") is None
    
    def test_verify_invalid_token(self):
        """Тест проверки невалидного токена"""
        invalid_token = "invalid.token.here"
        payload = verify_token(invalid_token)
        
        assert payload is None
    
    def test_verify_empty_token(self):
        """Тест проверки пустого токена"""
        payload = verify_token("")
        assert payload is None
    
    def test_verify_malformed_token(self):
        """Тест проверки некорректно сформированного токена"""
        malformed_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
        payload = verify_token(malformed_token)
        assert payload is None


@pytest.mark.unit
class TestTokenPayload:
    """Тесты содержимого токенов"""
    
    def test_access_token_contains_required_fields(self):
        """Тест наличия обязательных полей в access токене"""
        data = {"sub": "testuser", "role": "admin"}
        token = create_access_token(data)
        payload = verify_token(token)
        
        assert "sub" in payload
        assert "exp" in payload
        assert "type" in payload
        assert payload["sub"] == "testuser"
        assert payload["type"] == "access"
    
    def test_refresh_token_contains_required_fields(self):
        """Тест наличия обязательных полей в refresh токене"""
        data = {"sub": "testuser"}
        token = create_refresh_token(data)
        payload = verify_token(token)
        
        assert "sub" in payload
        assert "exp" in payload
        assert "type" in payload
        assert payload["sub"] == "testuser"
        assert payload["type"] == "refresh"
    
    def test_token_preserves_custom_data(self):
        """Тест сохранения кастомных данных в токене"""
        data = {"sub": "testuser", "custom_field": "custom_value"}
        token = create_access_token(data)
        payload = verify_token(token)
        
        assert payload["custom_field"] == "custom_value"
