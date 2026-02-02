"""Table CRUD operations."""

from src.crud.base import CRUDBase
from src.models.table import Table
from src.schemas.table import TableCreate, TableUpdate


class CRUDTable(CRUDBase[Table, TableCreate, TableUpdate]):
    """CRUD operations for Table model."""

    async def get_by_number(self, number: int) -> Table | None:
        """Get table by number."""
        return await self.get_first(number=number)


table_crud = CRUDTable(Table)
