"""
main.py — Application entry point for the Slack Ops Agent.

Startup sequence:
  1. Validate configuration
  2. Configure logging
  3. Initialize Pinecone index
  4. Initialize agent singletons
  5. Register all Slack event/action/message handlers
  6. Schedule document sync job
  7. Start Slack Bolt app in Socket Mode
"""

from __future__ import annotations

import asyncio
import os
import signal
import sys

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from slack_bolt.async_app import AsyncApp

from config import settings
from slack_handlers.action_handler import (
    handle_cancel_action,
    handle_confirm_action,
    handle_escalation_feedback,
)
from slack_handlers.event_handler import (
    handle_app_home_opened,
    handle_app_mention,
    handle_member_joined,
)
from slack_handlers.message_handler import handle_message, setup_agents
from tools.slack_tools import set_slack_client
from utils.logger import configure_logging, get_logger
from utils.security import audit_logger
from vector_db.pinecone_setup import ensure_index_exists

configure_logging()
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Slack Bolt App
# ---------------------------------------------------------------------------

app = AsyncApp(
    token=settings.slack_bot_token,
    signing_secret=settings.slack_signing_secret,
    # Ignore messages from the bot itself
    ignoring_self_events_enabled=True,
)


# ---------------------------------------------------------------------------
# Register Event Handlers
# ---------------------------------------------------------------------------

@app.event("message")
async def on_message(event, say, client):
    """Handle DMs and messages in monitored channels."""
    # Skip bot messages, message edits, and thread replies (optional)
    if event.get("bot_id") or event.get("subtype"):
        return
    # Only process in IT channel or DMs
    channel_type = event.get("channel_type", "")
    channel_id = event.get("channel", "")
    if channel_type == "im" or channel_id == settings.slack_it_channel_id:
        await handle_message(message=event, say=say, client=client)


@app.event("app_mention")
async def on_mention(event, say, client):
    """Handle @OpsBot mentions in any channel."""
    await handle_app_mention(event=event, say=say, client=client)


@app.event("member_joined_channel")
async def on_member_join(event, client):
    """Welcome new members to #ask-it."""
    await handle_member_joined(event=event, client=client)


@app.event("app_home_opened")
async def on_home_opened(event, client):
    """Render App Home tab."""
    await handle_app_home_opened(event=event, client=client)


# Interactive component handlers
@app.action("confirm_action")
async def on_confirm(ack, body, client, say):
    await handle_confirm_action(ack=ack, body=body, client=client, say=say)


@app.action("cancel_action")
async def on_cancel(ack, body, say):
    await handle_cancel_action(ack=ack, body=body, say=say)


@app.action("feedback_helpful")
@app.action("feedback_not_helpful")
async def on_feedback(ack, body, client, say):
    await handle_escalation_feedback(ack=ack, body=body, client=client, say=say)


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------

async def startup() -> None:
    """Initialize all components before accepting messages."""
    logger.info("Starting OpsBot", env=settings.app_env, model=settings.anthropic_model)

    # Validate config early
    try:
        _ = settings.slack_bot_token
    except Exception as e:
        logger.error("Configuration error", error=str(e))
        sys.exit(1)

    # Initialize Pinecone
    try:
        ensure_index_exists()
        logger.info("Pinecone index ready", index=settings.pinecone_index_name)
    except Exception as e:
        logger.error("Pinecone initialization failed", error=str(e))
        # Non-fatal: agent can still function without RAG (degraded mode)

    # Initialize agents
    setup_agents()

    # Wire Slack client into tools (needed for Slack API calls)
    set_slack_client(app.client)

    # Wire audit logger
    audit_logger.set_slack_client(app.client)

    logger.info("OpsBot initialized successfully")


def setup_scheduler() -> AsyncIOScheduler:
    """Schedule recurring jobs."""
    scheduler = AsyncIOScheduler()

    # Document sync on cron schedule
    async def run_sync():
        logger.info("Running scheduled document sync")
        try:
            from scripts.sync_documents import sync_all
            await sync_all()
        except Exception as e:
            logger.error("Scheduled doc sync failed", error=str(e))

    # Parse cron from settings (e.g., "0 2 * * *" = 2 AM daily)
    cron_parts = settings.doc_sync_cron.split()
    if len(cron_parts) == 5:
        minute, hour, day, month, day_of_week = cron_parts
        scheduler.add_job(
            run_sync,
            "cron",
            minute=minute,
            hour=hour,
            day=day,
            month=month,
            day_of_week=day_of_week,
            id="doc_sync",
        )

    # Heartbeat log every 30 minutes
    async def heartbeat():
        from vector_db.pinecone_setup import get_index_stats
        try:
            stats = get_index_stats()
            logger.info("Heartbeat", vectors=stats.get("total_vector_count", "?"))
        except Exception:
            logger.info("Heartbeat (Pinecone unavailable)")

    scheduler.add_job(heartbeat, "interval", minutes=30, id="heartbeat")

    return scheduler


async def main() -> None:
    """Application main coroutine."""
    await startup()

    scheduler = setup_scheduler()
    scheduler.start()

    # Graceful shutdown handler
    loop = asyncio.get_event_loop()

    def _shutdown(sig):
        logger.info("Shutdown signal received", signal=sig.name)
        scheduler.shutdown(wait=False)
        loop.stop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _shutdown, sig)
        except NotImplementedError:
            pass  # Windows

    # Start Slack Socket Mode connection
    handler = AsyncSocketModeHandler(app, settings.slack_app_token)
    logger.info("Connecting to Slack via Socket Mode...")
    await handler.start_async()


if __name__ == "__main__":
    asyncio.run(main())
