# JWT Authentication Service

FastAPI приложение для аутентификации пользователей с использованием JWT токенов (Access + Refresh).

## Основные возможности

- ✅ Регистрация пользователей
- ✅ Аутентификация с JWT токенами
- ✅ Access токены (короткоживущие, 30 минут)
- ✅ Refresh токены (длительные, 30 дней)
- ✅ Проверка валидности токенов
- ✅ Асинхронная работа с PostgreSQL
- ✅ Хеширование паролей (bcrypt)

## API Эндпоинты

### POST `/register`
Регистрация нового пользователя

**Тело запроса:**
```json
{
  "username": "testuser",
  "password": "securepassword123"
}
```

**Ответ:**
```json
{
  "message": "User created successfully",
  "username": "testuser"
}
```

### POST `/token`
Получение пары токенов (access + refresh)

**Тело запроса (form-data):**
```
username: testuser
password: securepassword123
```

**Ответ:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### POST `/refresh`
Обновление токенов с помощью refresh токена

**Тело запроса:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Ответ:**
```json
{
  "access_token": "новый_access_токен",
  "refresh_token": "новый_refresh_токен",
  "token_type": "bearer"
}
```

### GET `/verify`
Проверка валидности access токена

**Заголовок:**
```
Authorization: Bearer <access_token>
```

**Ответ:**
```json
{
  "user": "testuser",
  "status": "valid"
}
```

## Установка и запуск

### 2. Настройка окружения
Создайте файл `.env` (или используйте существующий):

### 3. Запуск базы данных
```bash
docker compose up db -d
```

### 4. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 5. Запуск приложения
```bash
uvicorn app.main:app --reload --port 8000
```

### 6. Доступ к документации
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Технологии

- **FastAPI**
- **SQLAlchemy**
- **PostgreSQL**
- **Pydantic**
- **python-jose** - работа с JWT
- **passlib** - хеширование паролей

### Тестирование
```bash
pytest tests/
```