"""Table management CLI commands."""

import asyncio
from uuid import UUID

import click

from src.database import close_db, init_db
from src.schemas.table import TableCreate, TableUpdate
from src.services.table import table_service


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
