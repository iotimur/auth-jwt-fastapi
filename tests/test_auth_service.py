"""
Тесты для сервиса аутентификации
"""
import pytest
from fastapi import HTTPException
from app.services.auth import AuthService
from app.models import User


@pytest.mark.unit
class TestAuthServicePasswordHandling:
    """Тесты работы с паролями"""
    
    def test_hash_password(self):
        """Тест хеширования пароля"""
        service = AuthService()
        password = "testpassword123"
        hashed = service.hash_password(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt prefix
    
    def test_verify_password_correct(self):
        """Тест проверки правильного пароля"""
        service = AuthService()
        password = "testpassword123"
        hashed = service.hash_password(password)
        
        assert service.verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Тест проверки неправильного пароля"""
        service = AuthService()
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = service.hash_password(password)
        
        assert service.verify_password(wrong_password, hashed) is False
    
    def test_different_passwords_produce_different_hashes(self):
        """Тест что разные пароли дают разные хеши"""
        service = AuthService()
        password1 = "password1"
        password2 = "password2"
        
        hash1 = service.hash_password(password1)
        hash2 = service.hash_password(password2)
        
        assert hash1 != hash2
    
    def test_same_password_produces_different_hashes(self):
        """Тест что один пароль дает разные хеши (соль)"""
        service = AuthService()
        password = "testpassword123"
        
        hash1 = service.hash_password(password)
        hash2 = service.hash_password(password)
        
        # Хеши разные из-за соли
        assert hash1 != hash2
        # Но оба валидны для проверки
        assert service.verify_password(password, hash1) is True
        assert service.verify_password(password, hash2) is True


@pytest.mark.asyncio
class TestAuthServiceUserRegistration:
    """Тесты регистрации пользователей"""
    
    async def test_register_new_user(self, test_db_session):
        """Тест регистрации нового пользователя"""
        service = AuthService()
        username = "newuser"
        password = "newpassword123"
        
        user = await service.register_user(username, password, test_db_session)
        
        assert user is not None
        assert user.username == username
        assert user.hashed_password != password
        assert user.id is not None
    
    async def test_register_duplicate_user(self, test_db_session):
        """Тест регистрации пользователя с существующим username"""
        service = AuthService()
        username = "duplicateuser"
        password = "password123"
        
        # Первая регистрация
        await service.register_user(username, password, test_db_session)
        
        # Попытка зарегистрировать того же пользователя
        with pytest.raises(HTTPException) as exc_info:
            await service.register_user(username, password, test_db_session)
        
        assert exc_info.value.status_code == 400
        assert "already registered" in exc_info.value.detail.lower()
    
    async def test_register_user_password_is_hashed(self, test_db_session):
        """Тест что пароль хешируется при регистрации"""
        service = AuthService()
        username = "testuser"
        password = "plainpassword"
        
        user = await service.register_user(username, password, test_db_session)
        
        # Пароль не должен храниться в открытом виде
        assert user.hashed_password != password
        # Но должен проходить проверку
        assert service.verify_password(password, user.hashed_password) is True


@pytest.mark.asyncio
class TestAuthServiceAuthentication:
    """Тесты аутентификации"""
    
    async def test_authenticate_valid_user(self, test_db_session):
        """Тест аутентификации с правильными данными"""
        service = AuthService()
        username = "authuser"
        password = "authpassword123"
        
        # Регистрируем пользователя
        await service.register_user(username, password, test_db_session)
        
        # Аутентифицируем
        user = await service.authenticate_user(username, password, test_db_session)
        
        assert user is not None
        assert user.username == username
    
    async def test_authenticate_wrong_password(self, test_db_session):
        """Тест аутентификации с неправильным паролем"""
        service = AuthService()
        username = "authuser"
        password = "correctpassword"
        wrong_password = "wrongpassword"
        
        # Регистрируем пользователя
        await service.register_user(username, password, test_db_session)
        
        # Пытаемся аутентифицироваться с неправильным паролем
        user = await service.authenticate_user(username, wrong_password, test_db_session)
        
        assert user is None
    
    async def test_authenticate_nonexistent_user(self, test_db_session):
        """Тест аутентификации несуществующего пользователя"""
        service = AuthService()
        user = await service.authenticate_user("nonexistent", "password", test_db_session)
        
        assert user is None


@pytest.mark.asyncio
class TestAuthServiceTokenRefresh:
    """Тесты обновления токенов"""
    
    async def test_refresh_tokens_with_valid_token(self, test_db_session):
        """Тест обновления токенов с валидным refresh токеном"""
        from app.security import create_refresh_token
        
        service = AuthService()
        username = "refreshuser"
        password = "password123"
        
        # Регистрируем пользователя
        await service.register_user(username, password, test_db_session)
        
        # Создаем refresh токен
        refresh_token = create_refresh_token({"sub": username})
        
        # Обновляем токены
        tokens = await service.refresh_tokens(refresh_token, test_db_session)
        
        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert "token_type" in tokens
    
    async def test_refresh_tokens_with_invalid_token(self, test_db_session):
        """Тест обновления токенов с невалидным токеном"""
        service = AuthService()
        
        with pytest.raises(HTTPException) as exc_info:
            await service.refresh_tokens("invalid.token.here", test_db_session)
        
        assert exc_info.value.status_code == 401
    
    async def test_refresh_tokens_with_access_token(self, test_db_session):
        """Тест обновления токенов с access токеном (должно провалиться)"""
        from app.security import create_access_token
        
        service = AuthService()
        username = "testuser"
        password = "password123"
        
        await service.register_user(username, password, test_db_session)
        
        # Создаем access токен вместо refresh
        access_token = create_access_token({"sub": username})
        
        # Попытка обновить токены с access токеном
        with pytest.raises(HTTPException) as exc_info:
            await service.refresh_tokens(access_token, test_db_session)
        
        assert exc_info.value.status_code == 401
    
    async def test_refresh_tokens_for_deleted_user(self, test_db_session):
        """Тест обновления токенов для несуществующего пользователя"""
        from app.security import create_refresh_token
        
        service = AuthService()
        
        # Создаем токен для несуществующего пользователя
        refresh_token = create_refresh_token({"sub": "nonexistent"})
        
        with pytest.raises(HTTPException) as exc_info:
            await service.refresh_tokens(refresh_token, test_db_session)
        
        assert exc_info.value.status_code == 401
        assert "not found" in exc_info.value.detail.lower()


@pytest.mark.unit
class TestAuthServiceTokenVerification:
    """Тесты проверки токенов"""
    
    def test_verify_valid_access_token(self):
        """Тест проверки валидного access токена"""
        from app.security import create_access_token
        
        service = AuthService()
        token = create_access_token({"sub": "testuser"})
        
        payload = service.verify_access_token(token)
        
        assert payload is not None
        assert payload["sub"] == "testuser"
    
    def test_verify_invalid_access_token(self):
        """Тест проверки невалидного access токена"""
        service = AuthService()
        
        with pytest.raises(HTTPException) as exc_info:
            service.verify_access_token("invalid.token")
        
        assert exc_info.value.status_code == 401
