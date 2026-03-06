# Flask Ads API

REST API для сайта объявлений, реализованное на Flask + SQLAlchemy + PostgreSQL.

## Функциональность

- Регистрация пользователей
- Создание объявлений (только авторизованные пользователи)
- Просмотр объявления
- Редактирование и удаление объявления (только владелец)

## Поля объявления

| Поле | Тип | Описание |
|------|-----|---------|
| id | integer | Идентификатор |
| title | string | Заголовок |
| description | text | Описание |
| created_at | datetime | Дата создания |
| owner_id | integer | ID владельца |

## Запуск

1. Установить зависимости:
   ```bash
   pip install -r requirements.txt
   ```

2. Создать базу данных PostgreSQL `flask_ads` и при необходимости задать переменные окружения:
   ```bash
   export DB_USER=postgres
   export DB_PASSWORD=postgres
   export DB_HOST=127.0.0.1
   export DB_PORT=5432
   export DB_NAME=flask_ads
   ```

3. Запустить приложение (таблицы создадутся автоматически):
   ```bash
   python app.py
   ```

## API

### Пользователи

| Метод | URL | Описание |
|-------|-----|---------|
| POST | `/users` | Регистрация пользователя |

### Объявления

| Метод | URL | Описание | Авторизация |
|-------|-----|---------|-------------|
| POST | `/advertisements` | Создать объявление | Требуется |
| GET | `/advertisements/<id>` | Получить объявление | Нет |
| PATCH | `/advertisements/<id>` | Редактировать объявление | Только владелец |
| DELETE | `/advertisements/<id>` | Удалить объявление | Только владелец |

Авторизация — HTTP Basic Auth (email + пароль).

### Примеры запросов

```bash
# Регистрация
curl -X POST http://127.0.0.1:5000/users \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret"}'

# Создание объявления
curl -X POST http://127.0.0.1:5000/advertisements \
  -u user@example.com:secret \
  -H "Content-Type: application/json" \
  -d '{"title": "Продам велосипед", "description": "Почти новый"}'

# Получение объявления
curl http://127.0.0.1:5000/advertisements/1

# Редактирование
curl -X PATCH http://127.0.0.1:5000/advertisements/1 \
  -u user@example.com:secret \
  -H "Content-Type: application/json" \
  -d '{"title": "Продам велосипед срочно"}'

# Удаление
curl -X DELETE http://127.0.0.1:5000/advertisements/1 \
  -u user@example.com:secret
```
