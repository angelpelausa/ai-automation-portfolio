"""
agents/escalation_agent.py — Determines when to escalate to a human and creates tickets.

Escalation triggers:
  1. Automatic keyword detection (outage, breach, critical, etc.)
  2. User frustration score above threshold
  3. Max retry count reached
  4. Tool failure
  5. User explicitly requests a human
  6. Actions in ALWAYS_ESCALATE_ACTIONS set
  7. Questions Claude genuinely cannot answer after RAG search

Human-in-the-Loop design:
  - Simple, resolvable issues: handled automatically
  - Ambiguous issues after 3 attempts: creates ticket + notifies on-call
  - Security/critical issues: immediately creates ticket + pages on-call
  - Certain action types: always escalate, never auto-execute
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import List, Optional

import anthropic

from config import settings
from prompts.system_prompts import ESCALATION_DECISION_PROMPT
from utils.error_handler import with_retry
from utils.logger import get_logger
from utils.security import audit_logger

logger = get_logger(__name__)


@dataclass
class EscalationDecision:
    should_escalate: bool
    reason: str
    frustration_score: float
    urgency: str          # low / medium / high / critical
    suggested_summary: str
    attempted_solutions: List[str]
    is_automatic: bool    # True = triggered by keyword/rule, not LLM judgment


# Regexes for automatic (rule-based) escalation — no LLM needed
_SECURITY_PATTERNS = re.compile(
    r"\b(breach|hacked|ransomware|phishing|malware|compromised|"
    r"data.?leak|unauthorized.?access|suspicious.?activity)\b",
    re.IGNORECASE,
)

_EXPLICIT_HUMAN_PATTERNS = re.compile(
    r"\b(talk to (a |an )?(human|person|agent|someone)|"
    r"speak (with|to) (a |an )?(human|person|agent)|"
    r"escalate|real person|actual person)\b",
    re.IGNORECASE,
)


class EscalationAgent:
    """Evaluates conversations and creates escalation tickets."""

    def __init__(self) -> None:
        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    def _check_auto_escalation(self, message: str) -> Optional[EscalationDecision]:
        """
        Rule-based checks that don't require LLM inference.
        Returns a decision if any rule fires, otherwise None.
        """
        msg_lower = message.lower()

        # Security incident keywords
        if _SECURITY_PATTERNS.search(message):
            return EscalationDecision(
                should_escalate=True,
                reason="Potential security incident detected in message",
                frustration_score=1.0,
                urgency="critical",
                suggested_summary="[SECURITY] Possible security incident reported by user",
                attempted_solutions=[],
                is_automatic=True,
            )

        # Explicit human request
        if _EXPLICIT_HUMAN_PATTERNS.search(message):
            return EscalationDecision(
                should_escalate=True,
                reason="User explicitly requested a human agent",
                frustration_score=0.8,
                urgency="high",
                suggested_summary="User requested human assistance",
                attempted_solutions=[],
                is_automatic=True,
            )

        # Auto-escalate keywords from config
        for kw in settings.auto_escalate_keywords_list:
            if kw in msg_lower:
                return EscalationDecision(
                    should_escalate=True,
                    reason=f"Auto-escalation keyword detected: '{kw}'",
                    frustration_score=0.9,
                    urgency="high",
                    suggested_summary=f"[{kw.upper()}] Issue requiring immediate attention",
                    attempted_solutions=[],
                    is_automatic=True,
                )

        return None

    @with_retry(max_attempts=2)
    async def evaluate(
        self,
        conversation: str,
        latest_message: str,
        attempt_count: int,
        tool_failures: int = 0,
    ) -> EscalationDecision:
        """
        Evaluate whether to escalate.

        Args:
            conversation: Full conversation transcript (formatted as text)
            latest_message: The user's most recent message
            attempt_count: How many times we've tried to help
            tool_failures: Number of tool execution failures

        Returns:
            EscalationDecision
        """
        # 1. Rule-based auto-escalation (fast, no LLM cost)
        auto = self._check_auto_escalation(latest_message)
        if auto:
            return auto

        # 2. Hard thresholds
        if attempt_count >= settings.max_retries_before_escalation:
            return EscalationDecision(
                should_escalate=True,
                reason=f"Max attempts reached ({attempt_count})",
                frustration_score=0.75,
                urgency="medium",
                suggested_summary="Issue unresolved after multiple automated attempts",
                attempted_solutions=[],
                is_automatic=True,
            )

        if tool_failures >= 2:
            return EscalationDecision(
                should_escalate=True,
                reason=f"Multiple tool failures ({tool_failures})",
                frustration_score=0.6,
                urgency="medium",
                suggested_summary="Automated tools failed — manual intervention required",
                attempted_solutions=[],
                is_automatic=True,
            )

        # 3. LLM-based judgment for nuanced cases
        prompt = ESCALATION_DECISION_PROMPT.format(
            conversation=conversation,
            latest_message=latest_message,
            attempt_count=attempt_count,
        )

        response = await self._client.messages.create(
            model=settings.anthropic_model,
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text.strip()

        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        try:
            data = json.loads(raw)
            return EscalationDecision(
                should_escalate=data.get("should_escalate", False),
                reason=data.get("reason", "LLM determined escalation"),
                frustration_score=float(data.get("frustration_score", 0.0)),
                urgency=data.get("urgency", "low"),
                suggested_summary=data.get("suggested_ticket_summary", "User support request"),
                attempted_solutions=data.get("attempted_solutions", []),
                is_automatic=False,
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.error("Failed to parse escalation decision", error=str(e), raw=raw[:200])
            # Default: don't escalate on parse error (avoid false positives)
            return EscalationDecision(
                should_escalate=False,
                reason="Parse error in escalation evaluation",
                frustration_score=0.0,
                urgency="low",
                suggested_summary="",
                attempted_solutions=[],
                is_automatic=False,
            )

    def build_ticket_description(
        self,
        user_id: str,
        user_name: str,
        conversation_transcript: str,
        decision: EscalationDecision,
    ) -> str:
        """Build the full Jira/Zendesk ticket description."""
        solutions_text = (
            "\n".join(f"- {s}" for s in decision.attempted_solutions)
            if decision.attempted_solutions
            else "None recorded"
        )
        return f"""*Escalation from OpsBot — Slack User: {user_name} (<@{user_id}>)*

*Reason for escalation:* {decision.reason}
*Urgency:* {decision.urgency}
*Frustration score:* {decision.frustration_score:.0%}
*Escalation type:* {"Automatic rule" if decision.is_automatic else "AI judgment"}

---
*Solutions Attempted:*
{solutions_text}

---
*Conversation Transcript:*
{conversation_transcript}
"""
