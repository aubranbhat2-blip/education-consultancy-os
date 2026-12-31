from fastapi import Depends, HTTPException, status

from app.modules.auth.models import User
from app.routers.auth import get_current_user


def require_roles(*allowed_roles: str):
    normalized = {r.strip().lower() for r in allowed_roles}

    def _checker(current_user: User = Depends(get_current_user)) -> User:
        role = (getattr(current_user, "role", None) or "").strip().lower()
        if role not in normalized:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {', '.join(sorted(normalized))}",
            )
        return current_user

    return _checker
