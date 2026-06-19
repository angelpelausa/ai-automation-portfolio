"""
slack_handlers/event_handler.py — Handles Slack events beyond direct messages.
  - app_mention: Bot mentioned in any channel
  - member_joined_channel: Auto-welcome new members in specific channels
  - app_home_opened: Render app home tab
"""

from __future__ import annotations

from utils.logger import get_logger

logger = get_logger(__name__)


async def handle_app_mention(event, say, client):
    """
    Called when someone @mentions the bot in a channel.
    Delegates to the main message handler.
    """
    from slack_handlers.message_handler import handle_message

    # Simulate a message event from the mention
    message = {
        "user": event.get("user"),
        "channel": event.get("channel"),
        "text": event.get("text", ""),
        "ts": event.get("ts"),
    }
    await handle_message(message=message, say=say, client=client)


async def handle_member_joined(event, client):
    """
    Post a welcome message when someone joins the #ask-it channel.
    """
    from config import settings

    channel_id = event.get("channel")
    user_id = event.get("user")

    if channel_id != settings.slack_it_channel_id:
        return

    try:
        await client.chat_postMessage(
            channel=channel_id,
            text=(
                f"👋 Welcome <@{user_id}>! I'm OpsBot, your 24/7 IT assistant.\n\n"
                "I can help you with:\n"
                "• 🔑 Password resets and account access\n"
                "• 📚 Finding answers in our internal documentation\n"
                "• 📢 Creating Slack channels\n"
                "• 🎫 Checking ticket status\n\n"
                "Just type your question and I'll get on it. "
                "For urgent issues, use words like *urgent* or *critical* "
                "and I'll immediately loop in the on-call engineer."
            ),
        )
    except Exception as e:
        logger.error("Failed to send welcome message", error=str(e))


async def handle_app_home_opened(event, client):
    """Render the App Home tab with usage guide."""
    user_id = event.get("user")

    try:
        await client.views_publish(
            user_id=user_id,
            view={
                "type": "home",
                "blocks": [
                    {
                        "type": "header",
                        "text": {"type": "plain_text", "text": "🤖 OpsBot — Your IT Assistant"},
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": (
                                "*What I can do:*\n"
                                "• Answer questions using internal docs (Notion/Confluence)\n"
                                "• Reset passwords & unlock accounts\n"
                                "• Create Slack channels\n"
                                "• Check Jira ticket status\n"
                                "• Escalate complex issues to the IT team\n\n"
                                "*How to use me:*\n"
                                "Message me in <#ask-it> or DM me directly."
                            ),
                        },
                    },
                    {"type": "divider"},
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": (
                                "*For urgent issues* (outages, security incidents), "
                                "include the word *urgent*, *critical*, or *emergency* "
                                "in your message and I'll immediately page the on-call engineer."
                            ),
                        },
                    },
                ],
            },
        )
    except Exception as e:
        logger.error("Failed to render app home", error=str(e))
