import uuid
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedException
from app.core.security import verify_token
from app.database import get_db
from app.models.user import User
from app.services.auth_service import AuthService

security = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    user_id_str = verify_token(credentials.credentials, token_type="access")
    if not user_id_str:
        raise UnauthorizedException("Invalid or expired token")
    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(uuid.UUID(user_id_str))
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")
    return user


async def get_current_superuser(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_superuser:
        from app.core.exceptions import ForbiddenException
        raise ForbiddenException()
    return current_user


CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentSuperuser = Annotated[User, Depends(get_current_superuser)]
DB = Annotated[AsyncSession, Depends(get_db)]
