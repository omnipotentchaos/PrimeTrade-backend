"""
PrimeTrade Backend - Users API Routes (v1)

Admin-only endpoints for user management.

Endpoints:
    GET  /            — List all users (admin only)
    GET  /{user_id}   — Get a specific user (admin only)
    PATCH /{user_id}  — Update user role/status (admin only)
    DELETE /{user_id} — Delete a user (admin only)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserResponse, MessageResponse
from app.middleware.auth import require_admin
from app.utils.exceptions import NotFoundException, BadRequestException

router = APIRouter(prefix="/users", tags=["Users (Admin)"])


@router.get(
    "/",
    response_model=List[UserResponse],
    summary="List all users",
    description="Admin-only. Returns all registered users.",
)
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    users = db.query(User).offset(skip).limit(limit).all()
    return [UserResponse.model_validate(u) for u in users]


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a specific user",
)
async def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException(f"User '{user_id}' not found")
    return UserResponse.model_validate(user)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user role or status",
)
async def update_user(
    user_id: str,
    role: str = None,
    is_active: bool = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException(f"User '{user_id}' not found")

    if role is not None:
        if role not in [r.value for r in UserRole]:
            raise BadRequestException(f"Invalid role: {role}")
        user.role = UserRole(role)

    if is_active is not None:
        user.is_active = is_active

    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="Delete a user",
)
async def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException(f"User '{user_id}' not found")

    if user.id == admin.id:
        raise BadRequestException("Cannot delete your own account")

    db.delete(user)
    db.commit()
    return MessageResponse(message="User deleted successfully")
