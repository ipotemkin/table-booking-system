"""User service."""

from uuid import UUID

from src.crud.user import user_crud
from src.schemas.user import UserCreate, UserResponse, UserUpdate
from src.services.auth import auth_service


class UserService:
    """Service for user operations."""

    async def create_user(self, user_data: UserCreate) -> UserResponse:
        """Create a new user."""
        hashed_password = auth_service.hash_password(user_data.password)
        user_dict = user_data.model_dump(exclude={"password"})
        user_dict["hashed_password"] = hashed_password
        user = await user_crud.create(obj_in=user_dict)
        return UserResponse.model_validate(user)

    async def get_user(self, user_id: UUID) -> UserResponse | None:
        """Get user by ID."""
        user = await user_crud.get(user_id)
        if not user:
            return None
        return UserResponse.model_validate(user)

    async def update_user(
        self, user_id: UUID, user_data: UserUpdate
    ) -> UserResponse | None:
        """Update user."""
        user = await user_crud.get(user_id)
        if not user:
            return None

        update_dict = user_data.model_dump(exclude_unset=True)
        if "password" in update_dict:
            update_dict["hashed_password"] = auth_service.hash_password(
                update_dict.pop("password")
            )

        updated_user = await user_crud.update(db_obj=user, obj_in=update_dict)
        return UserResponse.model_validate(updated_user)

    async def delete_user(self, user_id: UUID) -> bool:
        """Delete user."""
        return await user_crud.remove(id=user_id)


user_service = UserService()
