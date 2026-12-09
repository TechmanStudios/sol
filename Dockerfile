# syntax=docker/dockerfile:1.7
# =============================================================================
# SOL Engine — Multi-Target Cloud Container Build
# =============================================================================
# Targets:
#   1. sol-dashboard      -> Cloud Run Service (5Hz live SOLEngine + WebSockets + v3.8 UI)
#   2. sol-core-runner    -> Cloud Run Job / Cloud Batch (orchestrator, cortex, hippocampus, evolve, rsi, burnin)
#   3. sol-exciton-runner -> Cloud Run Job / Cloud Batch (Frontier_OS / Exciton-MoA snowball & consumers)

FROM ghcr.io/astral-sh/uv:0.6.6 AS uv-bin

FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    UV_SYSTEM_PYTHON=1 \
    SOL_EPHEMERAL_CONTAINER=true

COPY --from=uv-bin /uv /uvx /usr/local/bin/

RUN groupadd --gid 10001 soluser \
    && useradd --uid 10001 --gid 10001 --create-home --shell /bin/bash soluser \
    && mkdir -p /app /tmp/sol_workspace \
    && chown -R soluser:soluser /app /tmp/sol_workspace

WORKDIR /app

# -----------------------------------------------------------------------------
# Target 1: Live Manifold & Telemetry Web Dashboard (Scale-to-Zero Service)
# -----------------------------------------------------------------------------
FROM base AS sol-dashboard

COPY pyproject.toml /app/pyproject.toml
RUN mkdir -p /app/tools/cloud \
    && touch /app/tools/cloud/__init__.py \
    && uv pip install --no-cache ".[core,dashboard,cloud]"

COPY --chown=soluser:soluser tools/sol-core /app/tools/sol-core
COPY --chown=soluser:soluser tools/dashboard_server /app/tools/dashboard_server
COPY --chown=soluser:soluser tools/cloud /app/tools/cloud
COPY --chown=soluser:soluser \
    sol_dashboard_v3_8_agentic.html \
    sol_dashboard_v3_7_2.html \
    sol_dashboard_v3_combined.html \
    sol_agent_architecture_graph.html \
    sol_micro_architecture_graph.html \
    /app/

RUN uv pip install --no-cache --no-deps -e . \
    && chown -R soluser:soluser /app /tmp/sol_workspace

ENV HOST=0.0.0.0 \
    PORT=8080 \
    SOL_IDLE_PAUSE_SEC=300

EXPOSE 8080
USER soluser

CMD ["python", "tools/dashboard_server/server.py"]

# -----------------------------------------------------------------------------
# Target 2: Autonomous Research, Self-Train, RSI & Sovereign Burn-In Runner
# -----------------------------------------------------------------------------
FROM base AS sol-core-runner

RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml /app/pyproject.toml
RUN mkdir -p /app/tools/cloud \
    && touch /app/tools/cloud/__init__.py \
    && uv pip install --no-cache ".[core,llm,cloud]"

COPY --chown=soluser:soluser tools /app/tools
COPY --chown=soluser:soluser kernel /app/kernel
COPY --chown=soluser:soluser pure_wave /app/pure_wave
COPY --chown=soluser:soluser csm /app/csm
COPY --chown=soluser:soluser benchmarks /app/benchmarks
COPY --chown=soluser:soluser diagnostics /app/diagnostics
COPY --chown=soluser:soluser scratch /app/scratch
COPY --chown=soluser:soluser solKnowledge /app/solKnowledge
COPY --chown=soluser:soluser KB/sample_kb.md /app/KB/sample_kb.md

RUN uv pip install --no-cache --no-deps -e . \
    && mkdir -p /app/data /app/KB /tmp/sol_workspace \
    && chown -R soluser:soluser /app /tmp/sol_workspace

ENV SOL_WORKSPACE_DIR=/tmp/sol_workspace \
    SOL_DEFAULT_SUITE=pipeline \
    SOL_TELEMETRY_ENABLED=true

USER soluser

ENTRYPOINT ["python", "-m", "tools.cloud.job_entrypoint"]

# -----------------------------------------------------------------------------
# Target 3: Frontier_OS / Exciton-MoA Snowball & Reproducibility Runner
# -----------------------------------------------------------------------------
FROM base AS sol-exciton-runner

RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml /app/pyproject.toml
RUN mkdir -p /app/tools/cloud \
    && touch /app/tools/cloud/__init__.py \
    && uv pip install --no-cache ".[exciton,cloud]"

COPY --chown=soluser:soluser tools/sol-core /app/tools/sol-core
COPY --chown=soluser:soluser tools/cloud /app/tools/cloud
COPY --chown=soluser:soluser Frontier_OS/Exciton-MoA /app/Frontier_OS/Exciton-MoA

RUN uv pip install --no-cache --no-deps -e . \
    && mkdir -p /app/data /app/Frontier_OS/Exciton-MoA/working_data /tmp/sol_workspace \
    && chown -R soluser:soluser /app /tmp/sol_workspace

ENV SOL_WORKSPACE_DIR=/tmp/sol_workspace \
    SOL_DEFAULT_SUITE=exciton-pulse \
    SOL_TELEMETRY_ENABLED=true

USER soluser

ENTRYPOINT ["python", "-m", "tools.cloud.job_entrypoint"]
