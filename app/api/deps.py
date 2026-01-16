"""
FastAPI dependencies for authentication and database access.

This module defines reusable dependency functions used across the API layer.

Responsibilities:
- Provide a SQLAlchemy database session
- Authenticate users via email and password
- Resolve the currently authenticated user from a JWT access token

These dependencies help keep route handlers small and focused by
centralizing infrastructure and security concerns.
"""

from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import TokenPayload

# OAuth2 scheme used by FastAPI to extract the Bearer token from requests
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_db_session() -> Generator[Session, None, None]:
    """
    Provide a SQLAlchemy database session.

    This dependency yields a database session and ensures that
    session lifecycle management is handled consistently.

    Yields:
        Session: An active SQLAlchemy database session.
    """
    yield from get_db()


def authenticate_user(db: Session, email: str, password: str) -> User:
    """
    Authenticate a user using email and password.

    Looks up the user by normalized email (email_norm) to ensure that
    different casing/whitespace does not affect login.
    """
    email_norm = email.strip().lower()

    user = db.query(User).filter(User.email_norm == email_norm).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_current_user(
    db: Session = Depends(get_db_session),
    token: str = Depends(oauth2_scheme),
) -> User:
    """
    Resolve the currently authenticated user from a JWT token.

    This dependency decodes the JWT access token, validates its payload,
    and retrieves the associated user from the database.

    Args:
        db (Session): Active database session.
        token (str): JWT access token extracted from the Authorization header.

    Returns:
        User: The currently authenticated user.

    Raises:
        HTTPException: If token validation fails or the user does not exist.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
        token_data = TokenPayload(**payload)
    except JWTError:
        raise credentials_exception

    if token_data.sub is None:
        raise credentials_exception

    user = db.query(User).filter(User.user_id == token_data.sub).first()
    if user is None:
        raise credentials_exception

    return user
