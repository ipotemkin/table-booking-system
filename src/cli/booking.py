"""Booking management CLI commands."""

import asyncio
from uuid import UUID

import click

from src.database import close_db, init_db
from src.schemas.booking import BookingCreate, BookingUpdate
from src.services.booking import booking_service
from src.utils.datetime import parse_datetime


@click.group()
def booking_group() -> None:
    """Booking management commands."""
    pass


@booking_group.command()
@click.option("--user-id", required=True, help="User ID")
@click.option("--table-id", required=True, help="Table ID")
@click.option(
    "--booking-date",
    required=True,
    help="Booking start date (YYYY-MM-DD HH:MM)",
)
@click.option(
    "--duration-hours",
    type=float,
    help="Booking duration in hours (default: 2)",
)
@click.option("--booking-end-date", help="Booking end date (YYYY-MM-DD HH:MM)")
@click.option(
    "--guests-count", required=True, type=int, help="Number of guests"
)
def create(
    user_id: str,
    table_id: str,
    booking_date: str,
    duration_hours: float | None,
    booking_end_date: str | None,
    guests_count: int,
) -> None:
    """Create a new booking."""
    asyncio.run(
        _create_booking(
            user_id,
            table_id,
            booking_date,
            duration_hours,
            booking_end_date,
            guests_count,
        )
    )


async def _create_booking(
    user_id: str,
    table_id: str,
    booking_date: str,
    duration_hours: float | None,
    booking_end_date: str | None,
    guests_count: int,
) -> None:
    """Create booking."""
    try:
        await init_db()
        booking_dt = parse_datetime(booking_date)
        end_dt = None
        if booking_end_date:
            end_dt = parse_datetime(booking_end_date)

        booking_data = BookingCreate(
            table_id=UUID(table_id),
            booking_date=booking_dt,
            duration_hours=duration_hours,
            booking_end_date=end_dt,
            guests_count=guests_count,
        )
        booking = await booking_service.create_booking(
            UUID(user_id), booking_data
        )
        click.echo(f"Booking {booking.id} created successfully!")
        click.echo(
            f"Table: {booking.table_id}, "
            f"From: {booking.booking_date}, "
            f"To: {booking.booking_end_date}"
        )
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
    except Exception as e:
        click.echo(f"Error creating booking: {e}", err=True)
    finally:
        await close_db()


@booking_group.command()
@click.option("--user-id", required=True, help="User ID")
def list(user_id: str) -> None:
    """List all bookings for a user."""
    asyncio.run(_list_bookings(user_id))


async def _list_bookings(user_id: str) -> None:
    """List bookings."""
    try:
        await init_db()
        bookings = await booking_service.list_user_bookings(UUID(user_id))
        if not bookings:
            click.echo("No bookings found.")
            return

        click.echo("Bookings:")
        for booking in bookings:
            click.echo(
                f"  ID: {booking.id}, Table: {booking.table_id}, "
                f"From: {booking.booking_date}, "
                f"To: {booking.booking_end_date}, "
                f"Guests: {booking.guests_count}"
            )
    except Exception as e:
        click.echo(f"Error listing bookings: {e}", err=True)
    finally:
        await close_db()


@booking_group.command()
@click.option("--id", required=True, help="Booking ID")
@click.option("--table-id", help="New table ID")
@click.option(
    "--booking-date", help="New booking start date (YYYY-MM-DD HH:MM)"
)
@click.option(
    "--duration-hours", type=float, help="New booking duration in hours"
)
@click.option(
    "--booking-end-date", help="New booking end date (YYYY-MM-DD HH:MM)"
)
@click.option("--guests-count", type=int, help="New number of guests")
def update(
    id: str,
    table_id: str | None,
    booking_date: str | None,
    duration_hours: float | None,
    booking_end_date: str | None,
    guests_count: int | None,
) -> None:
    """Update a booking."""
    asyncio.run(
        _update_booking(
            id,
            table_id,
            booking_date,
            duration_hours,
            booking_end_date,
            guests_count,
        )
    )


async def _update_booking(
    booking_id: str,
    table_id: str | None,
    booking_date: str | None,
    duration_hours: float | None,
    booking_end_date: str | None,
    guests_count: int | None,
) -> None:
    """Update booking."""
    from datetime import datetime

    try:
        await init_db()
        update_data: dict[str, UUID | datetime | int | float] = {}
        if table_id:
            update_data["table_id"] = UUID(table_id)
        if booking_date:
            update_data["booking_date"] = parse_datetime(booking_date)
        if duration_hours is not None:
            update_data["duration_hours"] = duration_hours
        if booking_end_date:
            update_data["booking_end_date"] = parse_datetime(booking_end_date)
        if guests_count is not None:
            update_data["guests_count"] = guests_count

        booking_update = BookingUpdate.model_validate(update_data)
        booking = await booking_service.update_booking(
            UUID(booking_id), booking_update
        )
        if booking:
            click.echo(f"Booking {booking.id} updated successfully!")
        else:
            click.echo("Booking not found.", err=True)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
    except Exception as e:
        click.echo(f"Error updating booking: {e}", err=True)
    finally:
        await close_db()


@booking_group.command()
@click.option("--id", required=True, help="Booking ID")
def delete(id: str) -> None:
    """Delete a booking."""
    asyncio.run(_delete_booking(id))


async def _delete_booking(booking_id: str) -> None:
    """Delete booking."""
    try:
        await init_db()
        deleted = await booking_service.delete_booking(UUID(booking_id))
        if deleted:
            click.echo("Booking deleted successfully!")
        else:
            click.echo("Booking not found.", err=True)
    except Exception as e:
        click.echo(f"Error deleting booking: {e}", err=True)
    finally:
        await close_db()
