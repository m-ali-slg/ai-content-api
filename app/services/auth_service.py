import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password, verify_token
from app.models.user import User
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, data: UserCreate) -> User:
        existing = await self.db.execute(
            select(User).where((User.email == data.email) | (User.username == data.username))
        )
        if existing.scalar_one_or_none():
            raise ConflictException("Email or username already registered")

        user = User(
            email=data.email,
            username=data.username,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def authenticate(self, username_or_email: str, password: str) -> User:
        result = await self.db.execute(
            select(User).where(
                (User.email == username_or_email) | (User.username == username_or_email)
            )
        )
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Incorrect credentials")
        if not user.is_active:
            raise UnauthorizedException("Account is inactive")
        return user

    async def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    def create_tokens(self, user_id: uuid.UUID) -> dict:
        return {
            "access_token": create_access_token(user_id),
            "refresh_token": create_refresh_token(user_id),
            "token_type": "bearer",
        }

    async def refresh_tokens(self, refresh_token: str) -> dict:
        user_id_str = verify_token(refresh_token, token_type="refresh")
        if not user_id_str:
            raise UnauthorizedException("Invalid or expired refresh token")
        user = await self.get_user_by_id(uuid.UUID(user_id_str))
        if not user or not user.is_active:
            raise UnauthorizedException("User not found or inactive")
        return self.create_tokens(user.id)
