"""
Authentication API routes.

This module defines the HTTP endpoints related to authentication
and user identity management for the Auth Service.

Endpoints provided:
- POST /register : Register a new user using email and password
- POST /login    : Authenticate a user and issue a JWT access token
- GET  /me       : Return the currently authenticated user

The routes in this module delegate authentication logic and security
concerns to shared dependencies and helper functions, keeping the
endpoint handlers focused on request/response handling.
"""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import authenticate_user, get_current_user, get_db_session
from app.core.config import settings
from app.core.security import create_access_token, get_password_hash
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserLogin, UserRead

router = APIRouter()


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    user_in: UserCreate,
    db: Session = Depends(get_db_session),
) -> User:
    """
    Register a new user.

    This endpoint creates a new user account using an email address
    and password. The password is hashed before being stored.

    Args:
        user_in (UserCreate): Incoming user registration data.
        db (Session): Active database session.

    Returns:
        User: The newly created user.

    Raises:
        HTTPException: If the email address is already registered.
    """
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = User(
        email=user_in.email,
        email_norm=user_in.email.lower(),
        password_hash=get_password_hash(user_in.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post("/login", response_model=Token)
def login(
    user_in: UserLogin,
    db: Session = Depends(get_db_session),
) -> Token:
    """
    Authenticate a user and issue a JWT access token.

    This endpoint verifies the user's credentials and returns
    a signed JWT access token if authentication is successful.

    Args:
        user_in (UserLogin): Login credentials (email and password).
        db (Session): Active database session.

    Returns:
        Token: JWT access token.
    """
    user = authenticate_user(db, user_in.email, user_in.password)

    access_token_expires = timedelta(
        minutes=settings.access_token_expire_minutes
    )

    token = create_access_token(
        subject=user.user_id,
        expires_delta=access_token_expires,
    )

    return Token(access_token=token)


@router.get("/me", response_model=UserRead)
def read_me(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Return the currently authenticated user.

    This endpoint requires a valid JWT access token and returns
    the user associated with that token.

    Args:
        current_user (User): Authenticated user resolved from JWT.

    Returns:
        User: The current user.
    """
    return current_user
