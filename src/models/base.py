"""Base model with common fields."""

import uuid

from tortoise import fields
from tortoise.models import Model


class TimestampMixin:
    """Mixin for created_at and updated_at fields."""

    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)


class BaseModel(Model, TimestampMixin):
    """Base model with id, created_at, and updated_at fields."""

    id = fields.UUIDField(pk=True, default=uuid.uuid4)

    class Meta:
        abstract = True
