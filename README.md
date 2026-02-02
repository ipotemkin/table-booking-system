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

3. Настройте базу данных в `.env` файле (см. `.env.example`):
```
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=zerocoder-booking
TIMEZONE=Europe/Moscow
```

4. Запустите PostgreSQL через Docker:
```bash
make up
```

5. Инициализируйте миграции Aerich:
```bash
aerich init -t src.database.TORTOISE_ORM
aerich init-db
```

6. Примените миграции:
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

Обновить столик:
```bash
python -m src.main table update --id <table-id> --capacity 6
```

Удалить столик:
```bash
python -m src.main table delete --id <table-id>
```

### Управление бронированиями

Создать бронирование:
```bash
python -m src.main booking create --user-id <user-id> --table-id <table-id> --booking-date "2024-12-25 19:00" --guests-count 2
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
- `booking_date` (datetime)
- `guests_count` (integer)
- `created_at` (datetime)
- `updated_at` (datetime)

## Особенности

- Все пароли хранятся в виде bcrypt хэшей
- Валидация данных через Pydantic
- Асинхронные операции с базой данных
- Цикломатическая сложность функций не превышает 5
- Поддержка тайм-зоны Europe/Moscow
- Проверка конфликтов бронирований
