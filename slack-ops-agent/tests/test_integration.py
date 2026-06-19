"""
tests/test_integration.py — Integration tests for full message pipeline.
These use mocked external services; no real API keys required.
"""

from __future__ import annotations

import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture
def mock_anthropic_response():
    """Factory for mocked Claude API responses."""
    def _make(text: str = "Here is my answer.", tool_calls: list = None):
        mock_response = MagicMock()
        mock_response.stop_reason = "end_turn"
        content = []

        if tool_calls:
            for tc in tool_calls:
                block = MagicMock()
                block.type = "tool_use"
                block.name = tc["name"]
                block.input = tc["input"]
                block.id = f"tool_{tc['name']}"
                content.append(block)
            mock_response.stop_reason = "tool_use"
        else:
            text_block = MagicMock()
            text_block.type = "text"
            text_block.text = text
            content.append(text_block)

        mock_response.content = content
        return mock_response

    return _make


@pytest.fixture
def mock_pinecone_results():
    """Mocked Pinecone search results."""
    return {
        "matches": [
            {
                "id": "doc1-chunk-0",
                "score": 0.92,
                "metadata": {
                    "text": "To set up VPN on Mac: 1. Open System Settings 2. Go to VPN 3. Click Add VPN Configuration",
                    "title": "VPN Setup Guide",
                    "source": "confluence",
                    "url": "https://yourcompany.atlassian.net/wiki/vpn-setup",
                },
            }
        ]
    }


