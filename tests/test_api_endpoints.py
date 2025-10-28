"""
Интеграционные тесты для API эндпоинтов
"""
import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestRootEndpoint:
    """Тесты корневого эндпоинта"""
    
    async def test_root_endpoint(self, client: AsyncClient):
        """Тест корневого эндпоинта"""
        response = await client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data
        assert "version" in data


@pytest.mark.integration
class TestRegistrationEndpoint:
    """Тесты эндпоинта регистрации"""
    
    async def test_register_new_user(self, client: AsyncClient, test_user_data):
        """Тест успешной регистрации нового пользователя"""
        response = await client.post("/register", json=test_user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "User created successfully"
        assert data["username"] == test_user_data["username"]
    
    async def test_register_duplicate_user(self, client: AsyncClient, registered_user):
        """Тест регистрации пользователя с существующим username"""
        response = await client.post("/register", json=registered_user)
        
        assert response.status_code == 400
        data = response.json()
        assert "already registered" in data["detail"].lower()
    
    async def test_register_invalid_data(self, client: AsyncClient):
        """Тест регистрации с невалидными данными"""
        # Пустой username
        response = await client.post("/register", json={"username": "", "password": "password"})
        assert response.status_code == 422
        
        # Короткий username
        response = await client.post("/register", json={"username": "ab", "password": "password"})
        assert response.status_code == 422
        
        # Короткий пароль
        response = await client.post("/register", json={"username": "testuser", "password": "12345"})
        assert response.status_code == 422
    
    async def test_register_missing_fields(self, client: AsyncClient):
        """Тест регистрации без обязательных полей"""
        # Без username
        response = await client.post("/register", json={"password": "password123"})
        assert response.status_code == 422
        
        # Без password
        response = await client.post("/register", json={"username": "testuser"})
        assert response.status_code == 422
        
        # Пустой запрос
        response = await client.post("/register", json={})
        assert response.status_code == 422


@pytest.mark.integration
class TestLoginEndpoint:
    """Тесты эндпоинта логина"""
    
    async def test_login_success(self, client: AsyncClient, registered_user):
        """Тест успешного логина"""
        response = await client.post(
            "/token",
            data={
                "username": registered_user["username"],
                "password": registered_user["password"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0
        assert len(data["refresh_token"]) > 0
    
    async def test_login_wrong_password(self, client: AsyncClient, registered_user):
        """Тест логина с неправильным паролем"""
        response = await client.post(
            "/token",
            data={
                "username": registered_user["username"],
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Тест логина несуществующего пользователя"""
        response = await client.post(
            "/token",
            data={
                "username": "nonexistent",
                "password": "password123"
            }
        )
        
        assert response.status_code == 401
    
    async def test_login_missing_credentials(self, client: AsyncClient):
        """Тест логина без учетных данных"""
        # Без username
        response = await client.post("/token", data={"password": "password123"})
        assert response.status_code == 422
        
        # Без password
        response = await client.post("/token", data={"username": "testuser"})
        assert response.status_code == 422


@pytest.mark.integration
class TestVerifyEndpoint:
    """Тесты эндпоинта проверки токена"""
    
    async def test_verify_valid_token(self, client: AsyncClient, auth_headers):
        """Тест проверки валидного токена"""
        response = await client.get("/verify", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "user" in data
        assert "status" in data
        assert data["status"] == "valid"
    
    async def test_verify_without_token(self, client: AsyncClient):
        """Тест проверки без токена"""
        response = await client.get("/verify")
        
        assert response.status_code == 401
    
    async def test_verify_invalid_token(self, client: AsyncClient):
        """Тест проверки с невалидным токеном"""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = await client.get("/verify", headers=headers)
        
        assert response.status_code == 401
    
    async def test_verify_malformed_header(self, client: AsyncClient):
        """Тест проверки с некорректным заголовком"""
        # Без "Bearer"
        headers = {"Authorization": "invalid_token"}
        response = await client.get("/verify", headers=headers)
        assert response.status_code == 401
        
        # Пустой заголовок
        headers = {"Authorization": ""}
        response = await client.get("/verify", headers=headers)
        assert response.status_code == 401


@pytest.mark.integration
class TestRefreshEndpoint:
    """Тесты эндпоинта обновления токенов"""
    
    async def test_refresh_with_invalid_token(self, client: AsyncClient):
        """Тест обновления токенов с невалидным токеном"""
        response = await client.post(
            "/refresh",
            json={"refresh_token": "invalid.token.here"}
        )
        
        assert response.status_code == 401
    
    async def test_refresh_with_access_token(self, client: AsyncClient, auth_tokens):
        """Тест обновления токенов с access токеном (должно провалиться)"""
        response = await client.post(
            "/refresh",
            json={"refresh_token": auth_tokens["access_token"]}
        )
        
        assert response.status_code == 401
    
    async def test_refresh_without_token(self, client: AsyncClient):
        """Тест обновления токенов без токена"""
        response = await client.post("/refresh", json={})
        
        assert response.status_code == 422
    
    async def test_refresh_with_empty_token(self, client: AsyncClient):
        """Тест обновления токенов с пустым токеном"""
        response = await client.post(
            "/refresh",
            json={"refresh_token": ""}
        )
        
        assert response.status_code == 401


@pytest.mark.integration
class TestAuthenticationFlow:
    """Тесты полного потока аутентификации"""
    
    async def test_complete_auth_flow(self, client: AsyncClient, test_user_data):
        """Тест полного цикла: регистрация -> логин -> проверка -> обновление"""
        
        # 1. Регистрация
        response = await client.post("/register", json=test_user_data)
        assert response.status_code == 201
        
        # 2. Логин
        response = await client.post(
            "/token",
            data={
                "username": test_user_data["username"],
                "password": test_user_data["password"]
            }
        )
        assert response.status_code == 200
        tokens = response.json()
        
        # 3. Проверка access токена
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}
        response = await client.get("/verify", headers=headers)
        assert response.status_code == 200
        assert response.json()["user"] == test_user_data["username"]
        
        # 4. Обновление токенов
        response = await client.post(
            "/refresh",
            json={"refresh_token": tokens["refresh_token"]}
        )
        assert response.status_code == 200
        new_tokens = response.json()
        
        # 5. Проверка нового access токена
        headers = {"Authorization": f"Bearer {new_tokens['access_token']}"}
        response = await client.get("/verify", headers=headers)
        assert response.status_code == 200
    
    async def test_multiple_users_isolation(
        self,
        client: AsyncClient,
        test_user_data,
        another_user_data
    ):
        """Тест изоляции между пользователями"""
        
        # Регистрируем двух пользователей
        await client.post("/register", json=test_user_data)
        await client.post("/register", json=another_user_data)
        
        # Получаем токены для первого пользователя
        response = await client.post(
            "/token",
            data={
                "username": test_user_data["username"],
                "password": test_user_data["password"]
            }
        )
        user1_tokens = response.json()
        
        # Получаем токены для второго пользователя
        response = await client.post(
            "/token",
            data={
                "username": another_user_data["username"],
                "password": another_user_data["password"]
            }
        )
        user2_tokens = response.json()
        
        # Токены должны быть разными
        assert user1_tokens["access_token"] != user2_tokens["access_token"]
        assert user1_tokens["refresh_token"] != user2_tokens["refresh_token"]
        
        # Проверяем токен первого пользователя
        headers = {"Authorization": f"Bearer {user1_tokens['access_token']}"}
        response = await client.get("/verify", headers=headers)
        assert response.json()["user"] == test_user_data["username"]
        
        # Проверяем токен второго пользователя
        headers = {"Authorization": f"Bearer {user2_tokens['access_token']}"}
        response = await client.get("/verify", headers=headers)
        assert response.json()["user"] == another_user_data["username"]
