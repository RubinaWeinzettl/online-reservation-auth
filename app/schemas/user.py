"""
Pydantic schemas for user and authentication payloads.

This module defines the request and response models ("schemas") used by
the Auth Service API. Schemas are separate from database models and
control:
- validation of incoming request data (e.g., registration/login)
- the shape of outgoing API responses (e.g., /me, /register)
- token responses and token payload structure (JWT claims)
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Shared fields for user-related schemas."""
    email: EmailStr


class UserCreate(UserBase):
    """Request schema for user registration."""
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    """Request schema for user login."""
    email: EmailStr
    password: str


class UserRead(UserBase):
    """Response schema for returning user data via the API."""
    user_id: str
    email_norm: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    """Response schema for JWT access token responses."""
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Schema representing the decoded JWT payload (claims)."""
    sub: Optional[str] = None
    exp: Optional[int] = None
