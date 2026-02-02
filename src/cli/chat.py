"""Interactive chat mode for CLI."""

import asyncio
import signal
import sys
from uuid import UUID

import click

from src.database import close_db, init_db
from src.schemas.booking import BookingCreate, BookingUpdate
from src.schemas.table import TableCreate, TableResponse, TableUpdate
from src.schemas.user import UserCreate, UserLogin
from src.services.auth import auth_service
from src.services.booking import booking_service
from src.services.table import table_service
from src.services.user import user_service
from src.utils.datetime import parse_datetime


class ChatMode:
    """Interactive chat mode handler."""

    def __init__(self) -> None:
        """Initialize chat mode."""
        self.running = True
        self.current_user_id: UUID | None = None
        signal.signal(signal.SIGINT, self._handle_interrupt)

    def _handle_interrupt(self, signum: int, frame: object) -> None:
        """Handle Ctrl-C interrupt."""
        click.echo("\n\nExiting... Goodbye!")
        self.running = False
        sys.exit(0)

    def _print_menu(self) -> None:
        """Print main menu."""
        click.echo("\n" + "=" * 50)
        click.echo("Restaurant Table Booking System")
        click.echo("=" * 50)
        click.echo("1. Authentication")
        click.echo("2. Table Management")
        click.echo("3. Booking Management")
        click.echo("0. Exit")
        click.echo("=" * 50)

    def _print_auth_menu(self) -> None:
        """Print authentication menu."""
        click.echo("\n" + "-" * 50)
        click.echo("Authentication")
        click.echo("-" * 50)
        click.echo("1. Register")
        click.echo("2. Login")
        click.echo("0. Back to main menu")
        click.echo("-" * 50)

    def _print_table_menu(self) -> None:
        """Print table management menu."""
        click.echo("\n" + "-" * 50)
        click.echo("Table Management")
        click.echo("-" * 50)
        click.echo("1. Create table")
        click.echo("2. List tables")
        click.echo("3. Update table")
        click.echo("4. Delete table")
        click.echo("5. Check available tables")
        click.echo("0. Back to main menu")
        click.echo("-" * 50)

    def _print_booking_menu(self) -> None:
        """Print booking management menu."""
        click.echo("\n" + "-" * 50)
        click.echo("Booking Management")
        click.echo("-" * 50)
        click.echo("1. Create booking")
        click.echo("2. List my bookings")
        click.echo("3. Update booking")
        click.echo("4. Delete booking")
        click.echo("0. Back to main menu")
        click.echo("-" * 50)

    async def _handle_auth(self) -> None:
        """Handle authentication menu."""
        while self.running:
            try:
                self._print_auth_menu()
                choice_input = click.prompt(
                    "Select option", type=str, default="0"
                )
                if choice_input.lower() in ("exit", "quit", "q", "0"):
                    break
                choice = int(choice_input)

                if choice == 1:
                    await self._register()
                elif choice == 2:
                    await self._login()
                else:
                    click.echo("Invalid option. Please try again.")
            except (KeyboardInterrupt, EOFError):
                break
            except ValueError:
                click.echo("Invalid option. Please enter a number.")

    async def _register(self) -> None:
        """Register a new user."""
        try:
            await init_db()
            username = click.prompt("Username", type=str)
            email = click.prompt("Email", type=str)
            password = click.prompt("Password", type=str, hide_input=True)

            user_data = UserCreate(
                username=username, email=email, password=password
            )
            user = await user_service.create_user(user_data)
            click.echo(f"\n✓ User {user.username} registered successfully!")
            click.echo(f"User ID: {user.id}")
            self.current_user_id = user.id
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _login(self) -> None:
        """Login user."""
        try:
            await init_db()
            username = click.prompt("Username", type=str)
            password = click.prompt("Password", type=str, hide_input=True)

            login_data = UserLogin(username=username, password=password)
            user = await auth_service.authenticate(login_data)
            if user:
                click.echo(f"\n✓ Login successful! Welcome, {user.username}!")
                click.echo(f"User ID: {user.id}")
                self.current_user_id = user.id
            else:
                click.echo("\n✗ Invalid username or password.", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _handle_tables(self) -> None:
        """Handle table management menu."""
        while self.running:
            try:
                self._print_table_menu()
                choice_input = click.prompt(
                    "Select option", type=str, default="0"
                )
                if choice_input.lower() in ("exit", "quit", "q", "0"):
                    break
                choice = int(choice_input)

                if choice == 1:
                    await self._create_table()
                elif choice == 2:
                    await self._list_tables()
                elif choice == 3:
                    await self._update_table()
                elif choice == 4:
                    await self._delete_table()
                elif choice == 5:
                    await self._check_available_tables()
                else:
                    click.echo("Invalid option. Please try again.")
            except (KeyboardInterrupt, EOFError):
                break
            except ValueError:
                click.echo("Invalid option. Please enter a number.")

    async def _create_table(self) -> None:
        """Create a new table."""
        try:
            await init_db()
            number = click.prompt("Table number", type=int)
            capacity = click.prompt("Table capacity", type=int)

            table_data = TableCreate(number=number, capacity=capacity)
            table = await table_service.create_table(table_data)
            click.echo(f"\n✓ Table {table.number} created successfully!")
            click.echo(f"Table ID: {table.id}")
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _list_tables(self) -> None:
        """List all tables."""
        try:
            await init_db()
            tables = await table_service.list_tables()
            if not tables:
                click.echo("\nNo tables found.")
                return

            click.echo("\nTables:")
            for table in tables:
                click.echo(
                    f"  ID: {table.id}, Number: {table.number}, "
                    f"Capacity: {table.capacity}"
                )
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _update_table(self) -> None:
        """Update a table."""
        try:
            await init_db()
            table_id = click.prompt("Table ID", type=str)
            number_str = click.prompt(
                "New table number (press Enter to skip)", type=str, default=""
            )
            capacity_str = click.prompt(
                "New table capacity (press Enter to skip)", type=str, default=""
            )

            number = int(number_str) if number_str else None
            capacity = int(capacity_str) if capacity_str else None

            table_data = TableUpdate(number=number, capacity=capacity)
            table = await table_service.update_table(UUID(table_id), table_data)
            if table:
                click.echo(f"\n✓ Table {table.id} updated successfully!")
            else:
                click.echo("\n✗ Table not found.", err=True)
        except ValueError as e:
            click.echo(f"\n✗ Invalid input: {e}", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _delete_table(self) -> None:
        """Delete a table."""
        try:
            await init_db()
            table_id = click.prompt("Table ID to delete", type=str)

            deleted = await table_service.delete_table(UUID(table_id))
            if deleted:
                click.echo("\n✓ Table deleted successfully!")
            else:
                click.echo("\n✗ Table not found.", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _check_available_tables(self) -> None:
        """Check available tables for a time period."""
        from datetime import timedelta

        try:
            await init_db()
            start_date_str = click.prompt(
                "Start date (YYYY-MM-DD HH:MM)", type=str
            )
            start_date = parse_datetime(start_date_str)

            duration_choice = click.prompt(
                "Specify end time? (1=duration hours, 2=end time, "
                "Enter=default 2 hours)",
                type=str,
                default="",
            )

            if duration_choice == "1":
                duration_hours = click.prompt(
                    "Duration in hours", type=float, default=2.0
                )
                end_date = start_date + timedelta(hours=duration_hours)
            elif duration_choice == "2":
                end_date_str = click.prompt(
                    "End date (YYYY-MM-DD HH:MM)", type=str
                )
                end_date = parse_datetime(end_date_str)
            else:
                # Default to 2 hours
                end_date = start_date + timedelta(hours=2)

            available_tables = await table_service.get_available_tables(
                start_date, end_date
            )

            if not available_tables:
                click.echo(
                    f"\n✗ No available tables from "
                    f"{start_date.strftime('%Y-%m-%d %H:%M')} "
                    f"to {end_date.strftime('%Y-%m-%d %H:%M')}."
                )
                return

            click.echo(
                f"\n✓ Available tables from "
                f"{start_date.strftime('%Y-%m-%d %H:%M')} "
                f"to {end_date.strftime('%Y-%m-%d %H:%M')}:"
            )
            for table in available_tables:
                click.echo(
                    f"  Table {table.number} (ID: {table.id}, "
                    f"Capacity: {table.capacity})"
                )
        except ValueError as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _handle_bookings(self) -> None:
        """Handle booking management menu."""
        if not self.current_user_id:
            click.echo("\n✗ Please login first to manage bookings.")
            return

        while self.running:
            try:
                self._print_booking_menu()
                choice_input = click.prompt(
                    "Select option", type=str, default="0"
                )
                if choice_input.lower() in ("exit", "quit", "q", "0"):
                    break
                choice = int(choice_input)

                if choice == 1:
                    await self._create_booking()
                elif choice == 2:
                    await self._list_bookings()
                elif choice == 3:
                    await self._update_booking()
                elif choice == 4:
                    await self._delete_booking()
                else:
                    click.echo("Invalid option. Please try again.")
            except (KeyboardInterrupt, EOFError):
                break
            except ValueError:
                click.echo("Invalid option. Please enter a number.")

    async def _create_booking(self) -> None:
        """Create a new booking."""
        try:
            await init_db()
            # Show available tables
            tables = await table_service.list_tables()
            if not tables:
                click.echo(
                    "\n✗ No tables available. Please create tables first."
                )
                return

            click.echo("\nAvailable tables:")
            for t in tables:
                click.echo(
                    f"  Table {t.number} (ID: {t.id}, Capacity: {t.capacity})"
                )

            # Allow user to enter either table number or UUID
            table_input = click.prompt(
                "\nEnter table number or table ID", type=str
            )

            # Try to find table by number first, then by UUID
            table: TableResponse | None = None
            try:
                table_number = int(table_input)
                for t in tables:
                    if t.number == table_number:
                        table = t
                        break
                if not table:
                    click.echo(
                        f"\n✗ Table with number {table_number} not found."
                    )
                    return
            except ValueError:
                # Not a number, try as UUID
                try:
                    table_id = UUID(table_input)
                    found_table = await table_service.get_table(table_id)
                    if not found_table:
                        click.echo(
                            f"\n✗ Table with ID {table_input} not found."
                        )
                        return
                    table = found_table
                except ValueError:
                    click.echo(f"\n✗ Invalid table identifier: {table_input}")
                    click.echo("Please enter a valid table number or UUID.")
                    return

            if table is None:
                click.echo("\n✗ Table not found.")
                return

            booking_date_str = click.prompt(
                "Booking start date (YYYY-MM-DD HH:MM)", type=str
            )
            booking_dt = parse_datetime(booking_date_str)

            # Ask for duration or end time
            duration_choice = click.prompt(
                "Specify booking duration? "
                "(1=hours, 2=end time, Enter=default 2 hours)",
                type=str,
                default="",
            )

            duration_hours = None
            booking_end_date = None

            if duration_choice == "1":
                duration_hours = click.prompt(
                    "Booking duration in hours", type=float, default=2.0
                )
            elif duration_choice == "2":
                end_date_str = click.prompt(
                    "Booking end date (YYYY-MM-DD HH:MM)", type=str
                )
                booking_end_date = parse_datetime(end_date_str)
            else:
                # Default to 2 hours
                duration_hours = 2.0

            guests_count = click.prompt("Number of guests", type=int)

            booking_data = BookingCreate(
                table_id=table.id,
                booking_date=booking_dt,
                duration_hours=duration_hours,
                booking_end_date=booking_end_date,
                guests_count=guests_count,
            )
            if self.current_user_id is None:
                click.echo("\n✗ Please login first.")
                return
            booking = await booking_service.create_booking(
                self.current_user_id, booking_data
            )
            click.echo(f"\n✓ Booking {booking.id} created successfully!")
            click.echo(
                f"Table: {table.number}, "
                f"From: {booking.booking_date.strftime('%Y-%m-%d %H:%M')}, "
                f"To: {booking.booking_end_date.strftime('%Y-%m-%d %H:%M')}"
            )
        except ValueError as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _list_bookings(self) -> None:
        """List user bookings."""
        try:
            await init_db()
            if self.current_user_id is None:
                click.echo("\n✗ Please login first.")
                return
            bookings = await booking_service.list_user_bookings(
                self.current_user_id
            )
            if not bookings:
                click.echo("\nNo bookings found.")
                return

            # Get table numbers for display
            tables = await table_service.list_tables()
            table_map = {str(t.id): t.number for t in tables}

            click.echo("\nYour bookings:")
            for booking in bookings:
                table_number = table_map.get(
                    str(booking.table_id), booking.table_id
                )
                date_from = booking.booking_date.strftime("%Y-%m-%d %H:%M")
                date_to = booking.booking_end_date.strftime("%Y-%m-%d %H:%M")
                click.echo(
                    f"  ID: {booking.id}, Table: {table_number}, "
                    f"From: {date_from}, To: {date_to}, "
                    f"Guests: {booking.guests_count}"
                )
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _update_booking(self) -> None:
        """Update a booking."""
        try:
            await init_db()
            booking_id = click.prompt("Booking ID", type=str)

            # Show available tables if user wants to change table
            table_id_str = click.prompt(
                "New table number or ID (press Enter to skip)",
                type=str,
                default="",
            )

            from datetime import datetime

            update_data: dict[str, UUID | datetime | int] = {}

            if table_id_str:
                # Try to find table by number first, then by UUID
                found_table = None
                try:
                    table_number = int(table_id_str)
                    tables = await table_service.list_tables()
                    for t in tables:
                        if t.number == table_number:
                            found_table = t
                            break
                    if not found_table:
                        click.echo(
                            f"\n✗ Table with number {table_number} not found."
                        )
                        return
                    update_data["table_id"] = found_table.id
                except ValueError:
                    # Not a number, try as UUID
                    try:
                        table_id = UUID(table_id_str)
                        found_table = await table_service.get_table(table_id)
                        if not found_table:
                            click.echo(
                                f"\n✗ Table with ID {table_id_str} not found."
                            )
                            return
                        update_data["table_id"] = table_id
                    except ValueError:
                        click.echo(
                            f"\n✗ Invalid table identifier: {table_id_str}"
                        )
                        return

            booking_date_str = click.prompt(
                "New booking start date (YYYY-MM-DD HH:MM) "
                "(press Enter to skip)",
                type=str,
                default="",
            )
            booking_date = None
            if booking_date_str:
                booking_date = parse_datetime(booking_date_str)
                update_data["booking_date"] = booking_date

            # Ask for duration or end time if start date is being updated
            if booking_date:
                duration_choice = click.prompt(
                    "Specify booking duration? "
                    "(1=hours, 2=end time, Enter=keep current)",
                    type=str,
                    default="",
                )

                if duration_choice == "1":
                    duration_hours = click.prompt(
                        "Booking duration in hours", type=float, default=2.0
                    )
                    update_data["duration_hours"] = duration_hours
                elif duration_choice == "2":
                    end_date_str = click.prompt(
                        "Booking end date (YYYY-MM-DD HH:MM)", type=str
                    )
                    update_data["booking_end_date"] = parse_datetime(
                        end_date_str
                    )
            else:
                # Can still update end date separately
                end_date_str = click.prompt(
                    "New booking end date (YYYY-MM-DD HH:MM) "
                    "(press Enter to skip)",
                    type=str,
                    default="",
                )
                if end_date_str:
                    update_data["booking_end_date"] = parse_datetime(
                        end_date_str
                    )

            guests_count_str = click.prompt(
                "New number of guests (press Enter to skip)",
                type=str,
                default="",
            )
            if guests_count_str:
                update_data["guests_count"] = int(guests_count_str)

            if not update_data:
                click.echo("\n✗ No fields to update.")
                return

            booking_update = BookingUpdate.model_validate(update_data)
            booking = await booking_service.update_booking(
                UUID(booking_id), booking_update
            )
            if booking:
                click.echo(f"\n✓ Booking {booking.id} updated successfully!")
            else:
                click.echo("\n✗ Booking not found.", err=True)
        except ValueError as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def _delete_booking(self) -> None:
        """Delete a booking."""
        try:
            await init_db()
            booking_id = click.prompt("Booking ID to delete", type=str)

            deleted = await booking_service.delete_booking(UUID(booking_id))
            if deleted:
                click.echo("\n✓ Booking deleted successfully!")
            else:
                click.echo("\n✗ Booking not found.", err=True)
        except Exception as e:
            click.echo(f"\n✗ Error: {e}", err=True)
        finally:
            await close_db()

    async def run(self) -> None:
        """Run interactive chat mode."""
        click.echo("Welcome to Restaurant Table Booking System!")
        click.echo("Type 'exit' or press Ctrl-C to quit\n")

        while self.running:
            try:
                self._print_menu()
                try:
                    choice_input = click.prompt(
                        "Select option (or 'exit' to quit)",
                        type=str,
                        default="0",
                    )
                    if choice_input.lower() in ("exit", "quit", "q"):
                        if click.confirm("Are you sure you want to exit?"):
                            click.echo("Goodbye!")
                            break
                        continue
                    choice = int(choice_input)
                except ValueError:
                    click.echo("Invalid option. Please enter a number.")
                    continue

                if choice == 0:
                    if click.confirm("Are you sure you want to exit?"):
                        click.echo("Goodbye!")
                        break
                elif choice == 1:
                    await self._handle_auth()
                elif choice == 2:
                    await self._handle_tables()
                elif choice == 3:
                    await self._handle_bookings()
                else:
                    click.echo("Invalid option. Please try again.")
            except KeyboardInterrupt:
                click.echo("\n\nExiting... Goodbye!")
                self.running = False
                break
            except EOFError:
                click.echo("\n\nExiting... Goodbye!")
                self.running = False
                break


@click.command()
def chat() -> None:
    """Start interactive chat mode."""
    chat_mode = ChatMode()
    asyncio.run(chat_mode.run())
