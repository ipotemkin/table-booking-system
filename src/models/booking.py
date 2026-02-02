"""Booking model."""

from typing import TYPE_CHECKING, Any

from tortoise import fields

from src.models.base import BaseModel

if TYPE_CHECKING:
    pass


class Booking(BaseModel):
    """Booking model for table reservations."""

    user: Any = fields.ForeignKeyField("models.User", related_name="bookings")
    table: Any = fields.ForeignKeyField("models.Table", related_name="bookings")
    booking_date = fields.DatetimeField()
    booking_end_date = fields.DatetimeField()
    guests_count = fields.IntField()

    class Meta:
        table = "bookings"

    def __str__(self) -> str:
        return f"Booking {self.id} for table {self.table.number}"
