"""Main CLI interface."""

import asyncio

import click

from src.cli.auth import auth_group
from src.cli.booking import booking_group
from src.cli.chat import chat
from src.cli.table import table_group
from src.database import close_db, init_db


@click.group()
def cli() -> None:
    """CLI application for restaurant table booking."""
    pass


@cli.command()
def init() -> None:
    """Initialize database connection."""
    asyncio.run(_init_db())


async def _init_db() -> None:
    """Initialize database."""
    try:
        await init_db()
        click.echo("Database initialized successfully.")
    except Exception as e:
        click.echo(f"Error initializing database: {e}", err=True)
    finally:
        await close_db()


cli.add_command(auth_group)
cli.add_command(table_group)
cli.add_command(booking_group)
cli.add_command(chat)
