"""Booking service."""

from datetime import timedelta
from uuid import UUID

from src.crud.booking import booking_crud
from src.crud.table import table_crud
from src.schemas.booking import BookingCreate, BookingResponse, BookingUpdate


class BookingService:
    """Service for booking operations."""

    async def create_booking(
        self, user_id: UUID, booking_data: BookingCreate
    ) -> BookingResponse:
        """Create a new booking."""
        table = await table_crud.get(booking_data.table_id)
        if not table:
            raise ValueError(f"Table {booking_data.table_id} not found")

        if booking_data.guests_count > table.capacity:
            raise ValueError(
                f"Guests count ({booking_data.guests_count}) "
                f"exceeds table capacity ({table.capacity})"
            )

        # Check for conflicting bookings
        # booking_end_date is guaranteed to be set by model validator
        assert booking_data.booking_end_date is not None
        conflicting = await booking_crud.get_conflicting_bookings(
            booking_data.table_id,
            booking_data.booking_date,
            booking_data.booking_end_date,
        )
        if conflicting:
            conflict_info = ", ".join(
                f"{b.booking_date.strftime('%Y-%m-%d %H:%M')}-"
                f"{b.booking_end_date.strftime('%H:%M')}"
                for b in conflicting
            )
            raise ValueError(
                f"Table {table.number} is already booked during this time. "
                f"Conflicting bookings: {conflict_info}"
            )

        booking_dict = booking_data.model_dump(exclude={"duration_hours"})
        # Tortoise ORM uses field_name_id for foreign keys
        booking_dict["user_id"] = user_id
        booking = await booking_crud.create(obj_in=booking_dict)
        # Refresh to get foreign key IDs
        await booking.refresh_from_db()
        # Tortoise ORM creates user_id and table_id attributes automatically
        response_dict = {
            "id": booking.id,
            "user_id": booking.user_id,  # type: ignore[attr-defined]
            "table_id": booking.table_id,  # type: ignore[attr-defined]
            "booking_date": booking.booking_date,
            "booking_end_date": booking.booking_end_date,
            "guests_count": booking.guests_count,
            "created_at": booking.created_at,
            "updated_at": booking.updated_at,
        }
        return BookingResponse.model_validate(response_dict)

    async def get_booking(self, booking_id: UUID) -> BookingResponse | None:
        """Get booking by ID."""
        booking = await booking_crud.get(booking_id)
        if not booking:
            return None
        # Tortoise ORM creates user_id and table_id attributes automatically
        response_dict = {
            "id": booking.id,
            "user_id": booking.user_id,  # type: ignore[attr-defined]
            "table_id": booking.table_id,  # type: ignore[attr-defined]
            "booking_date": booking.booking_date,
            "booking_end_date": booking.booking_end_date,
            "guests_count": booking.guests_count,
            "created_at": booking.created_at,
            "updated_at": booking.updated_at,
        }
        return BookingResponse.model_validate(response_dict)

    async def list_user_bookings(self, user_id: UUID) -> list[BookingResponse]:
        """List all bookings for a user."""
        bookings = await booking_crud.get_by_user(user_id)
        result = []
        for booking in bookings:
            # Tortoise ORM creates user_id and table_id attributes automatically
            response_dict = {
                "id": booking.id,
                "user_id": booking.user_id,  # type: ignore[attr-defined]
                "table_id": booking.table_id,  # type: ignore[attr-defined]
                "booking_date": booking.booking_date,
                "booking_end_date": booking.booking_end_date,
                "guests_count": booking.guests_count,
                "created_at": booking.created_at,
                "updated_at": booking.updated_at,
            }
            result.append(BookingResponse.model_validate(response_dict))
        return result

    async def update_booking(
        self, booking_id: UUID, booking_data: BookingUpdate
    ) -> BookingResponse | None:
        """Update booking."""
        booking = await booking_crud.get(booking_id)
        if not booking:
            return None

        update_dict = booking_data.model_dump(
            exclude_unset=True, exclude={"duration_hours"}
        )

        # Handle duration_hours if provided
        if "duration_hours" in booking_data.model_dump(exclude_unset=True):
            duration = booking_data.duration_hours
            if duration is not None:
                booking_date = update_dict.get(
                    "booking_date", booking.booking_date
                )
                update_dict["booking_end_date"] = booking_date + timedelta(
                    hours=duration
                )

        # Check for conflicts if time is being changed
        if "booking_date" in update_dict or "booking_end_date" in update_dict:
            start_date = update_dict.get("booking_date", booking.booking_date)
            end_date = update_dict.get(
                "booking_end_date", booking.booking_end_date
            )

            table_id_value = update_dict.get("table_id")
            if table_id_value is None:
                # Get table_id from existing booking
                table_id_value = booking.table_id  # type: ignore[attr-defined]
            if not isinstance(table_id_value, UUID):
                raise ValueError("Invalid table_id type")
            conflicting = await booking_crud.get_conflicting_bookings(
                table_id_value,
                start_date,
                end_date,
                exclude_booking_id=booking_id,
            )
            if conflicting:
                conflict_info = ", ".join(
                    f"{b.booking_date.strftime('%Y-%m-%d %H:%M')}-"
                    f"{b.booking_end_date.strftime('%H:%M')}"
                    for b in conflicting
                )
                raise ValueError(
                    f"Table is already booked during this time. "
                    f"Conflicting bookings: {conflict_info}"
                )

        if "table_id" in update_dict:
            table = await table_crud.get(update_dict["table_id"])
            if not table:
                raise ValueError(f"Table {update_dict['table_id']} not found")

        if "guests_count" in update_dict:
            table_id = update_dict.get("table_id")
            if table_id is None:
                # Get table_id from existing booking
                # Tortoise ORM creates table_id attribute automatically
                table_id = booking.table_id  # type: ignore[attr-defined]
            table = await table_crud.get(table_id)
            if table is None:
                raise ValueError(f"Table {table_id} not found")
            if update_dict["guests_count"] > table.capacity:
                raise ValueError(
                    f"Guests count ({update_dict['guests_count']}) "
                    f"exceeds table capacity ({table.capacity})"
                )

        updated_booking = await booking_crud.update(
            db_obj=booking, obj_in=update_dict
        )
        # Tortoise ORM creates user_id and table_id attributes automatically
        response_dict = {
            "id": updated_booking.id,
            "user_id": updated_booking.user_id,  # type: ignore[attr-defined]
            "table_id": updated_booking.table_id,  # type: ignore[attr-defined]
            "booking_date": updated_booking.booking_date,
            "booking_end_date": updated_booking.booking_end_date,
            "guests_count": updated_booking.guests_count,
            "created_at": updated_booking.created_at,
            "updated_at": updated_booking.updated_at,
        }
        return BookingResponse.model_validate(response_dict)

    async def delete_booking(self, booking_id: UUID) -> bool:
        """Delete booking."""
        return await booking_crud.remove(id=booking_id)


booking_service = BookingService()
