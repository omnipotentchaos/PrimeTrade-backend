"""
PrimeTrade Backend - Auth API Routes (v1)

Endpoints:
    POST /register  — Create a new user account
    POST /login     — Authenticate and receive JWT
    GET  /me        — Get current user profile (protected)
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
)
from app.services.auth import register_user, authenticate_user
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new account. The first registered user is auto-promoted to admin.",
)
async def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, payload)
    from app.utils.security import create_access_token
    token = create_access_token(
        data={"sub": user.id, "role": user.role.value, "username": user.username}
    )
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login with credentials",
    description="Authenticate with email + password. Returns a JWT access token.",
)
async def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user, token = authenticate_user(db, payload.email, payload.password)
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Returns the profile of the currently authenticated user.",
)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
