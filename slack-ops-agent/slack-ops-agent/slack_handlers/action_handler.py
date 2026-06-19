"""
slack_handlers/action_handler.py — Handles interactive Slack components
(button clicks, dropdowns, modals submitted by users).
"""

from __future__ import annotations

from utils.logger import get_logger

logger = get_logger(__name__)


async def handle_confirm_action(ack, body, client, say):
    """
    Handle 'Confirm' button on confirmation prompts.
    The block action value encodes: action_name|encoded_params
    """
    await ack()
    user_id = body["user"]["id"]
    action_value = body["actions"][0].get("value", "")

    logger.info("Action confirmed", user_id=user_id, action=action_value[:100])

    try:
        action_name, params_str = action_value.split("|", 1)
        import json
        params = json.loads(params_str)
    except (ValueError, json.JSONDecodeError) as e:
        await say("❌ Couldn't process that action — invalid format.")
        logger.error("Malformed action value", value=action_value, error=str(e))
        return

    # Import here to avoid circular imports
    from tools import TOOL_REGISTRY
    from utils.security import is_privileged_action, audit_logger

    if action_name not in TOOL_REGISTRY:
        await say(f"❌ Action `{action_name}` is not available.")
        return

    await say(f"⏳ Executing *{action_name}*...")

    try:
        result = await TOOL_REGISTRY[action_name](**params)

        if is_privileged_action(action_name):
            await audit_logger.log_action(
                user_id=user_id,
                action=action_name,
                target=str(params),
                result=str(result)[:200],
            )

        await say(f"✅ Done! Result: {result.get('message', str(result))}")
    except Exception as e:
        logger.error("Confirmed action failed", action=action_name, error=str(e))
        await say(f"❌ Action failed: {str(e)}\nI'll escalate this to IT.")


async def handle_cancel_action(ack, body, say):
    """Handle 'Cancel' button on confirmation prompts."""
    await ack()
    await say("🚫 Action cancelled. Let me know if there's anything else I can help with.")


async def handle_escalation_feedback(ack, body, client, say):
    """Handle thumbs up/down on bot responses (optional quality feedback)."""
    await ack()
    user_id = body["user"]["id"]
    action_id = body["actions"][0]["action_id"]
    helpful = action_id == "feedback_helpful"

    from utils.logger import get_logger
    logger.info(
        "Response feedback received",
        user_id=user_id,
        helpful=helpful,
    )

    if helpful:
        await say("👍 Glad I could help!")
    else:
        await say(
            "👎 Sorry that wasn't helpful. I've logged this to improve future responses. "
            "Would you like me to escalate this to the IT team instead?"
        )
