from __future__ import annotations


class AppError(Exception):
    """Base application error."""


class NotFoundError(AppError):
    """Raised when a resource does not exist."""


class ConflictError(AppError):
    """Raised when a resource cannot be created or updated."""


class PermissionDeniedError(AppError):
    """Raised when the current user lacks permission."""


class InvalidRequestError(AppError):
    """Raised when a request is semantically invalid."""

