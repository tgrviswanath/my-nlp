"""Simple API-key auth for the backend gateway."""
from fastapi import Header, HTTPException

from app.core.config import settings


async def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """
    Require X-API-Key when API_KEY is configured.
    If API_KEY is empty, auth is disabled (local demo mode).
    """
    expected = (settings.API_KEY or "").strip()
    if not expected:
        return
    if not x_api_key or x_api_key.strip() != expected:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key. Pass header X-API-Key.",
        )
