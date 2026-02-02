"""Authentication service."""

import bcrypt

from src.crud.user import user_crud
from src.models.user import User
from src.schemas.user import UserLogin


class AuthService:
    """Service for authentication operations."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Verify a password against a hash."""
        return bcrypt.checkpw(
            password.encode("utf-8"), hashed_password.encode("utf-8")
        )

    async def authenticate(self, login_data: UserLogin) -> User | None:
        """Authenticate a user."""
        user = await user_crud.get_by_username(login_data.username)
        if not user:
            return None

        if not self.verify_password(login_data.password, user.hashed_password):
            return None

        return user

    async def register(self, username: str, email: str, password: str) -> User:
        """Register a new user."""
        hashed_password = self.hash_password(password)
        user_data = {
            "username": username,
            "email": email,
            "hashed_password": hashed_password,
        }
        return await user_crud.create(obj_in=user_data)


auth_service = AuthService()
