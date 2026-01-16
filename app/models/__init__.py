"""
Database model package.

This package exposes the SQLAlchemy ORM models used by the application.
Only models intended to be used outside of this package are exported
via the __all__ definition.

Currently exposed models:
- User
"""

from app.models.user import User

__all__ = ["User"]
