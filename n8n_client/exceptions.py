"""n8n client exceptions."""
from __future__ import annotations


class N8nError(Exception):
    """Base exception for n8n client errors."""


class N8nAuthError(N8nError):
    """Authentication or authorization error."""


class N8nNotFoundError(N8nError):
    """Resource not found."""


class N8nAPIError(N8nError):
    """General API error with status code."""

    def __init__(self, message: str, status_code: int = 0, response_body: str = "") -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body

    def __repr__(self) -> str:
        return f"N8nAPIError(status={self.status_code}, message={self!s})"


class N8nValidationError(N8nError):
    """Request validation error."""


class N8nConnectionError(N8nError):
    """Failed to connect to n8n server."""
