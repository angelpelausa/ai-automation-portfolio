"""
config.py — Centralized, validated configuration using Pydantic Settings.
All settings are loaded from environment variables / .env file.
Fails fast on startup if required variables are missing.
"""

from __future__ import annotations

import secrets
from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ──────────────────────────────────────────────────────────────────
    app_env: str = Field("development", pattern="^(development|staging|production)$")
    log_level: str = Field("INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    secret_key: str = Field(..., min_length=32)

    # ── Slack ────────────────────────────────────────────────────────────────
    slack_bot_token: str = Field(..., pattern="^xoxb-")
    slack_app_token: str = Field(..., pattern="^xapp-")
    slack_signing_secret: str = Field(..., min_length=16)
    slack_it_channel_id: str
    slack_hr_channel_id: str = ""
    slack_oncall_channel_id: str
    slack_audit_channel_id: str

    # ── Anthropic ────────────────────────────────────────────────────────────
    anthropic_api_key: str = Field(..., pattern="^sk-ant-")
    anthropic_model: str = "claude-opus-4-5"

    # ── Pinecone ─────────────────────────────────────────────────────────────
    pinecone_api_key: str
    pinecone_index_name: str = "slack-ops-knowledge-base"
    pinecone_environment: str = "us-east-1-aws"

    # ── Jira ─────────────────────────────────────────────────────────────────
    jira_url: str = ""
    jira_email: str = ""
    jira_api_token: str = ""
    jira_project_key: str = "IT"
    jira_oncall_assignee: str = ""

    # ── Zendesk (optional) ───────────────────────────────────────────────────
    zendesk_subdomain: str = ""
    zendesk_email: str = ""
    zendesk_api_token: str = ""

    # ── Internal Auth API ────────────────────────────────────────────────────
    auth_api_base_url: str = ""
    auth_api_key: str = ""
    auth_api_secret: str = ""

    # ── Document Sources ─────────────────────────────────────────────────────
    notion_api_key: str = ""
    notion_database_id: str = ""

    confluence_url: str = ""
    confluence_email: str = ""
    confluence_api_token: str = ""
    confluence_space_key: str = "IT"

    google_drive_credentials_file: str = ""
    google_drive_folder_id: str = ""

    # ── OpenAI (embeddings only) ─────────────────────────────────────────────
    openai_api_key: str = ""
    embedding_model: str = "text-embedding-3-small"

    # ── Redis ─────────────────────────────────────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"

    # ── Database ──────────────────────────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./audit.db"

    # ── Rate Limiting ─────────────────────────────────────────────────────────
    rate_limit_requests_per_minute: int = 20
    rate_limit_burst: int = 5

    # ── Escalation ────────────────────────────────────────────────────────────
    max_retries_before_escalation: int = 3
    frustration_score_threshold: float = Field(0.7, ge=0.0, le=1.0)
    auto_escalate_keywords: str = "urgent,critical,emergency,down,outage,breach,hacked,compromised"
    doc_sync_cron: str = "0 2 * * *"

    # ── Derived ───────────────────────────────────────────────────────────────
    @property
    def auto_escalate_keywords_list(self) -> List[str]:
        return [kw.strip().lower() for kw in self.auto_escalate_keywords.split(",") if kw.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def jira_enabled(self) -> bool:
        return bool(self.jira_url and self.jira_api_token)

    @property
    def zendesk_enabled(self) -> bool:
        return bool(self.zendesk_subdomain and self.zendesk_api_token)

    @property
    def notion_enabled(self) -> bool:
        return bool(self.notion_api_key)

    @property
    def confluence_enabled(self) -> bool:
        return bool(self.confluence_url and self.confluence_api_token)

    @property
    def google_drive_enabled(self) -> bool:
        return bool(self.google_drive_credentials_file and self.google_drive_folder_id)

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if v == "your-random-secret-key-min-32-chars":
            raise ValueError(
                "SECRET_KEY must be changed from the example value. "
                "Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\""
            )
        return v

    @model_validator(mode="after")
    def validate_ticket_system(self) -> "Settings":
        if not self.jira_enabled and not self.zendesk_enabled:
            import warnings
            warnings.warn(
                "Neither Jira nor Zendesk is configured. "
                "Escalations will log to Slack only.",
                stacklevel=2,
            )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance. Call this everywhere instead of instantiating directly."""
    return Settings()


# Convenience alias
settings = get_settings()
