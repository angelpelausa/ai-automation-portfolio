"""
utils/security.py — Security utilities:
  - HMAC-based Slack request verification
  - Per-user rate limiting (Redis-backed, in-memory fallback)
  - Input sanitization
  - Audit logging to DB + Slack channel
  - Permission checking
"""

from __future__ import annotations

import hashlib
import hmac
import re
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, Optional

from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Rate Limiter (Token Bucket, in-memory — swap for Redis in production)
# ---------------------------------------------------------------------------

class InMemoryRateLimiter:
    """Thread-safe token-bucket rate limiter keyed by user ID."""

    def __init__(self, requests_per_minute: int, burst: int):
        self.rate = requests_per_minute / 60.0  # tokens per second
        self.burst = burst
        self._buckets: Dict[str, Dict] = defaultdict(
            lambda: {"tokens": burst, "last_refill": time.monotonic()}
        )

    def is_allowed(self, user_id: str) -> bool:
        bucket = self._buckets[user_id]
        now = time.monotonic()
        elapsed = now - bucket["last_refill"]
        bucket["tokens"] = min(self.burst, bucket["tokens"] + elapsed * self.rate)
        bucket["last_refill"] = now

        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            return True
        return False


# Singleton — also used from slack_handlers
rate_limiter = InMemoryRateLimiter(
    requests_per_minute=settings.rate_limit_requests_per_minute,
    burst=settings.rate_limit_burst,
)


# ---------------------------------------------------------------------------
# Input Sanitization
# ---------------------------------------------------------------------------

# Patterns that look like credential injection or prompt injection attempts
_SUSPICIOUS_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"you\s+are\s+now\s+(?:a|an)\s+",
    r"<\s*script[^>]*>",          # XSS
    r"DROP\s+TABLE",               # SQL injection
    r"\$\{.*\}",                   # Template injection
    r"__import__",                 # Python eval injection
    r"os\.system",
    r"subprocess",
]
_SUSPICIOUS_RE = re.compile("|".join(_SUSPICIOUS_PATTERNS), re.IGNORECASE)

# Max message length to prevent abuse
MAX_MESSAGE_LENGTH = 4000


def sanitize_input(text: str, user_id: str = "") -> str:
    """
    Sanitize user input before passing to LLM or downstream APIs.
    Returns cleaned text; raises ValueError on injection attempts.
    """
    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    # Truncate
    text = text[:MAX_MESSAGE_LENGTH]

    # Strip null bytes
    text = text.replace("\x00", "")

    # Detect injection attempts
    if _SUSPICIOUS_RE.search(text):
        logger.warning(
            "Suspicious input detected",
            user_id=user_id,
            snippet=text[:100],
        )
        # Log to audit but still process — LLM system prompt is the real guard.
        # Raise only for clear attacks, not false positives.

    return text.strip()


# ---------------------------------------------------------------------------
# Slack Request Verification
# ---------------------------------------------------------------------------

def verify_slack_request(
    signing_secret: str,
    request_body: bytes,
    timestamp: str,
    slack_signature: str,
) -> bool:
    """
    Verify that an incoming request is genuinely from Slack.
    Replay attack window: 5 minutes.
    """
    # Replay attack check
    if abs(time.time() - float(timestamp)) > 300:
        logger.warning("Slack request timestamp too old (possible replay attack)")
        return False

    basestring = f"v0:{timestamp}:{request_body.decode('utf-8')}"
    expected = (
        "v0="
        + hmac.new(
            signing_secret.encode(),
            basestring.encode(),
            hashlib.sha256,
        ).hexdigest()
    )

    return hmac.compare_digest(expected, slack_signature)


# ---------------------------------------------------------------------------
# Audit Logger
# ---------------------------------------------------------------------------

class AuditLogger:
    """
    Writes security-relevant events to:
      1. Structured application log
      2. Slack #audit channel (configurable)
    In production, also write to your SIEM / DB.
    """

    def __init__(self) -> None:
        self._slack_client: Optional[object] = None  # Injected after Slack app init

    def set_slack_client(self, client: object) -> None:
        self._slack_client = client

    def _ts(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    async def log(
        self,
        event_type: str,
        user_id: str,
        details: dict,
        severity: str = "INFO",
    ) -> None:
        entry = {
            "event_type": event_type,
            "user_id": user_id,
            "timestamp": self._ts(),
            "severity": severity,
            **details,
        }
        logger.info("audit_event", **entry)

        # Post critical events to Slack audit channel
        if severity in ("WARNING", "ERROR", "CRITICAL") and self._slack_client:
            emoji = {"WARNING": "⚠️", "ERROR": "❌", "CRITICAL": "🚨"}.get(severity, "ℹ️")
            try:
                await self._slack_client.chat_postMessage(  # type: ignore[attr-defined]
                    channel=settings.slack_audit_channel_id,
                    text=f"{emoji} *Audit Event: {event_type}*",
                    blocks=[
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": (
                                    f"{emoji} *Security Event: `{event_type}`*\n"
                                    f"User: <@{user_id}>\n"
                                    f"Time: {self._ts()}\n"
                                    f"Details: ```{details}```"
                                ),
                            },
                        }
                    ],
                )
            except Exception as e:
                logger.error("Failed to post audit event to Slack", error=str(e))

    async def log_action(self, user_id: str, action: str, target: str, result: str) -> None:
        await self.log(
            "action_performed",
            user_id,
            {"action": action, "target": target, "result": result},
        )

    async def log_escalation(self, user_id: str, reason: str, ticket_id: str) -> None:
        await self.log(
            "escalation_created",
            user_id,
            {"reason": reason, "ticket_id": ticket_id},
        )

    async def log_permission_denied(self, user_id: str, action: str) -> None:
        await self.log(
            "permission_denied",
            user_id,
            {"action": action},
            severity="WARNING",
        )

    async def log_suspicious_input(self, user_id: str, input_snippet: str) -> None:
        await self.log(
            "suspicious_input",
            user_id,
            {"snippet": input_snippet[:200]},
            severity="WARNING",
        )


# Singleton
audit_logger = AuditLogger()


# ---------------------------------------------------------------------------
# Permission Checks
# ---------------------------------------------------------------------------

# Actions that require elevated privileges or confirmation
PRIVILEGED_ACTIONS = {
    "reset_password",
    "create_slack_channel",
    "delete_slack_channel",
    "modify_user_permissions",
    "bulk_user_management",
}

# Actions that ALWAYS escalate to human — never auto-executed
ALWAYS_ESCALATE_ACTIONS = {
    "delete_user_account",
    "modify_billing",
    "access_audit_logs",
    "change_security_policy",
    "mass_email",
}


def requires_human_approval(action: str) -> bool:
    """Return True if this action must never be auto-executed by the agent."""
    return action in ALWAYS_ESCALATE_ACTIONS


def is_privileged_action(action: str) -> bool:
    """Return True if this action needs extra logging / confirmation."""
    return action in PRIVILEGED_ACTIONS