class TestRAGAgent:
    @pytest.mark.asyncio
    async def test_rag_returns_answer_with_sources(self, mock_anthropic_response, mock_pinecone_results):
        with patch("anthropic.AsyncAnthropic") as mock_anthropic_cls, \
             patch("vector_db.embeddings.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("vector_db.pinecone_setup.get_index") as mock_get_index:

            # Setup mocks
            mock_embed.return_value = [0.1] * 1536
            mock_index = MagicMock()
            mock_index.query.return_value = mock_pinecone_results
            mock_get_index.return_value = mock_index

            mock_client = AsyncMock()
            mock_client.messages.create.return_value = mock_anthropic_response(
                "Here are the VPN setup steps for Mac: ..."
            )
            mock_anthropic_cls.return_value = mock_client

            from agents.rag_agent import RAGAgent
            agent = RAGAgent()
            agent._client = mock_client
            agent._index = mock_index

            response = await agent.answer("How do I set up VPN on Mac?")

            assert response.has_knowledge is True
            assert len(response.sources) > 0
            assert response.sources[0].title == "VPN Setup Guide"
            assert response.sources[0].score >= 0.70

    @pytest.mark.asyncio
    async def test_rag_returns_no_knowledge_when_score_too_low(self, mock_anthropic_response):
        with patch("vector_db.embeddings.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("vector_db.pinecone_setup.get_index") as mock_get_index:

            mock_embed.return_value = [0.1] * 1536
            mock_index = MagicMock()
            mock_index.query.return_value = {
                "matches": [
                    {
                        "id": "doc1-chunk-0",
                        "score": 0.40,   # Below 0.70 threshold
                        "metadata": {"text": "...", "title": "Unrelated", "source": "notion", "url": ""},
                    }
                ]
            }
            mock_get_index.return_value = mock_index

            from agents.rag_agent import RAGAgent
            agent = RAGAgent()
            agent._index = mock_index

            response = await agent.answer("Some obscure question")

            assert response.has_knowledge is False
            assert "don't have documentation" in response.answer


class TestFunctionCaller:
    @pytest.mark.asyncio
    async def test_simple_text_response_no_tools(self, mock_anthropic_response):
        """When Claude returns text with no tool calls, response is passed through."""
        mock_client = AsyncMock()
        mock_client.messages.create.return_value = mock_anthropic_response(
            "Here is the answer to your question."
        )

        from agents.function_caller import FunctionCaller
        caller = FunctionCaller(tool_registry={})
        caller._client = mock_client

        response_text, tool_results = await caller.process(
            message="What is our PTO policy?",
            user_id="U123",
            user_name="Alice",
            channel_id="C123",
            conversation_history=[],
        )

        assert "answer to your question" in response_text
        assert len(tool_results) == 0

    @pytest.mark.asyncio
    async def test_tool_call_is_executed(self, mock_anthropic_response):
        """When Claude requests a tool, the registry callable is invoked."""
        # First response: tool call
        tool_response = mock_anthropic_response(
            tool_calls=[{"name": "search_knowledge_base", "input": {"query": "VPN setup"}}]
        )
        # Second response: text after tool result
        text_response = mock_anthropic_response("Based on our docs, here's how to set up VPN...")

        mock_client = AsyncMock()
        mock_client.messages.create.side_effect = [tool_response, text_response]

        mock_search = AsyncMock(return_value={"found": True, "answer": "VPN docs content"})

        from agents.function_caller import FunctionCaller
        caller = FunctionCaller(tool_registry={"search_knowledge_base": mock_search})
        caller._client = mock_client

        response_text, tool_results = await caller.process(
            message="How do I set up VPN?",
            user_id="U123",
            user_name="Alice",
            channel_id="C123",
            conversation_history=[],
        )

        mock_search.assert_called_once_with(query="VPN setup")
        assert len(tool_results) == 1
        assert tool_results[0].success is True
        assert tool_results[0].tool_name == "search_knowledge_base"

    @pytest.mark.asyncio
    async def test_always_escalate_action_blocked(self, mock_anthropic_response):
        """Actions in ALWAYS_ESCALATE_ACTIONS are never auto-executed."""
        tool_response = mock_anthropic_response(
            tool_calls=[{"name": "delete_user_account", "input": {"email": "user@co.com"}}]
        )
        text_response = mock_anthropic_response("I've escalated this to IT.")

        mock_client = AsyncMock()
        mock_client.messages.create.side_effect = [tool_response, text_response]

        mock_delete = AsyncMock()

        from agents.function_caller import FunctionCaller
        caller = FunctionCaller(tool_registry={"delete_user_account": mock_delete})
        caller._client = mock_client

        with patch("agents.function_caller.audit_logger") as mock_audit:
            mock_audit.log_permission_denied = AsyncMock()
            _, tool_results = await caller.process(
                message="Delete user john@company.com",
                user_id="U123",
                user_name="Alice",
                channel_id="C123",
                conversation_history=[],
            )

        # The tool should NOT have been called
        mock_delete.assert_not_called()
        assert tool_results[0].success is False
        assert "human approval" in tool_results[0].error


class TestMessageHandler:
    @pytest.mark.asyncio
    async def test_rate_limited_user_gets_rejection(self):
        """Users over rate limit receive a friendly error, not an agent response."""
        from utils.security import InMemoryRateLimiter

        mock_say = AsyncMock()
        mock_client = AsyncMock()
        mock_client.users_info.return_value = {
            "user": {"profile": {"real_name": "Alice"}}
        }

        # Exhaust rate limit
        limiter = InMemoryRateLimiter(requests_per_minute=1, burst=1)
        limiter.is_allowed("U_RATE_TEST")  # Use the one token

        with patch("slack_handlers.message_handler.rate_limiter", limiter), \
             patch("slack_handlers.message_handler._function_caller", None):

            from slack_handlers.message_handler import handle_message
            await handle_message(
                message={"user": "U_RATE_TEST", "channel": "C123", "text": "hello", "ts": "1"},
                say=mock_say,
                client=mock_client,
            )

        # Should get rate limit message
        mock_say.assert_called_once()
        assert "too quickly" in mock_say.call_args[0][0].lower() or \
               "wait" in mock_say.call_args[0][0].lower()

    @pytest.mark.asyncio
    async def test_critical_security_message_auto_escalates(self):
        """Security keywords cause immediate escalation without LLM processing."""
        mock_say = AsyncMock()
        mock_client = AsyncMock()
        mock_client.users_info.return_value = {
            "user": {"profile": {"real_name": "Alice"}}
        }

        with patch("slack_handlers.message_handler.rate_limiter") as mock_limiter, \
             patch("slack_handlers.message_handler._function_caller") as mock_caller, \
             patch("slack_handlers.message_handler._escalation_agent") as mock_esc_agent, \
             patch("slack_handlers.message_handler._handle_escalation", new_callable=AsyncMock) as mock_handle_esc:

            mock_limiter.is_allowed.return_value = True

            from agents.escalation_agent import EscalationDecision
            critical_decision = EscalationDecision(
                should_escalate=True,
                reason="Security keyword: hacked",
                frustration_score=1.0,
                urgency="critical",
                suggested_summary="[SECURITY] Possible breach",
                attempted_solutions=[],
                is_automatic=True,
            )
            mock_esc_agent._check_auto_escalation.return_value = critical_decision

            from slack_handlers.message_handler import handle_message
            await handle_message(
                message={"user": "U123", "channel": "C123", "text": "We got hacked!", "ts": "1"},
                say=mock_say,
                client=mock_client,
            )

        # Escalation should have been called, NOT the function caller
        mock_handle_esc.assert_called_once()
        mock_caller.process.assert_not_called()
