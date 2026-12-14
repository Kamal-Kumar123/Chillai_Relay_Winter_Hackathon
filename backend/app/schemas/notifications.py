"""Notification schemas."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    notification_id: str
    recipient_id: str
    type: str
    message: str
    related_entity_id: Optional[str] = None
    status: str = "unread"
    created_at: str = ""


class NotificationListResponse(BaseModel):
    items: List[NotificationResponse]
    count: int
