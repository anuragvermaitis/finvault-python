from collections.abc import Iterable
from enum import StrEnum

from fastapi import Depends, HTTPException, status

from app.modules.auth.dependencies import get_current_user
from app.modules.users.models import User


class Role(StrEnum):
    USER = "user"
    ADVISOR = "advisor"
    ADMIN = "admin"


def require_roles(allowed_roles: Iterable[Role]):
    allowed = {role.value for role in allowed_roles}

    async def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return current_user

    return dependency
