# Restaurant Table Booking CLI Application

CLI приложение для бронирования столиков в ресторане.

## Технологии

- Python 3.11+
- PostgreSQL
- Tortoise ORM
- Aerich (миграции)
- Pydantic (валидация данных)
- Click (CLI интерфейс)
- bcrypt (хэширование паролей)

## Архитектура

Приложение следует принципам MVC и SOLID:

- **Модели (Models)**: `src/models/` - модели базы данных (Tortoise ORM)
- **Представление (View)**: `src/cli/` - CLI интерфейс (Click)
- **Контроллер/Сервисы (Controller)**: `src/services/` - бизнес-логика
- **CRUD**: `src/crud/` - операции с базой данных
- **Схемы**: `src/schemas/` - Pydantic схемы для валидации

## Установка

1. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Настройте базу данных в `.env` файле:
```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=zerocoder-booking
TIMEZONE=Europe/Moscow

# pgAdmin настройки (опционально)
PGADMIN_EMAIL=admin@admin.com
PGADMIN_PASSWORD=admin
PGADMIN_PORT=5050
```

4. Запустите PostgreSQL и pgAdmin через Docker:
```bash
make up
```

5. Создайте базу данных (если еще не создана):
```bash
make create-db
```

6. **pgAdmin доступен по адресу**: http://localhost:5050
   - Email: `admin@admin.com` (или значение из `PGADMIN_EMAIL`)
   - Password: `admin` (или значение из `PGADMIN_PASSWORD`)
   
   База данных `zerocoder-booking` автоматически предустановлена в pgAdmin.
   После входа в веб-интерфейс сервер `zerocoder-booking` будет уже добавлен
   в список серверов в левой панели. При первом подключении к серверу pgAdmin
   может попросить ввести пароль (используйте значение из `POSTGRES_PASSWORD`).
   
   **Важно**: Если сервер не появился сразу после входа, обновите страницу (F5)
   или перезапустите контейнер pgAdmin:
   ```bash
   docker compose restart pgadmin
   ```
   
   Если подключение все еще не появилось, проверьте логи:
   ```bash
   docker compose logs pgadmin | grep -i "server configuration"
   ```
   
   Или добавьте подключение вручную:
   - Host: `postgres` (имя сервиса в docker-compose)
   - Port: `5432`
   - Database: `zerocoder-booking` (или значение из `POSTGRES_DB`)
   - Username: `postgres` (или значение из `POSTGRES_USER`)
   - Password: `postgres` (или значение из `POSTGRES_PASSWORD`)

7. Инициализируйте миграции Aerich (если еще не сделано):
```bash
aerich init -t src.database.TORTOISE_ORM
aerich init-db
```

8. Примените миграции:
```bash
aerich upgrade
```

## Использование

### Регистрация пользователя
```bash
python -m src.main auth register --username john --email john@example.com --password secret123
```

### Вход пользователя
```bash
python -m src.main auth login --username john --password secret123
```

### Управление столиками

Создать столик:
```bash
python -m src.main table create --number 1 --capacity 4
```

Список столиков:
```bash
python -m src.main table list
```

Проверить доступные столики:
```bash
python -m src.main table available --start-date "2026-02-06 19:00" --duration-hours 2
```

Обновить столик:
```bash
python -m src.main table update --id <table-id> --capacity 6
```

Удалить столик:
```bash
python -m src.main table delete --id <table-id>
```

### Управление бронированиями

Создать бронирование (по умолчанию на 2 часа):
```bash
python -m src.main booking create --user-id <user-id> --table-id <table-id> --booking-date "2024-12-25 19:00" --guests-count 2
```

Создать бронирование с указанием длительности:
```bash
python -m src.main booking create --user-id <user-id> --table-id <table-id> --booking-date "2024-12-25 19:00" --duration-hours 3 --guests-count 2
```

Создать бронирование с указанием времени окончания:
```bash
python -m src.main booking create --user-id <user-id> --table-id <table-id> --booking-date "2024-12-25 19:00" --booking-end-date "2024-12-25 22:00" --guests-count 2
```

Список бронирований пользователя:
```bash
python -m src.main booking list --user-id <user-id>
```

Обновить бронирование:
```bash
python -m src.main booking update --id <booking-id> --guests-count 3
```

Удалить бронирование:
```bash
python -m src.main booking delete --id <booking-id>
```

### Интерактивный режим (Chat)

Запустить интерактивный режим с меню:
```bash
python -m src.main chat
```

В интерактивном режиме доступны все операции через удобное меню. Выход: `Ctrl-C` или команда `exit`.

## Структура базы данных

### Таблица `users`
- `id` (UUID)
- `username` (string, unique)
- `email` (string, unique)
- `hashed_password` (string)
- `created_at` (datetime)
- `updated_at` (datetime)

### Таблица `tables`
- `id` (UUID)
- `number` (integer, unique)
- `capacity` (integer)
- `created_at` (datetime)
- `updated_at` (datetime)

### Таблица `bookings`
- `id` (UUID)
- `user_id` (UUID, FK -> users)
- `table_id` (UUID, FK -> tables)
- `booking_date` (datetime) - время начала бронирования
- `booking_end_date` (datetime) - время окончания бронирования
- `guests_count` (integer)
- `created_at` (datetime)
- `updated_at` (datetime)

## Особенности

- Все пароли хранятся в виде bcrypt хэшей
- Валидация данных через Pydantic
- Асинхронные операции с базой данных
- Цикломатическая сложность функций не превышает 5
- Поддержка тайм-зоны Europe/Moscow
- Проверка конфликтов бронирований (пересечение временных интервалов)
- Поддержка длительности бронирования (по умолчанию 2 часа)
- Интерактивный режим с меню (chat)
- Проверка доступности столиков по времени
- pgAdmin для управления базой данных через веб-интерфейс

## Управление Docker контейнерами

```bash
# Запустить контейнеры
make up

# Остановить контейнеры
make down

# Перезапустить контейнеры
make restart

# Просмотр логов
make logs

# Подключение к PostgreSQL через psql
make psql

# Создать базу данных
make create-db

# Статус контейнеров
make status
```
