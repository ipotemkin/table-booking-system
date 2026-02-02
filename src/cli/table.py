"""Table management CLI commands."""

import asyncio
from uuid import UUID

import click

from src.database import close_db, init_db
from src.schemas.table import TableCreate, TableUpdate
from src.services.table import table_service
from src.utils.datetime import parse_datetime


@click.group()
def table_group() -> None:
    """Table management commands."""
    pass


@table_group.command()
@click.option("--number", required=True, type=int, help="Table number")
@click.option("--capacity", required=True, type=int, help="Table capacity")
def create(number: int, capacity: int) -> None:
    """Create a new table."""
    asyncio.run(_create_table(number, capacity))


async def _create_table(number: int, capacity: int) -> None:
    """Create table."""
    try:
        await init_db()
        table_data = TableCreate(number=number, capacity=capacity)
        table = await table_service.create_table(table_data)
        click.echo(f"Table {table.number} created successfully!")
        click.echo(f"Table ID: {table.id}")
    except Exception as e:
        click.echo(f"Error creating table: {e}", err=True)
    finally:
        await close_db()


@table_group.command()
def list() -> None:
    """List all tables."""
    asyncio.run(_list_tables())


async def _list_tables() -> None:
    """List tables."""
    try:
        await init_db()
        tables = await table_service.list_tables()
        if not tables:
            click.echo("No tables found.")
            return

        click.echo("Tables:")
        for table in tables:
            click.echo(
                f"  ID: {table.id}, Number: {table.number}, "
                f"Capacity: {table.capacity}"
            )
    except Exception as e:
        click.echo(f"Error listing tables: {e}", err=True)
    finally:
        await close_db()


@table_group.command()
@click.option("--id", required=True, help="Table ID")
@click.option("--number", type=int, help="New table number")
@click.option("--capacity", type=int, help="New table capacity")
def update(id: str, number: int | None, capacity: int | None) -> None:
    """Update a table."""
    asyncio.run(_update_table(id, number, capacity))


async def _update_table(
    table_id: str, number: int | None, capacity: int | None
) -> None:
    """Update table."""
    try:
        await init_db()
        table_data = TableUpdate(number=number, capacity=capacity)
        table = await table_service.update_table(UUID(table_id), table_data)
        if table:
            click.echo(f"Table {table.id} updated successfully!")
        else:
            click.echo("Table not found.", err=True)
    except Exception as e:
        click.echo(f"Error updating table: {e}", err=True)
    finally:
        await close_db()


@table_group.command()
@click.option("--id", required=True, help="Table ID")
def delete(id: str) -> None:
    """Delete a table."""
    asyncio.run(_delete_table(id))


@table_group.command()
@click.option(
    "--start-date",
    required=True,
    help="Start date (YYYY-MM-DD HH:MM)",
)
@click.option(
    "--end-date",
    help="End date (YYYY-MM-DD HH:MM). "
    "If not provided, defaults to start + 2 hours",
)
@click.option(
    "--duration-hours",
    type=float,
    help="Duration in hours (used if end-date not provided, default: 2)",
)
def available(
    start_date: str, end_date: str | None, duration_hours: float | None
) -> None:
    """Check available tables for a time period."""
    asyncio.run(_check_available_tables(start_date, end_date, duration_hours))


async def _delete_table(table_id: str) -> None:
    """Delete table."""
    try:
        await init_db()
        deleted = await table_service.delete_table(UUID(table_id))
        if deleted:
            click.echo("Table deleted successfully!")
        else:
            click.echo("Table not found.", err=True)
    except Exception as e:
        click.echo(f"Error deleting table: {e}", err=True)
    finally:
        await close_db()


async def _check_available_tables(
    start_date_str: str,
    end_date_str: str | None,
    duration_hours: float | None,
) -> None:
    """Check available tables."""
    from datetime import timedelta

    try:
        await init_db()
        start_date = parse_datetime(start_date_str)

        if end_date_str:
            end_date = parse_datetime(end_date_str)
        elif duration_hours:
            end_date = start_date + timedelta(hours=duration_hours)
        else:
            # Default to 2 hours
            end_date = start_date + timedelta(hours=2)

        available_tables = await table_service.get_available_tables(
            start_date, end_date
        )

        if not available_tables:
            start_str = start_date.strftime("%Y-%m-%d %H:%M")
            end_str = end_date.strftime("%Y-%m-%d %H:%M")
            click.echo(f"No available tables from {start_str} to {end_str}.")
            return

        click.echo(
            f"Available tables from {start_date.strftime('%Y-%m-%d %H:%M')} "
            f"to {end_date.strftime('%Y-%m-%d %H:%M')}:"
        )
        for table in available_tables:
            click.echo(
                f"  Table {table.number} (ID: {table.id}, "
                f"Capacity: {table.capacity})"
            )
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
    except Exception as e:
        click.echo(f"Error checking available tables: {e}", err=True)
    finally:
        await close_db()
