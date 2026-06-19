# =============================================================================
# Slack Ops Agent — Dockerfile
# Multi-stage build for minimal production image
# =============================================================================

# ── Stage 1: Builder ─────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps into a prefix we can copy
COPY requirements.txt .
RUN pip install --prefix=/install --no-cache-dir -r requirements.txt


# ── Stage 2: Runtime ─────────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL maintainer="your-team@yourcompany.com"
LABEL description="Slack Ops Agent — 24/7 AI IT/HR assistant"

# Non-root user for security
RUN useradd --create-home --shell /bin/bash opsbot
WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy application code
COPY --chown=opsbot:opsbot . .

# Create directories for runtime artifacts
RUN mkdir -p /app/logs /app/credentials && chown -R opsbot:opsbot /app

USER opsbot

# Health check: verify the app can import successfully
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "from config import settings; print('ok')" || exit 1

# Never bake secrets into the image — always use env vars or secrets manager
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app

EXPOSE 3000

CMD ["python", "main.py"]
