"""
utils/logger.py — Structured JSON logging via structlog.
All log entries include timestamps, log levels, and caller context.
In production, output is JSON for ingestion into Datadog/CloudWatch/etc.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog
from structlog.typing import EventDict, Processor

from config import settings


def _add_severity(logger: Any, method: str, event_dict: EventDict) -> EventDict:
    """Map structlog level names to GCP/Datadog severity field."""
    level_map = {
        "debug": "DEBUG",
        "info": "INFO",
        "warning": "WARNING",
        "error": "ERROR",
        "critical": "CRITICAL",
    }
    event_dict["severity"] = level_map.get(method, "INFO")
    return event_dict


def _remove_processors_meta_safe(logger: Any, method: str, event_dict: EventDict) -> EventDict:
    """
    Safe version of remove_processors_meta that handles missing keys.
    Uses .pop() with default instead of del to avoid KeyError.
    """
    event_dict.pop("_record", None)
    event_dict.pop("_from_structlog", None)
    event_dict.pop("_color_message", None)
    return event_dict


def configure_logging() -> None:
    """Must be called once at application startup."""
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)

    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        _add_severity,
        _remove_processors_meta_safe,  # Use safe version
    ]

    if settings.is_production:
        renderer: Processor = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=shared_processors + [
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        processor=renderer,
        foreign_pre_chain=[
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _add_severity,
            _remove_processors_meta_safe,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # Quiet noisy libraries
    for noisy_lib in [
        "httpx", 
        "httpcore", 
        "slack_sdk", 
        "slack_bolt",
        "urllib3", 
        "asyncio",
        "apscheduler",
        "apscheduler.scheduler",
        "apscheduler.executors",
        "aiohttp",
    ]:
        logging.getLogger(noisy_lib).setLevel(logging.WARNING)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(name)