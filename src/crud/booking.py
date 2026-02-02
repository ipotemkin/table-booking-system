"""Booking CRUD operations."""

from datetime import datetime
from uuid import UUID

from src.crud.base import CRUDBase
from src.models.booking import Booking
from src.schemas.booking import BookingCreate, BookingUpdate
from src.utils.datetime import make_aware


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

    async def get_conflicting_bookings(
        self,
        table_id: UUID,
        start_date: datetime,
        end_date: datetime,
        exclude_booking_id: UUID | None = None,
    ) -> list[Booking]:
        """Get bookings that conflict with the given time range.

        A booking conflicts if:
        - It starts before the new booking ends AND
        - It ends after the new booking starts
        """
        # Ensure all datetimes are timezone-aware
        start_date = make_aware(start_date)
        end_date = make_aware(end_date)

        # Get all bookings for this table
        all_bookings = await self.list(filters={"table_id": table_id})

        conflicting = []
        for booking in all_bookings:
            # Skip the booking being updated
            if exclude_booking_id and booking.id == exclude_booking_id:
                continue

            # Ensure booking datetimes are aware for comparison
            booking_start = make_aware(booking.booking_date)
            booking_end = make_aware(booking.booking_end_date)

            # Check for time overlap
            # Booking conflicts if:
            # booking.start < new.end AND booking.end > new.start
            if booking_start < end_date and booking_end > start_date:
                conflicting.append(booking)

        return conflicting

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
