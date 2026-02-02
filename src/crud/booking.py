"""Booking CRUD operations."""

from datetime import datetime
from uuid import UUID

from src.crud.base import CRUDBase
from src.models.booking import Booking
from src.schemas.booking import BookingCreate, BookingUpdate


class CRUDBooking(CRUDBase[Booking, BookingCreate, BookingUpdate]):
    """CRUD operations for Booking model."""

    async def get_by_user(self, user_id: UUID) -> list[Booking]:
        """Get all bookings for a user."""
        return await self.list(filters={"user_id": user_id})

    async def get_by_table_and_date(
        self, table_id: UUID, booking_date: datetime
    ) -> list[Booking]:
        """Get bookings for a table on a specific date."""
        return await self.list(
            filters={"table_id": table_id, "booking_date": booking_date}
        )

    async def get_by_date_range(
        self, start_date: datetime, end_date: datetime
    ) -> list[Booking]:
        """Get bookings within a date range."""
        return await self.list(
            filters={
                "booking_date__gte": start_date,
                "booking_date__lte": end_date,
            }
        )


booking_crud = CRUDBooking(Booking)
