# Тесты для JWT Auth Service

Комплексный набор unit и интеграционных тестов для приложения.

## Установка зависимостей

```bash
pip install -r requirements-test.txt
```

## Запуск тестов

### Запуск всех тестов
```bash
pytest
```

### Запуск с покрытием кода
```bash
pytest --cov=app --cov-report=html
```

### Запуск только unit-тестов
```bash
pytest -m unit
```

### Запуск только интеграционных тестов
```bash
pytest -m integration
```

### Запуск конкретного файла
```bash
pytest tests/test_security.py
```

### Запуск конкретного теста
```bash
pytest tests/test_security.py::TestTokenCreation::test_create_access_token
```

### Запуск с подробным выводом
```bash
pytest -v
```

### Запуск с выводом print-ов
```bash
pytest -s
```

## Структура тестов

```
tests/
├── __init__.py
├── conftest.py              # Фикстуры и конфигурация
├── test_security.py         # Тесты для security.py (JWT)
├── test_auth_service.py     # Тесты для AuthService
├── test_api_endpoints.py    # Интеграционные тесты API
└── README.md                # Эта документация
```

## Покрытие тестами

### test_security.py
- ✅ Создание access токенов
- ✅ Создание refresh токенов
- ✅ Создание пары токенов
- ✅ Проверка валидных токенов
- ✅ Проверка невалидных токенов
- ✅ Проверка типов токенов
- ✅ Проверка payload токенов

### test_auth_service.py
- ✅ Хеширование паролей
- ✅ Проверка паролей
- ✅ Регистрация пользователей
- ✅ Регистрация дубликатов
- ✅ Аутентификация пользователей
- ✅ Аутентификация с неправильными данными
- ✅ Обновление токенов
- ✅ Проверка токенов

### test_api_endpoints.py
- ✅ Корневой эндпоинт
- ✅ Регистрация пользователей
- ✅ Логин пользователей
- ✅ Проверка токенов
- ✅ Обновление токенов
- ✅ Полный цикл аутентификации
- ✅ Изоляция между пользователями
- ✅ Обработка ошибок

## Фикстуры

### Базовые фикстуры
- `test_db_engine` - тестовый движок БД (SQLite in-memory)
- `test_db_session` - тестовая сессия БД
- `client` - HTTP клиент для тестирования API

### Фикстуры данных
- `test_user_data` - данные тестового пользователя
- `another_user_data` - данные второго пользователя
- `registered_user` - зарегистрированный пользователь
- `auth_tokens` - токены аутентификации
- `auth_headers` - заголовки авторизации

## Примеры использования

### Тестирование нового эндпоинта
```python
@pytest.mark.integration
async def test_my_endpoint(client: AsyncClient, auth_headers):
    response = await client.get("/my-endpoint", headers=auth_headers)
    assert response.status_code == 200
```

### Тестирование с новым пользователем
```python
async def test_with_custom_user(client: AsyncClient):
    user_data = {"username": "customuser", "password": "custompass123"}
    
    # Регистрация
    response = await client.post("/register", json=user_data)
    assert response.status_code == 201
    
    # Логин
    response = await client.post("/token", data=user_data)
    tokens = response.json()
    
    # Использование токена
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    response = await client.get("/verify", headers=headers)
    assert response.status_code == 200
```

## Отчеты о покрытии

После запуска тестов с флагом `--cov-report=html` откройте:
```
htmlcov/index.html
```

## Continuous Integration

Для CI/CD добавьте в pipeline:
```yaml
- name: Run tests
  run: |
    pip install -r requirements-test.txt
    pytest --cov=app --cov-report=xml
```

## Troubleshooting

### Ошибка "No module named 'app'"
Убедитесь, что запускаете pytest из корня проекта:
```bash
cd /path/to/FastAPI
pytest
```

### Ошибка с async
Убедитесь, что установлен `pytest-asyncio`:
```bash
pip install pytest-asyncio
```

### Медленные тесты
Используйте маркер для пропуска медленных тестов:
```bash
pytest -m "not slow"
```
