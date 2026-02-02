"""User model."""

from tortoise import fields

from src.models.base import BaseModel


class User(BaseModel):
    """User model for authentication."""

    username = fields.CharField(max_length=100, unique=True)
    email = fields.CharField(max_length=255, unique=True)
    hashed_password = fields.CharField(max_length=255)

    class Meta:
        table = "users"

    def __str__(self) -> str:
        return self.username
