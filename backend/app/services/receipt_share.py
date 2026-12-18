"""Direct receipt delivery — EmailJS + Fast2SMS (no device mail/SMS apps)."""
from __future__ import annotations

import re
from typing import Any, Dict, Optional

import httpx

from app.core.config import settings
from app.core.logging import logger


def _normalize_in_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if digits.startswith("91") and len(digits) >= 12:
        return digits[-10:]
    if len(digits) >= 10:
        return digits[-10:]
    return digits


async def send_emailjs(
    *,
    to_email: str,
    subject: str,
    message: str,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not (
        settings.EMAILJS_SERVICE_ID
        and settings.EMAILJS_TEMPLATE_ID
        and settings.EMAILJS_PUBLIC_KEY
    ):
        return {
            "ok": False,
            "message": "EmailJS not configured on server (EMAILJS_SERVICE_ID / TEMPLATE_ID / PUBLIC_KEY).",
        }

    payload: Dict[str, Any] = {
        "service_id": settings.EMAILJS_SERVICE_ID,
        "template_id": settings.EMAILJS_TEMPLATE_ID,
        "user_id": settings.EMAILJS_PUBLIC_KEY,
        "template_params": {
            "to_email": to_email,
            "to_name": (extra or {}).get("donor_name") or "Donor",
            "from_name": "Chillai Relay",
            "subject": subject,
            "message": message,
            **(extra or {}),
        },
    }
    if settings.EMAILJS_PRIVATE_KEY:
        payload["accessToken"] = settings.EMAILJS_PRIVATE_KEY

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                "https://api.emailjs.com/api/v1.0/email/send",
                json=payload,
                headers={"Content-Type": "application/json"},
            )
            if resp.status_code >= 400:
                logger.error(f"EmailJS error {resp.status_code}: {resp.text}")
                return {"ok": False, "message": f"EmailJS failed: {resp.text[:200]}"}
        return {"ok": True, "message": f"Email sent to {to_email} via EmailJS.", "channel": "emailjs"}
    except Exception as e:
        logger.error(f"EmailJS exception: {e}")
        return {"ok": False, "message": str(e)}


async def send_fast2sms(phone10: str, message: str) -> Dict[str, Any]:
    """India SMS via Fast2SMS — free credits on signup; one-click, no device app."""
    if not settings.FAST2SMS_API_KEY:
        return {"ok": False, "message": "FAST2SMS_API_KEY not set."}

    # Keep SMS short
    text = message if len(message) <= 700 else message[:697] + "..."
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                "https://www.fast2sms.com/dev/bulkV2",
                headers={
                    "authorization": settings.FAST2SMS_API_KEY,
                    "Content-Type": "application/json",
                },
                json={
                    "route": "q",
                    "message": text,
                    "language": "english",
                    "flash": 0,
                    "numbers": phone10,
                },
            )
            data = resp.json() if resp.content else {}
            if resp.status_code >= 400 or not data.get("return"):
                logger.error(f"Fast2SMS error: {resp.status_code} {data}")
                return {
                    "ok": False,
                    "message": f"Fast2SMS failed: {data.get('message') or resp.text[:200]}",
                }
        return {
            "ok": True,
            "message": f"SMS sent to +91{phone10} via Fast2SMS (WhatsApp-ready inbox).",
            "channel": "fast2sms",
        }
    except Exception as e:
        logger.error(f"Fast2SMS exception: {e}")
        return {"ok": False, "message": str(e)}


async def share_receipt(
    *,
    channel: str,
    phone: Optional[str],
    email: Optional[str],
    receipt: Dict[str, Any],
) -> Dict[str, Any]:
    text = receipt.get("text") or ""
    subject = f"Donation receipt {receipt.get('inventory_id', '')} — Chillai Relay"
    extra = {
        "receipt_id": receipt.get("inventory_id", ""),
        "donor_name": receipt.get("donor_name", ""),
        "centre_name": receipt.get("centre_name", ""),
        "location_name": receipt.get("location_name", ""),
        "items": f"{receipt.get('total_accepted_quantity')}× {receipt.get('category')}",
    }

    if channel == "email":
        if not email:
            return {"ok": False, "message": "Email is required."}
        return await send_emailjs(to_email=email, subject=subject, message=text, extra=extra)

    # whatsapp_sms — prefer Fast2SMS (lands on phone; works for WhatsApp dual-SIM users)
    phone10 = _normalize_in_phone(phone or "")
    if len(phone10) != 10:
        return {"ok": False, "message": "Valid 10-digit Indian mobile required."}

    sms = await send_fast2sms(phone10, text)
    if sms.get("ok"):
        return sms

    # Jugaad fallback: EmailJS to donor email, or ops notify inbox with phone in body
    target = (email or "").strip() or (settings.RECEIPT_NOTIFY_EMAIL or "").strip()
    if target:
        body = (
            f"{text}\n\n"
            f"—\nWhatsApp/SMS target phone: +91{phone10}\n"
            f"(Direct SMS gateway unavailable: {sms.get('message')})\n"
            "Please forward this receipt on WhatsApp if needed."
        )
        mailed = await send_emailjs(
            to_email=target,
            subject=f"[WhatsApp/SMS] {subject}",
            message=body,
            extra={**extra, "phone": f"+91{phone10}"},
        )
        if mailed.get("ok"):
            return {
                "ok": True,
                "channel": "emailjs_fallback",
                "message": (
                    f"SMS API not ready — receipt emailed to {target} "
                    f"(includes phone +91{phone10} for WhatsApp forward)."
                ),
            }
        return {
            "ok": False,
            "message": f"SMS failed ({sms.get('message')}); email fallback also failed ({mailed.get('message')}).",
        }

    return {
        "ok": False,
        "message": (
            f"SMS failed: {sms.get('message')}. "
            "Add FAST2SMS_API_KEY, or set donor email / RECEIPT_NOTIFY_EMAIL for EmailJS fallback."
        ),
    }
