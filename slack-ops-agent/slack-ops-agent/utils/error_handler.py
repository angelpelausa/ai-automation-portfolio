"""
utils/error_handler.py — Centralized error handling, retry logic, and user-facing error messages.
"""

from __future__ import annotations

import functools
import traceback
from enum import Enum
from typing import Any, Callable, Optional, TypeVar

from tenacity import (
    AsyncRetrying,
    RetryError,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from utils.logger import get_logger

logger = get_logger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


class ErrorCategory(str, Enum):
    RATE_LIMITED = "rate_limited"
    AUTH_FAILED = "auth_failed"
    NOT_FOUND = "not_found"
    EXTERNAL_API = "external_api"
    INTERNAL = "internal"
    VALIDATION = "validation"
    PERMISSION_DENIED = "permission_denied"


# Human-readable messages shown in Slack
USER_FACING_MESSAGES = {
    ErrorCategory.RATE_LIMITED: (
        "⏳ I'm handling a lot of requests right now. Please try again in a minute."
    ),
    ErrorCategory.AUTH_FAILED: (
        "🔒 I couldn't authenticate with the required system. "
        "This has been logged and IT will look into it."
    ),
    ErrorCategory.NOT_FOUND: (
        "🔍 I couldn't find what you're looking for in our knowledge base. "
        "Try rephrasing, or I can escalate this to the IT team."
    ),
    ErrorCategory.EXTERNAL_API: (
        "⚠️ A connected service is temporarily unavailable. "
        "I've noted the issue — please try again shortly or I can escalate."
    ),
    ErrorCategory.INTERNAL: (
        "❌ Something went wrong on my end. This has been logged automatically. "
        "An IT team member will follow up."
    ),
    ErrorCategory.VALIDATION: (
        "📋 I couldn't process that request — the input didn't match what I expected. "
        "Could you rephrase or provide more detail?"
    ),
    ErrorCategory.PERMISSION_DENIED: (
        "🚫 You don't have permission to perform that action. "
        "If you think this is a mistake, I can create a ticket to review your access."
    ),
}


class AgentError(Exception):
    """Base error for all agent errors. Always carries a category for user messaging."""

    def __init__(
        self,
        message: str,
        category: ErrorCategory = ErrorCategory.INTERNAL,
        original: Optional[Exception] = None,
        should_escalate: bool = False,
    ):
        super().__init__(message)
        self.category = category
        self.original = original
        self.should_escalate = should_escalate

    def user_message(self) -> str:
        return USER_FACING_MESSAGES.get(self.category, USER_FACING_MESSAGES[ErrorCategory.INTERNAL])


class RateLimitError(AgentError):
    def __init__(self, msg: str = "Rate limit exceeded"):
        super().__init__(msg, ErrorCategory.RATE_LIMITED)


class AuthError(AgentError):
    def __init__(self, msg: str = "Authentication failed", original: Optional[Exception] = None):
        super().__init__(msg, ErrorCategory.AUTH_FAILED, original, should_escalate=True)


class PermissionError(AgentError):
    def __init__(self, msg: str = "Permission denied"):
        super().__init__(msg, ErrorCategory.PERMISSION_DENIED)


class ExternalAPIError(AgentError):
    def __init__(self, service: str, original: Optional[Exception] = None):
        super().__init__(
            f"External API error: {service}",
            ErrorCategory.EXTERNAL_API,
            original,
            should_escalate=True,
        )


def with_retry(
    max_attempts: int = 3,
    wait_multiplier: float = 1.0,
    wait_max: float = 10.0,
    reraise_types: tuple = (AgentError,),
):
    """Decorator: retry async functions with exponential backoff."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                async for attempt in AsyncRetrying(
                    stop=stop_after_attempt(max_attempts),
                    wait=wait_exponential(multiplier=wait_multiplier, max=wait_max),
                    retry=retry_if_exception_type(Exception),
                    reraise=False,
                ):
                    with attempt:
                        return await func(*args, **kwargs)
            except RetryError as e:
                logger.error(
                    "Max retries exceeded",
                    function=func.__name__,
                    attempts=max_attempts,
                )
                raise ExternalAPIError(func.__name__, original=e) from e
            except reraise_types:
                raise
            except Exception as e:
                logger.error(
                    "Unexpected error in retried function",
                    function=func.__name__,
                    error=str(e),
                    traceback=traceback.format_exc(),
                )
                raise AgentError(str(e), original=e) from e

        return wrapper  # type: ignore[return-value]

    return decorator


def safe_slack_message(error: Exception) -> str:
    """Convert any exception to a safe, user-facing Slack message."""
    if isinstance(error, AgentError):
        return error.user_message()
    logger.error("Unhandled exception", error=str(error), traceback=traceback.format_exc())
    return USER_FACING_MESSAGES[ErrorCategory.INTERNAL]
