"""
tests/test_agents.py — Unit tests for the core agent components.
Run with: pytest tests/ -v
"""

from __future__ import annotations

import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


# ---------------------------------------------------------------------------
# Escalation Agent Tests
# ---------------------------------------------------------------------------

class TestEscalationAgent:
    def setup_method(self):
        from agents.escalation_agent import EscalationAgent
        self.agent = EscalationAgent()

    def test_security_keyword_triggers_auto_escalation(self):
        decision = self.agent._check_auto_escalation("We got hacked, system is compromised!")
        assert decision is not None
        assert decision.should_escalate
        assert decision.urgency == "critical"
        assert decision.is_automatic

    def test_human_request_triggers_auto_escalation(self):
        decision = self.agent._check_auto_escalation("I need to talk to a real person please")
        assert decision is not None
        assert decision.should_escalate
        assert decision.urgency == "high"

    def test_normal_message_no_auto_escalation(self):
        decision = self.agent._check_auto_escalation("How do I connect to the VPN?")
        assert decision is None

    def test_phishing_keywords_escalate(self):
        decision = self.agent._check_auto_escalation("I think I received a phishing email")
        assert decision is not None
        assert decision.should_escalate

    @pytest.mark.asyncio
    async def test_max_retries_triggers_escalation(self):
        with patch("anthropic.AsyncAnthropic") as _:
            # Patch settings
            with patch("agents.escalation_agent.settings") as mock_settings:
                mock_settings.max_retries_before_escalation = 3
                mock_settings.auto_escalate_keywords_list = []
                mock_settings.frustration_score_threshold = 0.7

                decision = await self.agent.evaluate(
                    conversation="...",
                    latest_message="still not working",
                    attempt_count=3,
                    tool_failures=0,
                )
                assert decision.should_escalate
                assert decision.is_automatic

    @pytest.mark.asyncio
    async def test_tool_failures_trigger_escalation(self):
        with patch("agents.escalation_agent.settings") as mock_settings:
            mock_settings.max_retries_before_escalation = 5
            mock_settings.auto_escalate_keywords_list = []
            mock_settings.frustration_score_threshold = 0.7

            decision = await self.agent.evaluate(
                conversation="...",
                latest_message="it failed again",
                attempt_count=1,
                tool_failures=2,
            )
            assert decision.should_escalate

    def test_build_ticket_description_contains_user_info(self):
        from agents.escalation_agent import EscalationDecision
        decision = EscalationDecision(
            should_escalate=True,
            reason="Test reason",
            frustration_score=0.8,
            urgency="high",
            suggested_summary="Test ticket",
            attempted_solutions=["Tried A", "Tried B"],
            is_automatic=False,
        )
        desc = self.agent.build_ticket_description(
            user_id="U123",
            user_name="Alice",
            conversation_transcript="User: help\nBot: trying...",
            decision=decision,
        )
        assert "U123" in desc
        assert "Alice" in desc
        assert "Tried A" in desc
        assert "Test reason" in desc


# ---------------------------------------------------------------------------
# Security Utility Tests
# ---------------------------------------------------------------------------

class TestSanitizeInput:
    def test_normal_input_passes(self):
        from utils.security import sanitize_input
        result = sanitize_input("How do I reset my password?")
        assert result == "How do I reset my password?"

    def test_truncates_long_input(self):
        from utils.security import sanitize_input, MAX_MESSAGE_LENGTH
        long_input = "a" * (MAX_MESSAGE_LENGTH + 500)
        result = sanitize_input(long_input)
        assert len(result) <= MAX_MESSAGE_LENGTH

    def test_strips_null_bytes(self):
        from utils.security import sanitize_input
        result = sanitize_input("hello\x00world")
        assert "\x00" not in result

    def test_strips_whitespace(self):
        from utils.security import sanitize_input
        result = sanitize_input("  hello world  ")
        assert result == "hello world"


class TestRateLimiter:
    def test_allows_requests_within_limit(self):
        from utils.security import InMemoryRateLimiter
        limiter = InMemoryRateLimiter(requests_per_minute=60, burst=5)
        for _ in range(5):
            assert limiter.is_allowed("user1") is True

    def test_blocks_after_burst_exceeded(self):
        from utils.security import InMemoryRateLimiter
        limiter = InMemoryRateLimiter(requests_per_minute=60, burst=3)
        for _ in range(3):
            limiter.is_allowed("user2")
        assert limiter.is_allowed("user2") is False

    def test_different_users_have_independent_buckets(self):
        from utils.security import InMemoryRateLimiter
        limiter = InMemoryRateLimiter(requests_per_minute=60, burst=2)
        # Exhaust user A
        limiter.is_allowed("userA")
        limiter.is_allowed("userA")
        limiter.is_allowed("userA")  # Over limit
        # User B should still be allowed
        assert limiter.is_allowed("userB") is True


class TestPermissionChecks:
    def test_delete_user_account_always_escalates(self):
        from utils.security import requires_human_approval
        assert requires_human_approval("delete_user_account") is True

    def test_modify_billing_always_escalates(self):
        from utils.security import requires_human_approval
        assert requires_human_approval("modify_billing") is True

    def test_reset_password_is_privileged(self):
        from utils.security import is_privileged_action
        assert is_privileged_action("reset_password") is True

    def test_search_is_not_privileged(self):
        from utils.security import is_privileged_action
        assert is_privileged_action("search_knowledge_base") is False


# ---------------------------------------------------------------------------
# Document Chunking Tests
# ---------------------------------------------------------------------------

class TestDocumentChunking:
    def test_short_text_returns_single_chunk(self):
        from vector_db.document_loader import _chunk_text
        text = "Short text that fits in one chunk."
        chunks = _chunk_text(text, chunk_size=1000)
        assert len(chunks) == 1
        assert chunks[0] == text

    def test_long_text_splits_correctly(self):
        from vector_db.document_loader import _chunk_text
        text = "\n\n".join([f"Paragraph {i}: " + "word " * 50 for i in range(20)])
        chunks = _chunk_text(text, chunk_size=500)
        assert len(chunks) > 1
        for chunk in chunks:
            assert len(chunk) <= 600  # Allow small overrun at paragraph boundaries

    def test_chunks_from_document_creates_correct_ids(self):
        from vector_db.document_loader import Document, chunks_from_document
        doc = Document(
            content="Para one.\n\nPara two.\n\nPara three.",
            title="Test Doc",
            source="notion",
        )
        chunks = chunks_from_document(doc)
        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i
            assert chunk.title == "Test Doc"
            assert chunk.source == "notion"


# ---------------------------------------------------------------------------
# Slack Tools Tests
# ---------------------------------------------------------------------------

class TestSlackChannelName:
    def test_sanitizes_spaces(self):
        from tools.slack_tools import _sanitize_channel_name
        assert _sanitize_channel_name("Project Zeta Team") == "project-zeta-team"

    def test_sanitizes_special_chars(self):
        from tools.slack_tools import _sanitize_channel_name
        assert _sanitize_channel_name("Q1 2025 @ Review!") == "q1-2025--review-"
        # Leading/trailing hyphens stripped
        result = _sanitize_channel_name("  @special!  ")
        assert not result.startswith("-")
        assert not result.endswith("-")

    def test_truncates_to_80_chars(self):
        from tools.slack_tools import _sanitize_channel_name
        long_name = "a" * 100
        assert len(_sanitize_channel_name(long_name)) <= 80

    def test_lowercases(self):
        from tools.slack_tools import _sanitize_channel_name
        assert _sanitize_channel_name("UPPERCASE") == "uppercase"
