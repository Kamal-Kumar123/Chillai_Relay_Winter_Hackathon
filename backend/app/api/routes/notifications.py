"""Notification routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import CurrentUser, get_current_user
from app.schemas.notifications import NotificationListResponse, NotificationResponse
from app.services import notifications as notif_service

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=NotificationListResponse)
async def list_notifications(
    user: CurrentUser = Depends(get_current_user),
):
    items = notif_service.list_notifications(user.user_id)
    org_notifs = notif_service.list_notifications(user.organisation_id)
    all_notifs = items + org_notifs
    seen = set()
    unique = []
    for n in all_notifs:
        nid = n.get("notification_id")
        if nid not in seen:
            seen.add(nid)
            unique.append(n)
    unique.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return NotificationListResponse(
        items=[NotificationResponse(**n) for n in unique],
        count=len(unique),
    )


@router.patch("/{notification_id}/read")
async def mark_read(
    notification_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    return notif_service.mark_notification_read(notification_id)
