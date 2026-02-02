"""Authentication CLI commands."""

import asyncio

import click

from src.database import close_db, init_db
from src.schemas.user import UserCreate, UserLogin
from src.services.auth import auth_service
from src.services.user import user_service


@click.group()
def auth_group() -> None:
    """User authentication commands."""
    pass


@auth_group.command()
@click.option("--username", required=True, help="Username")
@click.option("--email", required=True, help="Email address")
@click.option("--password", required=True, help="Password")
def register(username: str, email: str, password: str) -> None:
    """Register a new user."""
    asyncio.run(_register(username, email, password))


async def _register(username: str, email: str, password: str) -> None:
    """Register user."""
    try:
        await init_db()
        user_data = UserCreate(
            username=username, email=email, password=password
        )
        user = await user_service.create_user(user_data)
        click.echo(f"User {user.username} registered successfully!")
        click.echo(f"User ID: {user.id}")
    except Exception as e:
        click.echo(f"Error registering user: {e}", err=True)
    finally:
        await close_db()


@auth_group.command()
@click.option("--username", required=True, help="Username")
@click.option("--password", required=True, help="Password")
def login(username: str, password: str) -> None:
    """Login user."""
    asyncio.run(_login(username, password))


async def _login(username: str, password: str) -> None:
    """Login user."""
    try:
        await init_db()
        login_data = UserLogin(username=username, password=password)
        user = await auth_service.authenticate(login_data)
        if user:
            click.echo(f"Login successful! Welcome, {user.username}!")
            click.echo(f"User ID: {user.id}")
        else:
            click.echo("Invalid username or password.", err=True)
    except Exception as e:
        click.echo(f"Error during login: {e}", err=True)
    finally:
        await close_db()
