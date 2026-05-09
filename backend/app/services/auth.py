"""
PrimeTrade Backend - Auth Service

Business logic for user registration and authentication.
"""

import logging
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.schemas.user import UserRegisterRequest
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.exceptions import ConflictException, UnauthorizedException

logger = logging.getLogger(__name__)


def register_user(db: Session, payload: UserRegisterRequest) -> User:
    """
    Register a new user.

    - Checks for duplicate email / username.
    - Hashes password with bcrypt.
    - First user auto-promoted to admin.

    Returns:
        Created User object.
    """
    # Check duplicate email
    if db.query(User).filter(User.email == payload.email).first():
        raise ConflictException("Email is already registered")

    # Check duplicate username
    if db.query(User).filter(User.username == payload.username).first():
        raise ConflictException("Username is already taken")

    # First user becomes admin
    user_count = db.query(User).count()
    role = UserRole.ADMIN if user_count == 0 else UserRole.USER

    user = User(
        email=payload.email,
        username=payload.username,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
        role=role,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    logger.info(f"User registered: {user.username} (role={user.role.value})")
    return user


def authenticate_user(db: Session, email: str, password: str) -> tuple[User, str]:
    """
    Authenticate a user and issue a JWT.

    Returns:
        Tuple of (User, access_token).

    Raises:
        UnauthorizedException if credentials are invalid.
    """
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.hashed_password):
        raise UnauthorizedException("Invalid email or password")

    if not user.is_active:
        raise UnauthorizedException("Account is deactivated")

    access_token = create_access_token(
        data={"sub": user.id, "role": user.role.value, "username": user.username}
    )

    logger.info(f"User authenticated: {user.username}")
    return user, access_token
