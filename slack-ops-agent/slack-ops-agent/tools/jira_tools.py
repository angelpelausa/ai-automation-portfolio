"""
tools/jira_tools.py — Jira API integration for ticket creation and status checks.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from config import settings
from utils.error_handler import ExternalAPIError, with_retry
from utils.logger import get_logger

logger = get_logger(__name__)


def _get_jira():
    """Return an authenticated Jira client (lazy init)."""
    if not settings.jira_enabled:
        raise RuntimeError("Jira is not configured. Set JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN.")
    from jira import JIRA
    return JIRA(
        server=settings.jira_url,
        basic_auth=(settings.jira_email, settings.jira_api_token),
    )


@with_retry(max_attempts=2)
async def create_jira_ticket(
    summary: str,
    description: str,
    priority: str = "Medium",
    assignee_id: Optional[str] = None,
    labels: Optional[List[str]] = None,
    slack_user_id: str = "",
    conversation_transcript: str = "",
) -> Dict:
    """Create a Jira issue for escalation."""
    import asyncio

    def _sync_create():
        jira = _get_jira()

        issue_dict = {
            "project": {"key": settings.jira_project_key},
            "summary": summary[:255],
            "description": description,
            "issuetype": {"name": "Task"},
            "priority": {"name": priority},
            "labels": labels or ["opsbot-escalation"],
        }

        if assignee_id or settings.jira_oncall_assignee:
            issue_dict["assignee"] = {"id": assignee_id or settings.jira_oncall_assignee}

        issue = jira.create_issue(fields=issue_dict)
        return {
            "ticket_id": issue.key,
            "url": f"{settings.jira_url}/browse/{issue.key}",
            "summary": summary,
        }

    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, _sync_create)
        logger.info("Jira ticket created", ticket_id=result["ticket_id"])
        return result
    except Exception as e:
        logger.error("Failed to create Jira ticket", error=str(e))
        raise ExternalAPIError("Jira", original=e) from e


@with_retry(max_attempts=2)
async def get_ticket_status(ticket_id: str) -> Dict:
    """Retrieve current status and details of a Jira ticket."""
    import asyncio

    def _sync_get():
        jira = _get_jira()
        issue = jira.issue(ticket_id)
        return {
            "ticket_id": ticket_id,
            "summary": issue.fields.summary,
            "status": issue.fields.status.name,
            "assignee": (
                issue.fields.assignee.displayName
                if issue.fields.assignee
                else "Unassigned"
            ),
            "priority": issue.fields.priority.name if issue.fields.priority else "None",
            "created": str(issue.fields.created)[:10],
            "updated": str(issue.fields.updated)[:10],
            "url": f"{settings.jira_url}/browse/{ticket_id}",
            "comments": [
                {
                    "author": c.author.displayName,
                    "body": c.body[:300],
                    "created": str(c.created)[:10],
                }
                for c in (issue.fields.comment.comments[-3:] if issue.fields.comment else [])
            ],
        }

    try:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _sync_get)
    except Exception as e:
        if "Issue Does Not Exist" in str(e):
            return {"error": f"Ticket {ticket_id} was not found."}
        raise ExternalAPIError("Jira", original=e) from e


@with_retry(max_attempts=2)
async def add_comment_to_ticket(ticket_id: str, comment: str) -> Dict:
    """Add a comment to an existing Jira ticket."""
    import asyncio

    def _sync_comment():
        jira = _get_jira()
        jira.add_comment(ticket_id, comment)
        return {"success": True, "ticket_id": ticket_id}

    try:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _sync_comment)
    except Exception as e:
        raise ExternalAPIError("Jira comment", original=e) from e
