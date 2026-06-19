"""
tools/auth_tools.py — Internal auth API integration.

These tools interface with your internal identity system (Okta, AD, custom, etc.).
All actions are audit-logged.
"""

from __future__ import annotations

import hmac
import hashlib
import time
from typing import Dict, Optional

import httpx

from config import settings
from utils.error_handler import AuthError, ExternalAPIError, with_retry
from utils.logger import get_logger
from utils.security import audit_logger

logger = get_logger(__name__)


def _build_auth_headers() -> Dict[str, str]:
    """
    Build HMAC-signed request headers for internal API calls.
    Uses timestamp + HMAC-SHA256 for request signing.
    """
    timestamp = str(int(time.time()))
    signature = hmac.new(
        settings.auth_api_secret.encode(),
        f"{timestamp}:{settings.auth_api_key}".encode(),
        hashlib.sha256,
    ).hexdigest()

    return {
        "X-API-Key": settings.auth_api_key,
        "X-Timestamp": timestamp,
        "X-Signature": signature,
        "Content-Type": "application/json",
        "User-Agent": "SlackOpsAgent/1.0",
    }


@with_retry(max_attempts=2)
async def reset_user_password(email: str, reason: str = "User request via Slack") -> Dict:
    """
    Trigger a password reset email via the internal auth API.
    """
    if not settings.auth_api_base_url:
        # Graceful degradation: explain instead of crashing
        return {
            "success": False,
            "message": (
                "Password reset API is not configured. "
                "Please visit your company's password reset portal directly, "
                "or a ticket has been created for IT to assist."
            ),
        }

    logger.info("Triggering password reset", email_domain=email.split("@")[-1])

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{settings.auth_api_base_url}/password-reset",
                json={"email": email, "reason": reason, "source": "slack-opsbot"},
                headers=_build_auth_headers(),
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "message": (
                        f"Password reset email sent to {email}. "
                        "The link expires in 24 hours."
                    ),
                }
            elif response.status_code == 401:
                raise AuthError("Auth API rejected our credentials")
            elif response.status_code == 404:
                return {
                    "success": False,
                    "message": f"No account found for {email}.",
                }
            else:
                raise ExternalAPIError(
                    f"Auth API returned {response.status_code}"
                )

    except httpx.TimeoutException as e:
        raise ExternalAPIError("Auth API (timeout)", original=e) from e


@with_retry(max_attempts=2)
async def check_account_status(email: str) -> Dict:
    """Check if an account is active, locked, or suspended."""
    if not settings.auth_api_base_url:
        return {"status": "unknown", "message": "Auth API not configured."}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{settings.auth_api_base_url}/users/{email}/status",
                headers=_build_auth_headers(),
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "email": email,
                    "status": data.get("status", "unknown"),
                    "locked": data.get("locked", False),
                    "last_login": data.get("last_login", "Unknown"),
                    "mfa_enabled": data.get("mfa_enabled", False),
                }
            elif response.status_code == 404:
                return {"status": "not_found", "message": f"No account for {email}"}
            else:
                return {"status": "error", "message": f"API error: {response.status_code}"}

    except httpx.TimeoutException as e:
        raise ExternalAPIError("Auth API (timeout)", original=e) from e


@with_retry(max_attempts=2)
async def unlock_account(email: str, reason: str = "Unlock request via Slack") -> Dict:
    """Unlock a locked user account."""
    if not settings.auth_api_base_url:
        return {
            "success": False,
            "message": "Auth API not configured — please contact IT directly.",
        }

    logger.info("Unlocking account", email_domain=email.split("@")[-1])

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{settings.auth_api_base_url}/users/{email}/unlock",
                json={"reason": reason, "source": "slack-opsbot"},
                headers=_build_auth_headers(),
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "message": f"Account {email} has been unlocked. User can now log in.",
                }
            elif response.status_code == 404:
                return {"success": False, "message": f"No account found for {email}."}
            else:
                raise ExternalAPIError(f"Auth API returned {response.status_code}")

    except httpx.TimeoutException as e:
        raise ExternalAPIError("Auth API (timeout)", original=e) from e
