"""Database initialization and connection management."""

from tortoise import Tortoise

from src.config import settings

# Tortoise ORM configuration for Aerich
TORTOISE_ORM = {
    "connections": {
        "default": settings.database_url,
    },
    "apps": {
        "models": {
            "models": ["src.models", "aerich.models"],
            "default_connection": "default",
        },
    },
    "use_tz": True,
    "timezone": settings.timezone,
}


async def init_db() -> None:
    """Initialize database connection."""
    await Tortoise.init(
        db_url=settings.database_url,
        modules={"models": ["src.models"]},
        timezone=settings.timezone,
    )


async def close_db() -> None:
    """Close database connection."""
    await Tortoise.close_connections()
