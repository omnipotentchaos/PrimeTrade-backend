"""
PrimeTrade Backend - Auth Middleware

FastAPI dependencies for JWT verification and role-based access control.
"""

from fastapi import Depends, Header
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.user import User, UserRole
from app.utils.security import decode_access_token
from app.utils.exceptions import UnauthorizedException, ForbiddenException


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    """
    Extract and validate JWT from Authorization header.

    Returns the authenticated User object.
    Raises 401 if token is missing, invalid, or user not found.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedException("Missing or invalid Authorization header")

    token = authorization.split("Bearer ")[1]
    payload = decode_access_token(token)

    if payload is None:
        raise UnauthorizedException("Token is invalid or expired")

    user_id: str = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException("Token payload is malformed")

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise UnauthorizedException("User not found")

    if not user.is_active:
        raise UnauthorizedException("Account is deactivated")

    return user


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency that ensures the current user has admin role.

    Raises 403 if user is not an admin.
    """
    if current_user.role != UserRole.ADMIN:
        raise ForbiddenException("Admin access required")
    return current_user
