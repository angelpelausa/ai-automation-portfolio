"""
scripts/health_check.py — System health verification.
Checks all external service integrations before deployment.

Usage:
    python scripts/health_check.py
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)


class HealthChecker:
    """Verifies all service integrations."""

    def __init__(self):
        self.checks_passed = 0
        self.checks_total = 0

    def _status(self, name: str, result: bool, details: str = "") -> None:
        """Print a check result in tabular format."""
        status = "[PASS]" if result else "[FAIL]"
        detail_str = f" - {details}" if details else ""
        print(f"  {status:6} {name:25} {detail_str}")
        if result:
            self.checks_passed += 1
        self.checks_total += 1

    async def check_anthropic(self) -> None:
        """Verify Anthropic API connectivity."""
        try:
            import anthropic
            from config import settings

            client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
            await client.messages.create(
                model=settings.anthropic_model,
                max_tokens=10,
                messages=[{"role": "user", "content": "ping"}],
            )
            self._status("Anthropic API", True, settings.anthropic_model)
        except Exception as e:
            self._status("Anthropic API", False, str(e)[:50])

    async def check_pinecone(self) -> None:
        """Verify Pinecone vector database."""
        try:
            from vector_db.pinecone_setup import ensure_index_exists, get_index_stats

            ensure_index_exists()
            stats = get_index_stats()
            vector_count = stats.get("total_vector_count", 0)
            self._status("Pinecone Index", True, f"{vector_count} vectors stored")
        except Exception as e:
            self._status("Pinecone Index", False, str(e)[:50])

    async def check_slack(self) -> None:
        """Verify Slack bot token and workspace."""
        try:
            from slack_sdk.web.async_client import AsyncWebClient
            from config import settings

            client = AsyncWebClient(token=settings.slack_bot_token)
            auth = await client.auth_test()
            team = auth.get("team", "Unknown")
            self._status("Slack Workspace", True, f"team='{team}'")
        except Exception as e:
            self._status("Slack Workspace", False, str(e)[:50])

    async def check_jira(self) -> None:
        """Verify Jira integration (optional)."""
        try:
            from config import settings

            if not settings.jira_enabled:
                self._status("Jira Integration", True, "Not configured (optional)")
                return

            from jira import JIRA

            jira = JIRA(
                server=settings.jira_url,
                basic_auth=(settings.jira_email, settings.jira_api_token),
            )
            projects = jira.projects()
            self._status("Jira Integration", True, f"{len(projects)} projects")
        except Exception as e:
            self._status("Jira Integration", False, str(e)[:50])

    async def check_openai_embeddings(self) -> None:
        """Verify OpenAI embeddings API."""
        try:
            from vector_db.embeddings import embed_query

            vec = await embed_query("test")
            dimension = len(vec)
            self._status("OpenAI Embeddings", True, f"dimension={dimension}")
        except Exception as e:
            self._status("OpenAI Embeddings", False, str(e)[:50])

    async def run_all(self) -> int:
        """Execute all checks and return exit code."""
        print("\n" + "=" * 70)
        print("OpsBot System Health Check")
        print("=" * 70 + "\n")

        await self.check_anthropic()
        await self.check_pinecone()
        await self.check_slack()
        await self.check_jira()
        await self.check_openai_embeddings()

        print("\n" + "=" * 70)
        print(f"Results: {self.checks_passed}/{self.checks_total} checks passed")
        print("=" * 70 + "\n")

        if self.checks_passed == self.checks_total:
            print("Status: All systems operational. Ready for deployment.\n")
            return 0
        else:
            print("Status: Some checks failed. Review configuration before deployment.\n")
            return 1


async def main() -> None:
    """Main entry point."""
    checker = HealthChecker()
    exit_code = await checker.run_all()
    sys.exit(exit_code)


if __name__ == "__main__":
    asyncio.run(main())