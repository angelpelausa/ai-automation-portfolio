"""
agents/function_caller.py — Detects whether a user message requires a tool call,
executes it (with confirmation where required), and returns the result.

Uses Claude's native tool-use capability.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import anthropic

from config import settings
from prompts.function_prompts import ALL_TOOLS
from prompts.system_prompts import MAIN_SYSTEM_PROMPT
from utils.error_handler import AgentError, safe_slack_message
from utils.logger import get_logger
from utils.security import (
    audit_logger,
    is_privileged_action,
    requires_human_approval,
)

logger = get_logger(__name__)


@dataclass
class ToolCallResult:
    tool_name: str
    parameters: Dict[str, Any]
    result: Optional[Any]
    success: bool
    error: Optional[str] = None
    requires_confirmation: bool = False
    confirmation_message: Optional[str] = None


class FunctionCaller:
    """
    Orchestrates tool detection and execution using Claude's tool-use API.
    """

    def __init__(self, tool_registry: Dict[str, Any]) -> None:
        """
        Args:
            tool_registry: Mapping from tool_name → async callable.
                           Callables receive **kwargs from Claude's tool inputs.
        """
        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._registry = tool_registry

    async def process(
        self,
        message: str,
        user_id: str,
        user_name: str,
        channel_id: str,
        conversation_history: List[Dict],
        attempt_count: int = 1,
    ) -> Tuple[str, List[ToolCallResult]]:
        """
        Main entry point.

        Returns:
            (response_text, list_of_tool_results)
        """
        from datetime import datetime

        system_prompt = MAIN_SYSTEM_PROMPT.format(
            current_datetime=datetime.utcnow().isoformat(),
            user_name=user_name,
            user_id=user_id,
            channel_name=channel_id,
            attempt_count=attempt_count,
        )

        messages = conversation_history + [{"role": "user", "content": message}]
        tool_results: List[ToolCallResult] = []

        # Agentic loop: Claude may call multiple tools in sequence
        while True:
            response = await self._client.messages.create(
                model=settings.anthropic_model,
                max_tokens=2000,
                system=system_prompt,
                tools=ALL_TOOLS,  # type: ignore[arg-type]
                messages=messages,
            )

            # Collect text blocks
            text_parts = []
            tool_use_blocks = []

            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
                elif block.type == "tool_use":
                    tool_use_blocks.append(block)

            # If no tool calls, we're done
            if response.stop_reason == "end_turn" or not tool_use_blocks:
                final_text = "\n".join(text_parts)
                return final_text, tool_results

            # Append Claude's message to history
            messages.append({"role": "assistant", "content": response.content})

            # Process each tool call
            tool_result_contents = []
            for tool_block in tool_use_blocks:
                tool_name = tool_block.name
                tool_input = tool_block.input
                tool_use_id = tool_block.id

                logger.info(
                    "Tool call detected",
                    tool=tool_name,
                    user_id=user_id,
                    params=str(tool_input)[:200],
                )

                # Security: some actions must never be auto-executed
                if requires_human_approval(tool_name):
                    await audit_logger.log_permission_denied(user_id, tool_name)
                    result_content = {
                        "error": (
                            f"Action '{tool_name}' requires human approval and cannot be "
                            "performed automatically. This request will be escalated."
                        )
                    }
                    tool_results.append(ToolCallResult(
                        tool_name=tool_name,
                        parameters=tool_input,
                        result=None,
                        success=False,
                        error="Requires human approval",
                    ))

                elif tool_name not in self._registry:
                    logger.warning("Tool not found in registry", tool=tool_name)
                    result_content = {"error": f"Tool '{tool_name}' is not available."}
                    tool_results.append(ToolCallResult(
                        tool_name=tool_name,
                        parameters=tool_input,
                        result=None,
                        success=False,
                        error="Tool not found",
                    ))

                else:
                    # Execute the tool
                    try:
                        callable_tool = self._registry[tool_name]
                        result = await callable_tool(**tool_input)

                        # Audit privileged actions
                        if is_privileged_action(tool_name):
                            await audit_logger.log_action(
                                user_id=user_id,
                                action=tool_name,
                                target=str(tool_input),
                                result=str(result)[:200],
                            )

                        result_content = {"result": result}
                        tool_results.append(ToolCallResult(
                            tool_name=tool_name,
                            parameters=tool_input,
                            result=result,
                            success=True,
                        ))
                        logger.info("Tool executed successfully", tool=tool_name)

                    except Exception as e:
                        logger.error("Tool execution failed", tool=tool_name, error=str(e))
                        result_content = {"error": str(e)}
                        tool_results.append(ToolCallResult(
                            tool_name=tool_name,
                            parameters=tool_input,
                            result=None,
                            success=False,
                            error=str(e),
                        ))

                tool_result_contents.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": json.dumps(result_content),
                })

            # Feed tool results back to Claude
            messages.append({"role": "user", "content": tool_result_contents})

            # Safety: prevent infinite loops
            if len(tool_results) >= 10:
                logger.warning("Tool call limit reached", user_id=user_id)
                return (
                    "I've reached the limit of automated steps. "
                    "Let me escalate this to the IT team to complete.",
                    tool_results,
                )
