"""
tools/slack_tools.py — Slack API action implementations.

Each function maps to a tool definition in prompts/function_prompts.py.
Called by the FunctionCaller when Claude decides a Slack action is needed.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional

from utils.error_handler import ExternalAPIError, with_retry
from utils.logger import get_logger

logger = get_logger(__name__)

# Injected at startup by main.py
_slack_client = None


def set_slack_client(client) -> None:
    global _slack_client
    _slack_client = client


def _require_client():
    if _slack_client is None:
        raise RuntimeError("Slack client not initialized — call set_slack_client() first")
    return _slack_client


def _sanitize_channel_name(name: str) -> str:
    """Slack channel names: lowercase, no spaces, hyphens OK, max 80 chars."""
    name = name.lower().strip()
    name = re.sub(r"[^a-z0-9\-_]", "-", name)
    name = re.sub(r"-+", "-", name)
    name = name.strip("-")
    return name[:80]


@with_retry(max_attempts=2)
async def create_slack_channel(
    channel_name: str,
    is_private: bool = False,
    topic: Optional[str] = None,
    invite_users: Optional[List[str]] = None,
) -> Dict:
    """Create a new Slack channel and optionally invite users."""
    client = _require_client()
    safe_name = _sanitize_channel_name(channel_name)

    logger.info("Creating Slack channel", name=safe_name, is_private=is_private)

    try:
        result = await client.conversations_create(
            name=safe_name,
            is_private=is_private,
        )
        channel_id = result["channel"]["id"]

        # Set topic if provided
        if topic:
            await client.conversations_setTopic(channel=channel_id, topic=topic[:250])

        # Invite users if specified
        if invite_users:
            await client.conversations_invite(channel=channel_id, users=",".join(invite_users))

        logger.info("Slack channel created", channel_id=channel_id, name=safe_name)
        return {
            "success": True,
            "channel_id": channel_id,
            "channel_name": safe_name,
            "url": f"slack://channel?id={channel_id}",
            "message": f"Channel #{safe_name} created successfully.",
        }

    except Exception as e:
        error_msg = str(e)
        if "name_taken" in error_msg:
            return {
                "success": False,
                "error": f"A channel named #{safe_name} already exists.",
                "suggestion": f"Try a different name or find the existing channel.",
            }
        logger.error("Failed to create Slack channel", error=error_msg)
        raise ExternalAPIError("Slack", original=e) from e


@with_retry(max_attempts=2)
async def invite_to_channel(channel_id: str, user_ids: List[str]) -> Dict:
    """Invite users to an existing channel."""
    client = _require_client()

    try:
        await client.conversations_invite(
            channel=channel_id,
            users=",".join(user_ids),
        )
        return {
            "success": True,
            "invited": user_ids,
            "message": f"Invited {len(user_ids)} user(s) to the channel.",
        }
    except Exception as e:
        raise ExternalAPIError("Slack invite", original=e) from e


@with_retry(max_attempts=2)
async def get_user_info(
    email: Optional[str] = None,
    user_id: Optional[str] = None,
) -> Dict:
    """Look up a Slack user by email or user ID."""
    client = _require_client()

    try:
        if email:
            result = await client.users_lookupByEmail(email=email)
            user = result["user"]
        elif user_id:
            result = await client.users_info(user=user_id)
            user = result["user"]
        else:
            return {"error": "Must provide email or user_id"}

        profile = user.get("profile", {})
        return {
            "user_id": user["id"],
            "name": profile.get("real_name", "Unknown"),
            "email": profile.get("email", ""),
            "title": profile.get("title", ""),
            "is_admin": user.get("is_admin", False),
        }
    except Exception as e:
        if "users_not_found" in str(e):
            return {"error": "User not found in this workspace."}
        raise ExternalAPIError("Slack users_info", original=e) from e


async def send_dm(user_id: str, message: str) -> Dict:
    """Send a direct message to a user."""
    client = _require_client()
    try:
        # Open DM channel
        result = await client.conversations_open(users=user_id)
        dm_channel = result["channel"]["id"]
        await client.chat_postMessage(channel=dm_channel, text=message)
        return {"success": True}
    except Exception as e:
        raise ExternalAPIError("Slack DM", original=e) from e


async def post_to_oncall_channel(message: str) -> None:
    """Post a message to the on-call channel."""
    from config import settings

    client = _require_client()
    try:
        await client.chat_postMessage(
            channel=settings.slack_oncall_channel_id,
            text=message,
        )
    except Exception as e:
        logger.error("Failed to post to on-call channel", error=str(e))
