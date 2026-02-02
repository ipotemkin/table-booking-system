"""Booking management CLI commands."""

import asyncio
from datetime import datetime
from uuid import UUID

import click

from src.database import close_db, init_db
from src.schemas.booking import BookingCreate, BookingUpdate
from src.services.booking import booking_service


@click.group()
def booking_group() -> None:
    """Booking management commands."""
    pass


@booking_group.command()
@click.option("--user-id", required=True, help="User ID")
@click.option("--table-id", required=True, help="Table ID")
@click.option(
    "--booking-date", required=True, help="Booking date (YYYY-MM-DD HH:MM)"
)
@click.option(
    "--guests-count", required=True, type=int, help="Number of guests"
)
def create(
    user_id: str, table_id: str, booking_date: str, guests_count: int
) -> None:
    """Create a new booking."""
    asyncio.run(_create_booking(user_id, table_id, booking_date, guests_count))


async def _create_booking(
    user_id: str, table_id: str, booking_date: str, guests_count: int
) -> None:
    """Create booking."""
    try:
        await init_db()
        booking_dt = datetime.strptime(booking_date, "%Y-%m-%d %H:%M")
        booking_data = BookingCreate(
            table_id=UUID(table_id),
            booking_date=booking_dt,
            guests_count=guests_count,
        )
        booking = await booking_service.create_booking(
            UUID(user_id), booking_data
        )
        click.echo(f"Booking {booking.id} created successfully!")
        click.echo(f"Table: {booking.table_id}, Date: {booking.booking_date}")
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
                f"Date: {booking.booking_date}, Guests: {booking.guests_count}"
            )
    except Exception as e:
        click.echo(f"Error listing bookings: {e}", err=True)
    finally:
        await close_db()


@booking_group.command()
@click.option("--id", required=True, help="Booking ID")
@click.option("--table-id", help="New table ID")
@click.option("--booking-date", help="New booking date (YYYY-MM-DD HH:MM)")
@click.option("--guests-count", type=int, help="New number of guests")
def update(
    id: str,
    table_id: str | None,
    booking_date: str | None,
    guests_count: int | None,
) -> None:
    """Update a booking."""
    asyncio.run(_update_booking(id, table_id, booking_date, guests_count))


async def _update_booking(
    booking_id: str,
    table_id: str | None,
    booking_date: str | None,
    guests_count: int | None,
) -> None:
    """Update booking."""
    try:
        await init_db()
        update_data: dict[str, UUID | datetime | int] = {}
        if table_id:
            update_data["table_id"] = UUID(table_id)
        if booking_date:
            update_data["booking_date"] = datetime.strptime(
                booking_date, "%Y-%m-%d %H:%M"
            )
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
