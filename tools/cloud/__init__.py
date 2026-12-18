"""
SOL Cloud Runtime Package
=========================
Shared configuration, domain state manifests, Stage-Execute-Archive NVMe workspace
hydration, Spot VM preemption checkpointing, BigQuery ledger streaming, and curated
GitHub knowledge writeback for Google Cloud Run & Cloud Batch.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

SACRED_ENGINE_REL_PATH = "tools/sol-core/sol_engine.py"
SACRED_GRAPH_REL_PATH = "tools/sol-core/default_graph.json"

# Canonical LF-normalized SHA256 digests (sourced from tools/sol-core/integrity.py)
try:
    from integrity import (
        CANONICAL_SOL_ENGINE_SHA256 as DEFAULT_EXPECTED_ENGINE_SHA256,
        SACRED_DEFAULT_GRAPH_SHA256 as DEFAULT_EXPECTED_GRAPH_SHA256,
        SACRED_ENGINE_REL_PATH,
        SACRED_GRAPH_REL_PATH,
    )
except ImportError:
    DEFAULT_EXPECTED_ENGINE_SHA256 = (
        "a0330418ffe7e728e7038becd73cf676860f1701294dde6c86907c6d880af72f"
    )
    DEFAULT_EXPECTED_GRAPH_SHA256 = (
        "d0a80462d2b9389160502b097aca1932bb014941adf6e4b77799997283e4a1bc"
    )


@dataclass(frozen=True)
class DomainSpec:
    """Defines concurrency group, state snapshot paths, and raw output globs per domain."""

    domain: str
    concurrency_group: str
    state_paths: tuple[str, ...]
    artifact_roots: tuple[str, ...]


DOMAIN_SPECS: dict[str, DomainSpec] = {
    "core": DomainSpec(
        domain="core",
        concurrency_group="sol-core",
        state_paths=(
            "data/memory_graph.json",
            "data/memory_traces",
            "data/rsi/amb_promoted_theorems.json",
            "data/meta_learning_log.jsonl",
            "data/consolidation_log.jsonl",
            "data/pipeline_runs/_delegation_trust_ledger.json",
            "data/pipeline_runs/_self_reconfigure_approvals.json",
            "data/sol_self_train_runs/_ledger",
            "data/sol_self_train_runs/policy_current.json",
            "data/experiment_ledger",
            "data/_bq_sync_cursor.json",
            "solKnowledge/proof_packets",
            "solKnowledge/consolidated",
            "solKnowledge/working",
        ),
        artifact_roots=(
            "data/pipeline_runs",
            "data/cortex_sessions",
            "data/dream_sessions",
            "data/sol_self_train_runs",
            "data/sovereign_burnin",
            "data/experiment_ledger",
        ),
    ),
    "rsi": DomainSpec(
        domain="rsi",
        concurrency_group="sol-rsi",
        state_paths=(
            "data/rsi/_rsi_state.json",
            "data/rsi/strategy_genome.json",
            "data/rsi/fitness_ledger.jsonl",
            "data/rsi/cycle_log.jsonl",
            "data/rsi/outcome_ledger.jsonl",
            "data/rsi/llm_cost_ledger.jsonl",
            "data/rsi/heartbeat.json",
            "data/memory_graph.json",
            "data/memory_traces",
            "data/rsi/amb_promoted_theorems.json",
            "data/experiment_ledger",
            "data/_bq_sync_cursor.json",
            "solKnowledge/proof_packets",
            "solKnowledge/consolidated",
        ),
        artifact_roots=(
            "data/rsi",
            "data/cortex_sessions",
            "data/dream_sessions",
            "data/experiment_ledger",
        ),
    ),
    "exciton": DomainSpec(
        domain="exciton",
        concurrency_group="sol-exciton-snowball",
        state_paths=(
            "Frontier_OS/Exciton-MoA/working_data/snowball/state.json",
            "Frontier_OS/Exciton-MoA/working_data/snowball/ledger.jsonl",
            "Frontier_OS/Exciton-MoA/working_data/snowball/posture_ab_outcomes.jsonl",
            "Frontier_OS/Exciton-MoA/working_data/snowball/msf_ab_outcomes.jsonl",
            "Frontier_OS/Exciton-MoA/working_data/snowball/latest_report.md",
            "Frontier_OS/Exciton-MoA/working_data/snowball/consumers",
            "Frontier_OS/Exciton-MoA/working_data/repro_baseline",
            "data/_bq_sync_cursor.json",
        ),
        artifact_roots=(
            "Frontier_OS/Exciton-MoA/working_data/snowball/runs",
            "Frontier_OS/Exciton-MoA/working_data/snowball/consumers",
            "Frontier_OS/Exciton-MoA/working_data/repro_baseline",
            "Frontier_OS/Exciton-MoA/working_data/snowball/latest_report.md",
        ),
    ),
}

SUITE_TO_DOMAIN: dict[str, str] = {
    "pipeline": "core",
    "hippocampus": "core",
    "cortex": "core",
    "self-train": "core",
    "sovereign-burnin": "core",
    "sweep-shard": "core",
    "rsi": "rsi",
    "exciton": "exciton",
    "exciton-pulse": "exciton",
    "exciton-daily": "exciton",
    "exciton-drift": "exciton",
    "exciton-consumers": "exciton",
    "exciton-governance": "exciton",
    "exciton-promotion": "exciton",
    "exciton-lessons": "exciton",
    "exciton-advisory": "exciton",
    "exciton-decision-report": "exciton",
    "exciton-decision-monitor": "exciton",
    "exciton-repro": "exciton",
}


@dataclass
class CloudConfig:
    """Resolved cloud execution configuration from environment variables."""

    project_id: str = ""
    region: str = "us-central1"
    state_bucket: str = ""
    artifact_bucket: str = ""
    bq_dataset: str = "sol_telemetry"
    workspace_dir: Path = field(default_factory=lambda: Path("/tmp/sol_workspace"))
    repo_root: Path = field(
        default_factory=lambda: Path(__file__).resolve().parent.parent.parent
    )
    ephemeral_container: bool = False
    enable_curated_git_push: bool = False
    github_repo: str = "TechmanStudios/sol"
    exciton_github_repo: str = "TechmanStudios/Frontier_OS"
    github_branch: str = "main"
    github_token_secret: str = "sol-github-pat"
    lock_ttl_sec: int = 14400

    @classmethod
    def from_env(cls, repo_root: Path | None = None) -> "CloudConfig":
        resolved_root = (
            repo_root.resolve()
            if repo_root is not None
            else Path(__file__).resolve().parent.parent.parent
        )
        ephemeral = os.environ.get("SOL_EPHEMERAL_CONTAINER", "").lower() in {
            "1",
            "true",
            "yes",
        }
        default_ws = (
            Path("/tmp/sol_workspace") if ephemeral else resolved_root
        )
        ws_raw = os.environ.get("SOL_WORKSPACE_DIR", "").strip()
        workspace_dir = Path(ws_raw).resolve() if ws_raw else default_ws

        project_id = (
            os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
            or os.environ.get("GCP_PROJECT", "").strip()
        )

        return cls(
            project_id=project_id,
            region=os.environ.get("GOOGLE_CLOUD_REGION", "us-central1").strip(),
            state_bucket=os.environ.get("SOL_GCS_STATE_BUCKET", "").strip(),
            artifact_bucket=os.environ.get("SOL_GCS_ARTIFACT_BUCKET", "").strip(),
            bq_dataset=os.environ.get("SOL_BQ_DATASET", "sol_telemetry").strip(),
            workspace_dir=workspace_dir,
            repo_root=resolved_root,
            ephemeral_container=ephemeral,
            enable_curated_git_push=os.environ.get(
                "SOL_ENABLE_CURATED_GIT_PUSH", ""
            ).lower()
            in {"1", "true", "yes"},
            github_repo=os.environ.get(
                "SOL_GITHUB_REPO", "TechmanStudios/sol"
            ).strip(),
            exciton_github_repo=os.environ.get(
                "SOL_EXCITON_GITHUB_REPO", "TechmanStudios/Frontier_OS"
            ).strip(),
            github_branch=os.environ.get("SOL_GITHUB_BRANCH", "main").strip(),
            github_token_secret=os.environ.get(
                "SOL_GITHUB_TOKEN_SECRET", "sol-github-pat"
            ).strip(),
            lock_ttl_sec=int(os.environ.get("SOL_LOCK_TTL_SEC", "14400")),
        )


__all__ = [
    "CloudConfig",
    "DomainSpec",
    "DOMAIN_SPECS",
    "SUITE_TO_DOMAIN",
    "SACRED_ENGINE_REL_PATH",
    "SACRED_GRAPH_REL_PATH",
    "DEFAULT_EXPECTED_ENGINE_SHA256",
    "DEFAULT_EXPECTED_GRAPH_SHA256",
]
