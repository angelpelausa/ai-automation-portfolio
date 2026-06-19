from tools.slack_tools import (
    create_slack_channel,
    invite_to_channel,
    get_user_info,
    send_dm,
    post_to_oncall_channel,
    set_slack_client,
)
from tools.jira_tools import create_jira_ticket, get_ticket_status, add_comment_to_ticket
from tools.auth_tools import reset_user_password, check_account_status, unlock_account
from tools.search_tools import search_knowledge_base, set_rag_agent

# Tool registry: maps tool names (matching function_prompts.py) to callables
TOOL_REGISTRY = {
    "create_slack_channel": create_slack_channel,
    "invite_to_channel": invite_to_channel,
    "get_user_info": get_user_info,
    "reset_user_password": reset_user_password,
    "check_account_status": check_account_status,
    "unlock_account": unlock_account,
    "create_jira_ticket": create_jira_ticket,
    "get_ticket_status": get_ticket_status,
    "search_knowledge_base": search_knowledge_base,
}

__all__ = [
    "TOOL_REGISTRY",
    "set_slack_client",
    "set_rag_agent",
    "create_slack_channel",
    "create_jira_ticket",
    "get_ticket_status",
    "reset_user_password",
    "search_knowledge_base",
]
