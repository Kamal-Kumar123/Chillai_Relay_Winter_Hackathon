"""Notifications service."""
from __future__ import annotations

from typing import Any, Dict, List

from app.repositories import notifications as notif_repo


def list_notifications(recipient_id: str) -> List[Dict[str, Any]]:
    return notif_repo.list_notifications(recipient_id)


def mark_notification_read(notification_id: str) -> Dict[str, Any]:
    return notif_repo.mark_read(notification_id)


def create_notification(data: Dict[str, Any]) -> Dict[str, Any]:
    return notif_repo.create_notification(data)
