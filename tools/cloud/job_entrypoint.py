"""
SOL Cloud Unified Job Entrypoint
================================
Executed by Cloud Run Jobs (`sol-core-job`, `sol-exciton-job`) and Cloud Batch Spot VMs:
  1. Verifies sacred LF-normalized SHA256 hashes (`sol_engine.py` + `default_graph.json`).
  2. Acquires domain GCS generation lease lock & hydrates `.tar.zst` state onto NVMe.
  3. Installs GCE Spot VM `SIGTERM` / `SIGINT` preemption checkpoint hook.
  4. Dispatches the target SOL or Frontier_OS / Exciton-MoA workload.
  5. Re-verifies sacred SHA256 immutability post-execution.
  6. Refreshes `experiment_ledger.py`, streams new rows to BigQuery, uploads `.tar.zst`
     artifact bundle + updated state snapshot to GCS, and pushes curated markdown to GitHub.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

from . import (
    CloudConfig,
    DEFAULT_EXPECTED_ENGINE_SHA256,
    DEFAULT_EXPECTED_GRAPH_SHA256,
    DOMAIN_SPECS,
    SACRED_ENGINE_REL_PATH,
    SACRED_GRAPH_REL_PATH,
    SUITE_TO_DOMAIN,
)
from .bigquery_sink import BigQueryLedgerSink
from .curated_git_push import push_curated_updates
from .workspace_sync import PreemptionCheckpointGuard, WorkspaceSync

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("sol.cloud.job_entrypoint")


class SacredIntegrityError(RuntimeError):
    """Raised when `sol_engine.py` or `default_graph.json` fails SHA256 verification."""


def compute_lf_sha256(path: Path) -> str:
    """Compute SHA256 digest after normalizing CRLF -> LF for cross-OS determinism."""
    if not path.exists():
        raise SacredIntegrityError(f"Sacred file missing: {path}")
    normalized = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(normalized).hexdigest()


def verify_sacred_hashes(
    repo_root: Path,
    *,
    expected_engine_sha: str | None = None,
    expected_graph_sha: str | None = None,
) -> dict[str, str]:
    """Verify `sol_engine.py` and `default_graph.json` match expected LF-normalized digests."""
    root = repo_root.resolve()
    exp_engine = (
        expected_engine_sha
        or os.environ.get("SOL_EXPECTED_ENGINE_SHA256", "").strip()
        or DEFAULT_EXPECTED_ENGINE_SHA256
    ).lower()
    exp_graph = (
        expected_graph_sha
        or os.environ.get("SOL_EXPECTED_GRAPH_SHA256", "").strip()
        or DEFAULT_EXPECTED_GRAPH_SHA256
    ).lower()

    engine_sha = compute_lf_sha256(root / SACRED_ENGINE_REL_PATH)
    graph_sha = compute_lf_sha256(root / SACRED_GRAPH_REL_PATH)

    if engine_sha != exp_engine:
        raise SacredIntegrityError(
            f"sol_engine.py SHA256 mismatch! Expected {exp_engine}, got {engine_sha}"
        )
    if graph_sha != exp_graph:
        raise SacredIntegrityError(
            f"default_graph.json SHA256 mismatch! Expected {exp_graph}, got {graph_sha}"
        )

    return {
        "sol_engine_sha256": engine_sha,
        "default_graph_sha256": graph_sha,
    }


class _ManagedSubprocessRunner:
    """Executes child commands while allowing Spot preemption signals to terminate them cleanly."""

    def __init__(self) -> None:
        self.active_proc: subprocess.Popen[str] | None = None

    def __call__(
        self, cmd: list[str], cwd: Path
    ) -> subprocess.CompletedProcess[str]:
        logger.info("Executing command in %s: %s", cwd, " ".join(cmd))
        proc = subprocess.Popen(cmd, cwd=str(cwd), text=True)
        self.active_proc = proc
        try:
            rc = proc.wait()
        finally:
            if self.active_proc is proc:
                self.active_proc = None
        if rc != 0:
            raise subprocess.CalledProcessError(rc, cmd)
        return subprocess.CompletedProcess(cmd, rc)

    def terminate_active(self, signum: int) -> None:
        proc = self.active_proc
        if proc is None or proc.poll() is not None:
            return
        logger.warning(
            "Forwarding preemption termination (sig=%s) to child PID %s...",
            signum,
            proc.pid,
        )
        try:
            proc.terminate()
            proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
                proc.wait(timeout=2.0)
            except Exception:
                pass
        except Exception:
            pass


def _default_cmd_runner(
    cmd: list[str], cwd: Path
) -> subprocess.CompletedProcess[str]:
    return _ManagedSubprocessRunner()(cmd, cwd)


def _run_sovereign_burnin(
    repo_root: Path,
    *,
    run_id: str,
    cycles: int,
    dry_run: bool,
) -> dict[str, Any]:
    """Execute shadow-mode Sovereign Burn-In strictly preserving production locks."""
    core_dir = str((repo_root / "tools" / "sol-core").resolve())
    rsi_dir = str((repo_root / "tools" / "sol-rsi").resolve())
    for p in (rsi_dir, core_dir):
        if p not in sys.path:
            sys.path.insert(0, p)

    from sol_sovereign_burnin_runtime import (
        BurnInRuntimePolicy,
        build_burnin_runtime,
        build_burnin_sequence,
        run_shadow_burnin_sequence,
        summarize_burnin_runtime,
        validate_burnin_runtime,
    )
    from sol_long_horizon_stability_ledger import (
        StabilityLedgerEntry,
        append_stability_ledger_entry,
        checkpoint_stability_ledger,
        create_stability_ledger,
        validate_stability_ledger_chain,
    )
    from coding_library.sovereign_domain.rangers.burnin_runtime_ranger import (
        BurnInRuntimeRanger,
    )

    clamped_cycles = max(1, min(int(cycles), 500))
    policy = BurnInRuntimePolicy(
        allow_production_execution=False,
        allow_infinite_loops=False,
        allow_automatic_promotion=False,
        max_cycles=clamped_cycles,
    )
    runtime = build_burnin_runtime(policy)
    if runtime.mode != "shadow" or not validate_burnin_runtime(runtime):
        raise RuntimeError("Sovereign Burn-In invariant violated: must run in shadow mode.")

    seq = build_burnin_sequence([48], policy)
    out_dir = repo_root / "data" / "sovereign_burnin" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    if dry_run:
        summary = {
            "run_id": run_id,
            "mode": runtime.mode,
            "dry_run": True,
            "planned_cycles": len(seq.cycles),
            "allow_production_execution": policy.allow_production_execution,
        }
        (out_dir / "summary.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        return summary

    result = run_shadow_burnin_sequence(seq, clamped_cycles)
    burnin_report = summarize_burnin_runtime(result)
    burnin_report.run_id = run_id
    burnin_report.policy = policy

    ledger = create_stability_ledger(run_id)
    for idx in range(result.cycles_completed):
        append_stability_ledger_entry(
            ledger,
            StabilityLedgerEntry(
                f"E_{idx}_START", time.time(), idx, "cycle_start", {"run_id": run_id}
            ),
        )
        append_stability_ledger_entry(
            ledger,
            StabilityLedgerEntry(
                f"E_{idx}_END", time.time(), idx, "cycle_end", {"run_id": run_id}
            ),
        )
    checkpoint = checkpoint_stability_ledger(
        ledger, max(0, result.cycles_completed - 1)
    )
    chain_report = validate_stability_ledger_chain(ledger)
    if not chain_report.valid:
        raise RuntimeError("Sovereign Burn-In stability ledger chain validation failed!")

    ranger = BurnInRuntimeRanger()
    packet = ranger.observe_burnin_runtime(
        burnin_report=burnin_report,
        ledger_validation=chain_report,
    )

    summary = {
        "run_id": run_id,
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "mode": runtime.mode,
        "allow_production_execution": policy.allow_production_execution,
        "success": bool(result.success),
        "completed_cycles": int(result.cycles_completed),
        "ledger_valid": bool(chain_report.valid),
        "checkpoint_hash": checkpoint.cumulative_hash,
        "ranger_domain": packet.domain,
        "ranger_recommendation": packet.recommendation,
        "ranger_evidence": packet.evidence,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary


def resolve_shard_indices(args: argparse.Namespace) -> tuple[int, int]:
    idx_raw = (
        os.environ.get("CLOUD_RUN_TASK_INDEX")
        or os.environ.get("BATCH_TASK_INDEX")
        or str(args.shard_index)
    )
    cnt_raw = (
        os.environ.get("CLOUD_RUN_TASK_COUNT")
        or os.environ.get("BATCH_TASK_COUNT")
        or str(args.shard_count)
    )
    return max(0, int(idx_raw)), max(1, int(cnt_raw))


def execute_workload(
    args: argparse.Namespace,
    *,
    repo_root: Path,
    run_id: str,
    cmd_runner: Callable[[list[str], Path], Any] = _default_cmd_runner,
) -> dict[str, Any]:
    """Dispatch the requested SOL or Exciton workload."""
    suite = args.suite
    py = sys.executable

    if suite == "pipeline":
        cmd = [py, "tools/sol-orchestrator/orchestrator.py", "--json"]
        if args.skip_stages:
            cmd.extend(["--skip", *args.skip_stages.split()])
        if args.cortex_protocols:
            cmd.extend(["--cortex-protocols", str(args.cortex_protocols)])
        if args.cortex_gap_type:
            cmd.extend(["--cortex-gap-type", args.cortex_gap_type])
        if args.dream_sessions:
            cmd.extend(["--dream-sessions", str(args.dream_sessions)])
        if args.evolve_candidates:
            cmd.extend(["--evolve-candidates", *args.evolve_candidates.split()])
        if args.dry_run:
            cmd.append("--dry-run")
        total_cycles = max(1, int(args.cycles))
        for _ in range(total_cycles):
            cmd_runner(cmd, repo_root)
        return {"suite": suite, "status": "completed", "cycles": total_cycles}

    if suite == "hippocampus":
        hippo_dir = repo_root / "tools" / "sol-hippocampus"
        if args.hippocampus_command == "dream":
            cmd = [
                py,
                "cli.py",
                "dream",
                "--sessions",
                str(args.dream_sessions or 5),
                "--json",
            ]
            if args.dry_run:
                cmd.append("--dry-run")
            cmd_runner(cmd, hippo_dir)
            if not args.dry_run:
                cmd_runner([py, "cli.py", "compact", "--json"], hippo_dir)
        elif args.hippocampus_command in {"compact", "status"}:
            cmd_runner([py, "cli.py", args.hippocampus_command, "--json"], hippo_dir)
        else:
            cmd_runner([py, "cli.py", args.hippocampus_command], hippo_dir)
        return {"suite": suite, "status": "completed"}

    if suite == "cortex":
        cortex_dir = repo_root / "tools" / "sol-cortex"
        sessions_root = repo_root / "data" / "cortex_sessions"
        before = (
            {p.name for p in sessions_root.iterdir() if p.is_dir()}
            if sessions_root.exists()
            else set()
        )
        cmd = [
            py,
            "run_loop.py",
            "--max-protocols",
            str(args.cortex_protocols or 3),
        ]
        if args.cortex_gap_type:
            cmd.extend(["--gap-type", args.cortex_gap_type])
        if args.dry_run:
            cmd.append("--dry-run")
        cmd_runner(cmd, cortex_dir)

        if not args.dry_run and sessions_root.exists():
            after = sorted(
                p for p in sessions_root.iterdir() if p.is_dir() and p.name not in before
            )
            for new_session in after:
                cmd_runner(
                    [py, "tools/sol-cortex/consolidate.py", str(new_session)],
                    repo_root,
                )
        return {"suite": suite, "status": "completed"}

    if suite in {"self-train", "sweep-shard"}:
        shard_idx, shard_cnt = resolve_shard_indices(args)
        effective_run_id = (
            f"{run_id}-shard-{shard_idx:03d}-of-{shard_cnt:03d}"
            if suite == "sweep-shard"
            else run_id
        )
        source_label = "gcp-sweep" if suite == "sweep-shard" else "gcp-cloud"
        if not args.dry_run:
            cmd_runner(
                [
                    py,
                    "tools/sol-evolve/self_train_run.py",
                    "--config",
                    "tools/sol-evolve/self_train/config/self_train_config.json",
                    "--generations",
                    str(args.generations),
                    "--mode",
                    args.self_train_mode,
                    "--source",
                    source_label,
                    "--run-id",
                    effective_run_id,
                    "--out-root",
                    "data/sol_self_train_runs",
                ],
                repo_root,
            )
            if suite == "self-train":
                cmd_runner(
                    [
                        py,
                        "tools/sol-evolve/self_train_consolidate.py",
                        "--root",
                        "data/sol_self_train_runs",
                        "--out-dir",
                        "data/sol_self_train_runs/_ledger",
                    ],
                    repo_root,
                )
        return {
            "suite": suite,
            "status": "completed",
            "effective_run_id": effective_run_id,
            "shard_index": shard_idx,
            "shard_count": shard_cnt,
        }

    if suite == "rsi":
        cmd = [
            py,
            "tools/sol-rsi/rsi_engine.py",
            "--mode",
            args.rsi_mode,
            "--cycles",
            str(args.cycles),
            "--budget-hours",
            str(args.budget_hours),
            "--budget-dollars",
            str(args.budget_dollars),
        ]
        if args.dry_run:
            cmd.append("--dry-run")
        cmd_runner(cmd, repo_root)
        return {"suite": suite, "status": "completed"}

    if suite == "sovereign-burnin":
        summary = _run_sovereign_burnin(
            repo_root,
            run_id=run_id,
            cycles=args.cycles,
            dry_run=args.dry_run,
        )
        return {"suite": suite, "status": "completed", "burnin_summary": summary}

    # Exciton-MoA workloads
    exciton_dir = repo_root / "Frontier_OS" / "Exciton-MoA"
    effective_exciton = (
        f"exciton-{args.exciton_tier}" if suite == "exciton" else suite
    )

    exciton_commands: dict[str, list[list[str]]] = {
        "exciton-pulse": [
            [
                py,
                "scripts/snowball_experiment.py",
                "--tier",
                "pulse",
                "--force-regime",
                args.force_regime,
                "--force-size",
                args.force_size,
            ]
        ],
        "exciton-daily": [
            [
                py,
                "scripts/snowball_experiment.py",
                "--tier",
                "daily",
                "--force-regime",
                args.force_regime,
                "--force-size",
                args.force_size,
            ]
        ],
        "exciton-drift": [
            [py, "scripts/drift_watch.py", "--window", "20", "--threshold", "0.35"]
        ],
        "exciton-consumers": [
            [py, "scripts/replay_to_paper.py", "--ledger-tail", "5"],
            [py, "scripts/counterfactual_probe.py", "--ledger-tail", "20"],
        ],
        "exciton-governance": [
            [
                py,
                "scripts/pair_tournament.py",
                "--ledger-tail",
                "20",
                "--max-candidates",
                "16",
            ]
        ],
        "exciton-promotion": [
            [
                py,
                "scripts/promotion_audit.py",
                "--learning-ledger",
                "working_mind/frontier-learning-ledger.md",
                "--promotions",
                "working_mind/repo-memory-promotions.md",
            ]
        ],
        "exciton-lessons": [
            [
                py,
                "scripts/lesson_compiler.py",
                "--ledger-tail",
                "30",
                "--min-corroboration",
                "2",
            ]
        ],
        "exciton-advisory": [
            [py, "scripts/lesson_advisory_writer.py", "--min-corroboration", "3"]
        ],
        "exciton-decision-report": [
            [py, "scripts/snowball_decision_report.py", "--ledger-tail", "60"]
        ],
        "exciton-decision-monitor": [
            [py, "scripts/decision_report_monitor.py", "--K", "4"]
        ],
        "exciton-repro": [
            [
                py,
                "scripts/repro_baseline_check.py",
                "--cycles",
                "12",
                "--seed",
                "149",
                "--repeats",
                "3",
            ]
        ],
    }

    if effective_exciton not in exciton_commands:
        raise ValueError(f"Unsupported workload suite: {suite}")

    if not args.dry_run:
        for cmd in exciton_commands[effective_exciton]:
            cmd_runner(cmd, exciton_dir)

    return {"suite": effective_exciton, "status": "completed"}


def build_parser() -> argparse.ArgumentParser:
    default_suite = os.environ.get("SOL_DEFAULT_SUITE", "pipeline")
    parser = argparse.ArgumentParser(
        description="Unified SOL & Exciton-MoA Cloud Job Entrypoint"
    )
    parser.add_argument(
        "--suite",
        choices=sorted(SUITE_TO_DOMAIN.keys()),
        default=default_suite,
        help="Target workload suite to execute",
    )
    parser.add_argument("--run-id", default="", help="Explicit run identifier")
    parser.add_argument("--dry-run", action="store_true", help="Plan/verify without mutating state")
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Verify sacred SOL Core file SHA256 digests and exit immediately",
    )

    # Orchestrator / Cortex / Hippocampus options
    parser.add_argument("--skip-stages", default="", help="Space-separated orchestrator stages to skip")
    parser.add_argument("--cortex-protocols", type=int, default=3, help="Max protocols per cortex session")
    parser.add_argument("--cortex-gap-type", default="", help="Target cortex gap type")
    parser.add_argument("--dream-sessions", type=int, default=5, help="Max dream replay sessions")
    parser.add_argument("--evolve-candidates", default="", help="Space-separated evolve candidates")
    parser.add_argument(
        "--hippocampus-command",
        choices=["dream", "compact", "status", "meta"],
        default="dream",
    )

    # Self-train / Sweep options
    parser.add_argument(
        "--self-train-mode",
        choices=["default", "fast", "full", "overnight"],
        default="overnight",
    )
    parser.add_argument("--generations", type=int, default=3)
    parser.add_argument("--shard-index", type=int, default=0)
    parser.add_argument("--shard-count", type=int, default=1)

    # RSI / Sovereign Burn-In options
    parser.add_argument("--rsi-mode", choices=["cron", "persistent"], default="cron")
    parser.add_argument("--cycles", type=int, default=1)
    parser.add_argument("--budget-hours", type=float, default=2.0)
    parser.add_argument("--budget-dollars", type=float, default=1.0)

    # Exciton options
    parser.add_argument("--exciton-tier", choices=["pulse", "daily"], default="pulse")
    parser.add_argument("--force-regime", default="auto")
    parser.add_argument("--force-size", default="auto")

    # Cloud persistence toggles
    parser.add_argument("--skip-ledger", action="store_true")
    parser.add_argument("--skip-bigquery", action="store_true")
    parser.add_argument("--skip-git-push", action="store_true")
    return parser


def run_job(
    argv: Sequence[str] | None = None,
    *,
    config: CloudConfig | None = None,
    sync: WorkspaceSync | None = None,
    bq_sink: BigQueryLedgerSink | None = None,
    cmd_runner: Callable[[list[str], Path], Any] = _default_cmd_runner,
) -> dict[str, Any]:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    cfg = config or CloudConfig.from_env()
    repo_root = cfg.repo_root.resolve()

    # 1. Pre-flight sacred hash verification
    pre_hashes = verify_sacred_hashes(repo_root)
    logger.info("Pre-run sacred SHA256 verified: %s", pre_hashes)
    if args.verify_only:
        return {
            "status": "verified",
            "sacred_hashes": pre_hashes,
        }

    domain = SUITE_TO_DOMAIN[args.suite]
    spec = DOMAIN_SPECS[domain]
    run_id = (
        args.run_id.strip()
        or os.environ.get("SOL_RUN_ID", "").strip()
        or datetime.now(timezone.utc).strftime(f"{args.suite}-%Y%m%d-%H%M%S")
    )

    shard_idx, shard_cnt = resolve_shard_indices(args)
    is_parallel_shard = args.suite == "sweep-shard" and shard_cnt > 1
    lock_group = (
        f"{spec.concurrency_group}-shard-{shard_idx:03d}"
        if is_parallel_shard
        else spec.concurrency_group
    )

    ws_sync = sync or WorkspaceSync(cfg)
    ws_sync.prepare_nvme_workspace()

    managed_runner: _ManagedSubprocessRunner | None = None
    effective_runner = cmd_runner
    if cmd_runner is _default_cmd_runner:
        managed_runner = _ManagedSubprocessRunner()
        effective_runner = managed_runner

    lease = None
    try:
        # 2. Acquire GCS generation lease lock & hydrate compact state
        lease = ws_sync.acquire_lock(lock_group, run_id=run_id)
        hydration = ws_sync.hydrate_state(domain, target_root=repo_root)
        # Record start timestamp (with 2s filesystem mtime slack) so artifact bundles
        # only archive files produced or updated during THIS execution.
        run_started_mtime = time.time() - 2.0

        # 3. Execute workload inside Spot VM SIGTERM preemption checkpoint guard
        with PreemptionCheckpointGuard(
            ws_sync,
            domain=domain,
            run_id=run_id,
            source_root=repo_root,
            on_preempt=(
                managed_runner.terminate_active if managed_runner is not None else None
            ),
        ):
            exec_result = execute_workload(
                args,
                repo_root=repo_root,
                run_id=run_id,
                cmd_runner=effective_runner,
            )

        # 4. Post-run sacred immutability verification
        post_hashes = verify_sacred_hashes(
            repo_root,
            expected_engine_sha=pre_hashes["sol_engine_sha256"],
            expected_graph_sha=pre_hashes["default_graph_sha256"],
        )

        ledger_refreshed = False
        bq_summary: dict[str, Any] = {}
        artifact_summary: dict[str, Any] = {}
        state_summary: dict[str, Any] = {}
        git_summary: dict[str, Any] = {}

        if not args.dry_run:
            # 5a. Refresh experiment ledger for core/rsi domains
            if (
                domain in {"core", "rsi"}
                and not args.skip_ledger
                and not is_parallel_shard
                and (repo_root / "tools" / "analysis" / "experiment_ledger.py").exists()
            ):
                effective_runner(
                    [
                        sys.executable,
                        "tools/analysis/experiment_ledger.py",
                        "--out-dir",
                        "data/experiment_ledger",
                    ],
                    repo_root,
                )
                ledger_refreshed = True

            # 5b. Stream structured ledger rows to BigQuery
            if not args.skip_bigquery:
                sink = bq_sink or BigQueryLedgerSink(cfg)
                bq_summary = sink.sync_workspace_ledgers(repo_root, run_id=run_id)

            # 5c. Upload raw `.tar.zst` artifact bundle + updated state snapshot
            bundle_run_id = str(exec_result.get("effective_run_id") or run_id)
            artifact_summary = ws_sync.upload_artifact_bundle(
                domain,
                bundle_run_id,
                source_root=repo_root,
                modified_since=run_started_mtime,
            )
            if not is_parallel_shard:
                state_summary = ws_sync.save_state(
                    domain,
                    run_id=run_id,
                    source_root=repo_root,
                )

            # 5d. Curated GitHub writeback (proof packets & markdown summaries only)
            if (
                cfg.enable_curated_git_push
                and not args.skip_git_push
                and not is_parallel_shard
            ):
                git_summary = push_curated_updates(
                    cfg,
                    workspace_root=repo_root,
                    suite=args.suite,
                    run_id=run_id,
                )

        return {
            "status": "ok",
            "suite": args.suite,
            "domain": domain,
            "run_id": run_id,
            "dry_run": bool(args.dry_run),
            "sacred_hashes": post_hashes,
            "hydration": hydration,
            "execution": exec_result,
            "ledger_refreshed": ledger_refreshed,
            "bigquery": bq_summary,
            "artifact_bundle": artifact_summary,
            "state_snapshot": state_summary,
            "curated_git": git_summary,
        }
    finally:
        if lease is not None:
            ws_sync.release_lock(lease)


def main() -> int:
    summary = run_job()
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
