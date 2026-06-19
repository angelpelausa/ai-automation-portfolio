"""
prompts/function_prompts.py — Anthropic tool definitions for Claude function calling.

These are the tool schemas passed to the Anthropic API. Each tool maps to
a concrete implementation in the tools/ directory.
"""

from typing import Any, Dict, List

# ---------------------------------------------------------------------------
# Tool Definitions (passed as `tools` to Anthropic API)
# ---------------------------------------------------------------------------

SLACK_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "create_slack_channel",
        "description": (
            "Creates a new Slack channel. Use when a user explicitly asks to create "
            "a channel for a team, project, or purpose. Always confirm before executing."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "channel_name": {
                    "type": "string",
                    "description": "Channel name (lowercase, hyphens only, max 80 chars)",
                },
                "is_private": {
                    "type": "boolean",
                    "description": "Whether the channel should be private",
                    "default": False,
                },
                "topic": {
                    "type": "string",
                    "description": "Optional channel topic/description",
                },
                "invite_users": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of Slack user IDs to invite immediately",
                },
            },
            "required": ["channel_name"],
        },
    },
    {
        "name": "invite_to_channel",
        "description": "Invites one or more users to an existing Slack channel.",
        "input_schema": {
            "type": "object",
            "properties": {
                "channel_id": {"type": "string", "description": "Slack channel ID"},
                "user_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Slack user IDs to invite",
                },
            },
            "required": ["channel_id", "user_ids"],
        },
    },
    {
        "name": "get_user_info",
        "description": "Retrieves profile information about a Slack user by email or user ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"type": "string"},
                "user_id": {"type": "string"},
            },
        },
    },
]

AUTH_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "reset_user_password",
        "description": (
            "Triggers a password reset email for a user. Use when user reports being "
            "locked out or has forgotten their password. Requires user's email address."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "The email address of the account to reset",
                },
                "reason": {
                    "type": "string",
                    "description": "Brief reason for the reset (for audit log)",
                },
            },
            "required": ["email"],
        },
    },
    {
        "name": "check_account_status",
        "description": "Checks if a user account is active, locked, or suspended.",
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"type": "string"},
            },
            "required": ["email"],
        },
    },
    {
        "name": "unlock_account",
        "description": "Unlocks a temporarily locked user account (e.g., after too many failed logins).",
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {"type": "string"},
                "reason": {"type": "string"},
            },
            "required": ["email"],
        },
    },
]

JIRA_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "get_ticket_status",
        "description": "Retrieves the current status, assignee, and comments of a Jira ticket.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {
                    "type": "string",
                    "description": "Jira ticket ID, e.g. IT-1234",
                },
            },
            "required": ["ticket_id"],
        },
    },
    {
        "name": "create_jira_ticket",
        "description": (
            "Creates a Jira support ticket. Use for escalations, complex issues, "
            "or when the user explicitly requests it."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "description": "One-line ticket summary"},
                "description": {"type": "string", "description": "Full issue description"},
                "priority": {
                    "type": "string",
                    "enum": ["Lowest", "Low", "Medium", "High", "Highest"],
                    "default": "Medium",
                },
                "assignee_id": {"type": "string", "description": "Jira user ID to assign to"},
                "labels": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Labels like ['escalation', 'it-support']",
                },
                "slack_user_id": {"type": "string"},
                "conversation_transcript": {"type": "string"},
            },
            "required": ["summary", "description"],
        },
    },
]

SEARCH_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "search_knowledge_base",
        "description": (
            "Searches the company knowledge base (Notion, Confluence, Google Drive) "
            "for documentation relevant to the query. Always try this before answering "
            "IT or HR questions from memory."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language search query",
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 10,
                },
            },
            "required": ["query"],
        },
    },
]

# All tools combined — passed to Claude
ALL_TOOLS: List[Dict[str, Any]] = (
    SEARCH_TOOLS + SLACK_TOOLS + AUTH_TOOLS + JIRA_TOOLS
)
