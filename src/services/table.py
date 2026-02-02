"""Table service."""

from uuid import UUID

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


table_service = TableService()
