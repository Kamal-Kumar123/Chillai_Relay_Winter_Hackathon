"""API dependencies."""
from __future__ import annotations

from typing import Optional

from fastapi import Header

from app.core.security import CurrentUser, get_current_user


async def get_idempotency_key(
    x_idempotency_key: Optional[str] = Header(None),
) -> Optional[str]:
    return x_idempotency_key
