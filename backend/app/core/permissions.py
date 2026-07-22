from collections.abc import Callable

from fastapi import Depends, HTTPException

from app.core.security import get_current_user
from app.models import User


def require_roles(*allowed_roles: str) -> Callable:
    """Return a dependency that permits only the given user roles."""

    def role_dependency(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions",
            )

        return current_user

    return role_dependency
