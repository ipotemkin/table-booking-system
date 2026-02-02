"""Table service."""

from datetime import datetime
from uuid import UUID

from src.crud.booking import booking_crud
from src.crud.table import table_crud
from src.schemas.table import TableCreate, TableResponse, TableUpdate


class TableService:
    """Service for table operations."""

    async def create_table(self, table_data: TableCreate) -> TableResponse:
        """Create a new table."""
        table = await table_crud.create(obj_in=table_data)
        return TableResponse.model_validate(table)

    async def get_table(self, table_id: UUID) -> TableResponse | None:
        """Get table by ID."""
        table = await table_crud.get(table_id)
        if not table:
            return None
        return TableResponse.model_validate(table)

    async def list_tables(self) -> list[TableResponse]:
        """List all tables."""
        tables = await table_crud.list()
        return [TableResponse.model_validate(table) for table in tables]

    async def update_table(
        self, table_id: UUID, table_data: TableUpdate
    ) -> TableResponse | None:
        """Update table."""
        table = await table_crud.get(table_id)
        if not table:
            return None

        updated_table = await table_crud.update(db_obj=table, obj_in=table_data)
        return TableResponse.model_validate(updated_table)

    async def delete_table(self, table_id: UUID) -> bool:
        """Delete table."""
        return await table_crud.remove(id=table_id)

    async def get_available_tables(
        self, start_date: datetime, end_date: datetime
    ) -> list[TableResponse]:
        """Get tables available for booking in the given time range."""
        all_tables = await self.list_tables()
        available_tables = []

        for table in all_tables:
            # Check if table has conflicting bookings
            conflicting = await booking_crud.get_conflicting_bookings(
                table.id, start_date, end_date
            )
            if not conflicting:
                available_tables.append(table)

        return available_tables


table_service = TableService()
