"""
slack_handlers/message_handler.py — Core message processing pipeline.

Flow for every incoming message:
  1. Security: rate limit check + input sanitization
  2. Auto-escalation: check for security keywords / explicit human requests
  3. RAG search: look up relevant documentation
  4. Function calling: detect and execute tool calls
  5. Escalation evaluation: decide if issue needs a human
  6. Response: post answer + sources to Slack
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List, Optional

from agents.escalation_agent import EscalationAgent
from agents.function_caller import FunctionCaller
from agents.rag_agent import RAGAgent
from config import settings
from tools import TOOL_REGISTRY, set_rag_agent
from tools.jira_tools import create_jira_ticket
from tools.slack_tools import post_to_oncall_channel, send_dm
from utils.error_handler import safe_slack_message
from utils.logger import get_logger
from utils.security import audit_logger, rate_limiter, sanitize_input

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Conversation Memory
# ---------------------------------------------------------------------------

_conversation_history: Dict[str, List[Dict]] = defaultdict(list)
_attempt_counts: Dict[str, int] = defaultdict(int)
MAX_HISTORY_MESSAGES = 20


def _get_history(user_id: str) -> List[Dict]:
    return _conversation_history[user_id][-MAX_HISTORY_MESSAGES:]


def _append_history(user_id: str, role: str, content: str) -> None:
    _conversation_history[user_id].append({"role": role, "content": content})
    if len(_conversation_history[user_id]) > MAX_HISTORY_MESSAGES * 2:
        _conversation_history[user_id] = _conversation_history[user_id][-MAX_HISTORY_MESSAGES:]


def _build_transcript(user_id: str) -> str:
    """Format conversation history as a plain-text transcript."""
    history = _get_history(user_id)
    lines = []
    for msg in history:
        role = "User" if msg["role"] == "user" else "Bot"
        content = msg["content"] if isinstance(msg["content"], str) else str(msg["content"])
        lines.append(f"{role}: {content[:500]}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Escalation Handler
# ---------------------------------------------------------------------------

async def _handle_escalation(
    say,
    client,
    user_id: str,
    user_name: str,
    channel_id: str,
    reason: str,
    urgency: str,
    summary: str,
    transcript: str,
    escalation_agent: EscalationAgent,
    decision,
) -> None:
    """Create a ticket and notify on-call."""
    description = escalation_agent.build_ticket_description(
        user_id=user_id,
        user_name=user_name,
        conversation_transcript=transcript,
        decision=decision,
    )

    ticket_result = {"ticket_id": "PENDING", "url": "#"}
    try:
        ticket_result = await create_jira_ticket(
            summary=summary[:255],
            description=description,
            priority={"low": "Low", "medium": "Medium", "high": "High", "critical": "Highest"}.get(
                urgency, "Medium"
            ),
            labels=["opsbot-escalation", f"urgency-{urgency}"],
            slack_user_id=user_id,
            conversation_transcript=transcript,
        )
    except Exception as e:
        logger.error("Failed to create escalation ticket", error=str(e))

    ticket_id = ticket_result.get("ticket_id", "N/A")
    ticket_url = ticket_result.get("url", "")

    sla_map = {
        "critical": "30 minutes",
        "high": "2 hours",
        "medium": "4 hours",
        "low": "1 business day",
    }
    sla = sla_map.get(urgency, "4 hours")

    user_message = (
        f"I have escalated this to our IT team. Here is a summary:\n\n"
        f"- Ticket: <{ticket_url}|{ticket_id}>\n"
        f"- On-call engineer notified\n"
        f"- Full conversation included\n\n"
        f"Expected response time: {sla}\n\n"
        f"Reason: {reason}"
    )
    await say(user_message)

    try:
        oncall_msg = (
            f"ESCALATION | Urgency: {urgency.upper()}\n"
            f"User: <@{user_id}>\n"
            f"Ticket: <{ticket_url}|{ticket_id}>\n"
            f"Reason: {reason}\n"
            f"Summary: {summary}"
        )
        await post_to_oncall_channel(oncall_msg)
    except Exception as e:
        logger.error("Failed to notify on-call channel", error=str(e))

    await audit_logger.log_escalation(
        user_id=user_id,
        reason=reason,
        ticket_id=ticket_id,
    )

    _attempt_counts[user_id] = 0


# ---------------------------------------------------------------------------
# Main Message Handler
# ---------------------------------------------------------------------------

_rag_agent: Optional[RAGAgent] = None
_function_caller: Optional[FunctionCaller] = None
_escalation_agent: Optional[EscalationAgent] = None


def setup_agents() -> None:
    """Initialize all agent singletons. Called once at startup."""
    global _rag_agent, _function_caller, _escalation_agent

    _rag_agent = RAGAgent()
    _function_caller = FunctionCaller(tool_registry=TOOL_REGISTRY)
    _escalation_agent = EscalationAgent()

    set_rag_agent(_rag_agent)

    logger.info("All agents initialized")


async def handle_message(
    message: dict,
    say,
    client,
) -> None:
    """
    Process an incoming Slack message end-to-end.
    """
    user_id = message.get("user", "unknown")
    channel_id = message.get("channel", "")
    text = message.get("text", "").strip()

    if not text:
        return

    # 1. Rate Limiting
    if not rate_limiter.is_allowed(user_id):
        await say("You are sending messages too quickly. Please wait a moment and try again.")
        return

    # 2. Sanitize Input
    try:
        text = sanitize_input(text, user_id=user_id)
    except ValueError as e:
        await say(f"I couldn't process that message: {e}")
        return

    # 3. Get User Info
    try:
        user_info = await client.users_info(user=user_id)
        profile = user_info["user"]["profile"]
        user_name = profile.get("real_name", profile.get("display_name", user_id))
    except Exception:
        user_name = user_id

    logger.info(
        "Message received",
        user_id=user_id,
        channel_id=channel_id,
        text_length=len(text),
    )

    # 4. Auto-escalation check
    _attempt_counts[user_id] += 1
    attempt_count = _attempt_counts[user_id]

    if _escalation_agent:
        quick_check = _escalation_agent._check_auto_escalation(text)
        if quick_check and quick_check.should_escalate and quick_check.urgency == "critical":
            logger.warning(
                "Auto-escalating critical issue",
                user_id=user_id,
                reason=quick_check.reason,
            )
            await _handle_escalation(
                say=say,
                client=client,
                user_id=user_id,
                user_name=user_name,
                channel_id=channel_id,
                reason=quick_check.reason,
                urgency=quick_check.urgency,
                summary=quick_check.suggested_summary,
                transcript=text,
                escalation_agent=_escalation_agent,
                decision=quick_check,
            )
            return

    # 5. Typing indicator
    try:
        await client.reactions_add(
            channel=channel_id,
            timestamp=message.get("ts", ""),
            name="thinking_face",
        )
    except Exception:
        pass

    response_text = ""
    tool_failures = 0

    try:
        # 6. RAG Search - retrieve relevant documentation
        rag_context = ""
        rag_sources_text = ""

        if _rag_agent:
            try:
                rag_response = await _rag_agent.answer(
                    question=text,
                    top_k=8,
                    min_score=0.55,
                )

                if rag_response.has_knowledge:
                    rag_context = _rag_agent._build_context(rag_response.sources)
                    rag_sources_text = _rag_agent.format_sources_for_slack(rag_response.sources)
                    logger.info(
                        "RAG results found",
                        count=len(rag_response.sources),
                        top_score=rag_response.sources[0].score if rag_response.sources else 0,
                    )
                else:
                    logger.info("No relevant RAG results found for query")
            except Exception as e:
                logger.error("RAG search failed", error=str(e))

        # 7. Process with Function Caller
        if _function_caller:
            history = _get_history(user_id)

            enhanced_message = text
            if rag_context:
                enhanced_message = (
                    f"<knowledge_base>\n{rag_context}\n</knowledge_base>\n\n"
                    f"User question: {text}"
                )

            response_text, tool_results = await _function_caller.process(
                message=enhanced_message,
                user_id=user_id,
                user_name=user_name,
                channel_id=channel_id,
                conversation_history=history,
                attempt_count=attempt_count,
            )
            tool_failures = sum(1 for r in tool_results if not r.success)

            # Only append sources if Claude didn't already cite them
            if rag_sources_text and response_text:
                if "Source:" not in response_text and "Sources:" not in response_text:
                    response_text += rag_sources_text
        else:
            response_text = "I'm not fully initialized yet. Please try again in a moment."

        # 8. Update conversation history
        _append_history(user_id, "user", text)
        _append_history(user_id, "assistant", response_text)

        # 9. Escalation evaluation
        if _escalation_agent:
            transcript = _build_transcript(user_id)
            decision = await _escalation_agent.evaluate(
                conversation=transcript,
                latest_message=text,
                attempt_count=attempt_count,
                tool_failures=tool_failures,
            )

            if decision.should_escalate:
                await _handle_escalation(
                    say=say,
                    client=client,
                    user_id=user_id,
                    user_name=user_name,
                    channel_id=channel_id,
                    reason=decision.reason,
                    urgency=decision.urgency,
                    summary=decision.suggested_summary,
                    transcript=transcript,
                    escalation_agent=_escalation_agent,
                    decision=decision,
                )
                if response_text and not decision.urgency == "critical":
                    await say(response_text)
                return

        # 10. Send response
        if response_text:
            if len(response_text) > 2900:
                chunks = [response_text[i:i+2900] for i in range(0, len(response_text), 2900)]
                for chunk in chunks:
                    await say(chunk)
            else:
                await say(response_text)

            _attempt_counts[user_id] = 0

    except Exception as e:
        logger.error(
            "Unhandled error processing message",
            user_id=user_id,
            error=str(e),
        )
        error_msg = safe_slack_message(e)
        await say(error_msg)

    finally:
        try:
            await client.reactions_remove(
                channel=channel_id,
                timestamp=message.get("ts", ""),
                name="thinking_face",
            )
        except Exception:
            pass