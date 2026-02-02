"""User CRUD operations."""

from src.crud.base import CRUDBase
from src.models.user import User
from src.schemas.user import UserCreate, UserUpdate


class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    """CRUD operations for User model."""

    async def get_by_username(self, username: str) -> User | None:
        """Get user by username."""
        return await self.get_first(username=username)

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        return await self.get_first(email=email)


user_crud = CRUDUser(User)
