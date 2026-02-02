"""Table model."""

from tortoise import fields

from src.models.base import BaseModel


class Table(BaseModel):
    """Restaurant table model."""

    number = fields.IntField(unique=True)
    capacity = fields.IntField()

    class Meta:
        table = "tables"

    def __str__(self) -> str:
        return f"Table {self.number} (capacity: {self.capacity})"
