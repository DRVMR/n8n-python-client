"""Utility functions for the n8n client."""
from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import urljoin


def build_url(base_url: str, path: str) -> str:
    """Construct a full API URL."""
    base = base_url.rstrip("/") + "/"
    path = path.lstrip("/")
    return urljoin(base, path)


def clean_none(d: Dict[str, Any]) -> Dict[str, Any]:
    """Remove None values from a dictionary."""
    return {k: v for k, v in d.items() if v is not None}


def paginate(items: list, page: int = 1, limit: int = 10) -> list:
    """Simple in-memory pagination helper."""
    start = (page - 1) * limit
    return items[start:start + limit]


def format_duration(seconds: Optional[float]) -> str:
    """Format a duration in seconds to human-readable string."""
    if seconds is None:
        return "N/A"
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds / 60)
    secs = seconds % 60
    return f"{minutes}m {secs:.0f}s"
