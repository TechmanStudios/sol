"""
Comprehensive Verification Suite for SOL Engine Google Cloud Hosting & Runtime
=============================================================================
Covers:
  1. Sacred SHA256 verification (LF normalization, HEAD digests, tamper rejection)
  2. Stage-Execute-Archive `.tar.zst` workspace sync, Tar-Slip security, GCS CAS locks,
     stale-TTL lock eviction, and GCE Spot VM `SIGTERM` preemption flush (exit 143)
  3. BigQuery streaming sink (`insertId` deduplication, NaN/Inf sanitization, 500-row
     batching, incremental cursor, and 1:1 schema parity with Terraform tables)
  4. Curated GitHub writeback allowlist/denylist, Secret Manager PAT resolution, and
     end-to-end push + rebase against real local bare `git` repositories
  5. Unified `job_entrypoint.py` suites (including shadow `sovereign-burnin` & shards)
     and `sync_cloud_artifacts.py` local developer sync
  6. Scale-to-zero `dashboard_server` (`/healthz`, curated dashboards, WebSocket, idle pause)
  7. Keyless Vertex AI ADC LLM routing + automatic OAuth token refresh & OTLP telemetry
  8. YAML, PowerShell AST + `-DryRun`, and Terraform HCL / schema static validation
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import time
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
import yaml
import zstandard as zstd

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.analysis.sync_cloud_artifacts import CloudSyncConfig, sync_cloud_once
from tools.cloud import (
    CloudConfig,
    DEFAULT_EXPECTED_ENGINE_SHA256,
    DEFAULT_EXPECTED_GRAPH_SHA256,
    DOMAIN_SPECS,
    SACRED_ENGINE_REL_PATH,
    SACRED_GRAPH_REL_PATH,
    SUITE_TO_DOMAIN,
)
from tools.cloud.bigquery_sink import (
    BATCH_CHUNK_SIZE,
    BigQueryLedgerSink,
    compute_insert_id,
    serialize_dream_finding,
    serialize_exciton_snowball_row,
    serialize_experiment_record,
    serialize_llm_cost_row,
    serialize_rsi_fitness_row,
)
from tools.cloud.curated_git_push import (
    collect_curated_files,
    fetch_github_token,
    is_curated_path_allowed,
    push_curated_updates,
)
from tools.cloud.job_entrypoint import (
    SacredIntegrityError,
    compute_lf_sha256,
    run_job,
    verify_sacred_hashes,
)
from tools.cloud.workspace_sync import (
    EXIT_PREEMPTED,
    ArchiveSecurityError,
    LockContentionError,
    PreemptionCheckpointGuard,
    PreemptionInterrupt,
    WorkspaceSync,
    pack_tar_zst,
    unpack_tar_zst,
)


# =============================================================================
# Realistic In-Memory Fake GCS Client (Supports Generations & CAS Preconditions)
# =============================================================================


class FakePreconditionFailed(Exception):
    code = 412


class FakeNotFound(Exception):
    code = 404


class FakeBlobRef:
    def __init__(self, store: dict[tuple[str, str], dict[str, Any]], bucket: str, name: str):
        self._store = store
        self.bucket_name = bucket
        self.name = name
        rec = store.get((bucket, name))
        self.generation: int | None = rec["generation"] if rec else None
        self.updated: str = rec["updated"] if rec else ""

    def upload_from_string(
        self,
        data: str | bytes,
        content_type: str = "application/octet-stream",
        if_generation_match: int | None = None,
    ) -> None:
        key = (self.bucket_name, self.name)
        existing = self._store.get(key)
        current_gen = existing["generation"] if existing else 0
        if if_generation_match is not None and current_gen != if_generation_match:
            raise FakePreconditionFailed(
                f"412 Precondition Failed: expected gen={if_generation_match}, got {current_gen}"
            )
        new_gen = current_gen + 1
        raw = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        self._store[key] = {
            "bytes": raw,
            "content_type": content_type,
            "generation": new_gen,
            "updated": f"2026-11-13T12:00:{new_gen:02d}Z",
        }
        self.generation = new_gen

    def upload_from_filename(
        self, filename: str, content_type: str = "application/octet-stream"
    ) -> None:
        self.upload_from_string(Path(filename).read_bytes(), content_type=content_type)

    def download_as_text(self) -> str:
        key = (self.bucket_name, self.name)
        rec = self._store.get(key)
        if rec is None:
            raise FakeNotFound(f"404 Not Found: gs://{self.bucket_name}/{self.name}")
        self.generation = rec["generation"]
        return rec["bytes"].decode("utf-8")

    def download_to_filename(self, filename: str) -> None:
        key = (self.bucket_name, self.name)
        rec = self._store.get(key)
        if rec is None:
            raise FakeNotFound(f"404 Not Found: gs://{self.bucket_name}/{self.name}")
        self.generation = rec["generation"]
        Path(filename).write_bytes(rec["bytes"])

    def delete(self, if_generation_match: int | None = None) -> None:
        key = (self.bucket_name, self.name)
        rec = self._store.get(key)
        if rec is None:
            raise FakeNotFound(f"404 Not Found: gs://{self.bucket_name}/{self.name}")
        if if_generation_match is not None and rec["generation"] != if_generation_match:
            raise FakePreconditionFailed("412 Precondition Failed on delete")
        del self._store[key]


class FakeBucket:
    def __init__(self, store: dict[tuple[str, str], dict[str, Any]], name: str):
        self._store = store
        self.name = name

    def blob(self, object_name: str) -> FakeBlobRef:
        return FakeBlobRef(self._store, self.name, object_name)


class FakeGCSClient:
    def __init__(self) -> None:
        self.objects: dict[tuple[str, str], dict[str, Any]] = {}

    def bucket(self, name: str) -> FakeBucket:
        return FakeBucket(self.objects, name)

    def list_blobs(self, bucket_or_name: Any, prefix: str = "") -> list[FakeBlobRef]:
        bname = bucket_or_name.name if hasattr(bucket_or_name, "name") else str(bucket_or_name)
        matched = []
        for (bk, obj_name) in sorted(self.objects.keys()):
            if bk == bname and obj_name.startswith(prefix):
                matched.append(FakeBlobRef(self.objects, bk, obj_name))
        return matched


# =============================================================================
# 1. Sacred SHA256 Verification Tests
# =============================================================================


class TestSacredIntegrity:
    def test_real_repo_sacred_files_match_head_digests(self):
        hashes = verify_sacred_hashes(REPO_ROOT)
        assert hashes["sol_engine_sha256"] == DEFAULT_EXPECTED_ENGINE_SHA256
        assert hashes["default_graph_sha256"] == DEFAULT_EXPECTED_GRAPH_SHA256

    def test_crlf_and_lf_produce_identical_digest(self, tmp_path: Path):
        lf_file = tmp_path / "lf.py"
        crlf_file = tmp_path / "crlf.py"
        lf_file.write_bytes(b"line1\nline2\nline3\n")
        crlf_file.write_bytes(b"line1\r\nline2\r\nline3\r\n")
        assert compute_lf_sha256(lf_file) == compute_lf_sha256(crlf_file)

    def test_tampered_sacred_file_raises_integrity_error(self, tmp_path: Path):
        engine_path = tmp_path / SACRED_ENGINE_REL_PATH
        graph_path = tmp_path / SACRED_GRAPH_REL_PATH
        engine_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / SACRED_ENGINE_REL_PATH, engine_path)
        shutil.copy2(REPO_ROOT / SACRED_GRAPH_REL_PATH, graph_path)

        # Flip a single byte in sol_engine.py
        engine_path.write_bytes(engine_path.read_bytes() + b"\n# tampered\n")
        with pytest.raises(SacredIntegrityError, match="sol_engine.py SHA256 mismatch"):
            verify_sacred_hashes(tmp_path)

    def test_verify_only_cli_mode(self):
        cfg = CloudConfig(repo_root=REPO_ROOT)
        res = run_job(["--verify-only"], config=cfg)
        assert res["status"] == "verified"
        assert res["sacred_hashes"]["sol_engine_sha256"] == DEFAULT_EXPECTED_ENGINE_SHA256


# =============================================================================
# 2. Workspace Sync, Security Guards, GCS CAS Locks & Preemption Tests
# =============================================================================


def _build_malicious_tar_zst(archive_path: Path, member_name: str, sym: bool = False) -> None:
    cctx = zstd.ZstdCompressor(level=1)
    with archive_path.open("wb") as raw_out:
        with cctx.stream_writer(raw_out) as zst_out:
            with tarfile.open(fileobj=zst_out, mode="w|") as tar:
                info = tarfile.TarInfo(name=member_name)
                if sym:
                    info.type = tarfile.SYMTYPE
                    info.linkname = "/etc/passwd"
                    tar.addfile(info)
                else:
                    payload = b"malicious"
                    info.size = len(payload)
                    tar.addfile(info, io.BytesIO(payload))


class TestWorkspaceSyncAndLocks:
    def test_pack_and_unpack_roundtrip_and_missing_paths(self, tmp_path: Path):
        src = tmp_path / "src"
        (src / "data" / "rsi").mkdir(parents=True)
        (src / "data" / "rsi" / "_rsi_state.json").write_text('{"cycle": 7}', encoding="utf-8")
        (src / "solKnowledge" / "proof_packets").mkdir(parents=True)
        (src / "solKnowledge" / "proof_packets" / "p1.md").write_text("# Proof 1", encoding="utf-8")

        archive = tmp_path / "bundle.tar.zst"
        pack_res = pack_tar_zst(
            src,
            ["data/rsi/_rsi_state.json", "solKnowledge/proof_packets", "data/nonexistent_optional"],
            archive,
            metadata={"domain": "rsi"},
        )
        assert pack_res["file_count"] == 2
        assert archive.exists()

        dest = tmp_path / "dest"
        unpack_res = unpack_tar_zst(archive, dest)
        assert unpack_res["extracted_files"] == 2
        assert unpack_res["manifest"]["domain"] == "rsi"
        assert json.loads((dest / "data" / "rsi" / "_rsi_state.json").read_text(encoding="utf-8")) == {
            "cycle": 7
        }
        assert (dest / "solKnowledge" / "proof_packets" / "p1.md").read_text(encoding="utf-8") == "# Proof 1"

    @pytest.mark.parametrize(
        ("bad_member", "is_sym"),
        [
            ("../../outside.txt", False),
            ("/etc/shadow", False),
            ("C:/Windows/system.ini", False),
            ("data/evil_symlink", True),
        ],
    )
    def test_unpack_rejects_path_traversal_and_symlinks(
        self, tmp_path: Path, bad_member: str, is_sym: bool
    ):
        archive = tmp_path / "evil.tar.zst"
        _build_malicious_tar_zst(archive, bad_member, sym=is_sym)
        with pytest.raises(ArchiveSecurityError):
            unpack_tar_zst(archive, tmp_path / "out")

    def test_pack_rejects_parent_traversal(self, tmp_path: Path):
        with pytest.raises(ArchiveSecurityError):
            pack_tar_zst(tmp_path, ["../escape.txt"], tmp_path / "out.tar.zst")

    def test_gcs_lock_contention_stale_eviction_and_owner_check(self, tmp_path: Path):
        gcs = FakeGCSClient()
        cfg = CloudConfig(
            project_id="test-proj",
            state_bucket="test-state",
            artifact_bucket="test-artifacts",
            repo_root=tmp_path,
            lock_ttl_sec=600,
        )
        worker_a = WorkspaceSync(cfg, storage_client=gcs, owner_id="worker-A")
        worker_b = WorkspaceSync(cfg, storage_client=gcs, owner_id="worker-B")

        lease_a = worker_a.acquire_lock("sol-core", run_id="run-1")
        assert lease_a is not None
        assert lease_a.generation == 1

        # Active lock blocks worker B
        with pytest.raises(LockContentionError):
            worker_b.acquire_lock("sol-core", run_id="run-2", max_attempts=2, retry_sleep_sec=0.01)

        # Worker B cannot release Worker A's lock
        fake_foreign_lease = WorkspaceSync(cfg, storage_client=gcs, owner_id="worker-B")
        assert worker_b.release_lock(
            lease_a.__class__(
                bucket_name="test-state",
                object_name="locks/sol-core.json",
                owner_id="worker-B",
                run_id="run-2",
                generation=lease_a.generation,
                expires_at=lease_a.expires_at,
            )
        ) is False

        # Expire Worker A's lock TTL -> Worker B automatically evicts via CAS & acquires
        expired_payload = json.loads(gcs.bucket("test-state").blob("locks/sol-core.json").download_as_text())
        expired_payload["expires_at"] = time.time() - 10.0
        gcs.objects[("test-state", "locks/sol-core.json")]["bytes"] = json.dumps(expired_payload).encode("utf-8")

        lease_b = worker_b.acquire_lock("sol-core", run_id="run-2", max_attempts=2, retry_sleep_sec=0.01)
        assert lease_b is not None
        assert lease_b.owner_id == "worker-B"
        assert worker_b.release_lock(lease_b) is True
        assert ("test-state", "locks/sol-core.json") not in gcs.objects

    def test_spot_preemption_guard_flushes_checkpoint_and_releases_lock(self, tmp_path: Path):
        gcs = FakeGCSClient()
        (tmp_path / "data").mkdir(parents=True)
        (tmp_path / "data" / "memory_graph.json").write_text('{"nodes": [1, 2, 3]}', encoding="utf-8")

        cfg = CloudConfig(
            project_id="test-proj",
            state_bucket="test-state",
            artifact_bucket="test-artifacts",
            repo_root=tmp_path,
        )
        sync = WorkspaceSync(cfg, storage_client=gcs, owner_id="spot-vm-1")
        sync.acquire_lock("sol-core", run_id="soak-8h")

        callback_signals: list[int] = []
        with pytest.raises(PreemptionInterrupt) as exc_info:
            with PreemptionCheckpointGuard(
                sync,
                domain="core",
                run_id="soak-8h",
                source_root=tmp_path,
                on_preempt=lambda sig: callback_signals.append(sig),
            ) as guard:
                guard.handle_signal(signal.SIGTERM)

        assert exc_info.value.exit_code == EXIT_PREEMPTED == 143
        assert callback_signals == [signal.SIGTERM]
        # Primary state snapshot + dedicated preempted checkpoint both uploaded
        assert ("test-state", "snapshots/core_state.tar.zst") in gcs.objects
        assert ("test-state", "checkpoints/core/soak-8h_preempted.tar.zst") in gcs.objects
        # Lock released cleanly so replacement Spot VM can resume immediately
        assert ("test-state", "locks/sol-core.json") not in gcs.objects


# =============================================================================
# 3. BigQuery Ledger Sink & Terraform Schema Parity Tests
# =============================================================================


class FakeBQClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, list[dict[str, Any]], list[str]]] = []

    def insert_rows_json(
        self, table: str, json_rows: list[dict[str, Any]], row_ids: list[str] | None = None
    ) -> list[Any]:
        # Strictly verify RFC 8259 JSON compliance (rejects NaN / Infinity)
        json.dumps(json_rows, allow_nan=False)
        self.calls.append((table, list(json_rows), list(row_ids or [])))
        return []


class TestBigQuerySink:
    def test_nan_infinity_sanitization_and_terraform_schema_parity(self):
        main_tf = (REPO_ROOT / "deploy" / "gcp" / "terraform" / "main.tf").read_text(encoding="utf-8")

        samples = {
            "experiment_records": serialize_experiment_record(
                {
                    "experiment": "self-train",
                    "source": "gcp-cloud",
                    "mode": "overnight",
                    "run_id": "run-001",
                    "generation": 2,
                    "accepted": True,
                    "metrics": {"delta_anchor": float("nan"), "delta_full": 0.042, "inf_val": float("inf")},
                    "reason": "improved_anchor",
                    "knowledge_domains": ["waveguide"],
                }
            ),
            "dream_findings": serialize_dream_finding(
                {
                    "finding_class": "attractor_shift",
                    "finding_id": "df-01",
                    "description": "Stable basin",
                    "nights": ["2026-11-12", "2026-11-13"],
                    "metrics": {"stability": -float("inf")},
                    "is_stable": True,
                    "promote_to_canonical": False,
                }
            ),
            "llm_costs": serialize_llm_cost_row(
                {
                    "timestamp": "2026-11-13T10:00:00Z",
                    "model": "google/gemini-4-carbon",
                    "role": "primary",
                    "task": "hypothesis",
                    "input_tokens": 500,
                    "output_tokens": 200,
                    "cost_usd": 0.0012,
                    "latency_sec": float("nan"),
                    "success": True,
                }
            ),
            "rsi_fitness": serialize_rsi_fitness_row(
                {
                    "timestamp": "2026-11-13T10:05:00Z",
                    "cycle_id": 4,
                    "mode": "persistent",
                    "post": {"fitness": 0.91},
                    "delta": {"fitness": 0.03},
                    "experiments_executed": 3,
                    "open_questions": 2,
                },
                run_id="rsi-run-1",
            ),
            "exciton_snowball": serialize_exciton_snowball_row(
                {
                    "timestamp": "2026-11-13T10:10:00Z",
                    "tier": "pulse",
                    "regime": "coherent",
                    "size": "medium",
                    "seed": 149,
                    "cycles": 12,
                    "paper_trigger": "none",
                    "coupling_posture": "balanced",
                    "best_score": 0.88,
                }
            ),
        }

        for table_name, (ins_id, row) in samples.items():
            assert len(ins_id) == 32
            # Must be strictly valid JSON with no NaN/Inf
            encoded = json.dumps(row, allow_nan=False)
            assert "NaN" not in encoded and "Infinity" not in encoded

            # Extract the matching google_bigquery_table block in Terraform main.tf
            pattern = rf'resource\s+"google_bigquery_table"\s+"{table_name}"\s*\{{(.*?)\n\}}'
            match = re.search(pattern, main_tf, re.S)
            assert match is not None, f"Missing Terraform table resource for {table_name}"
            tf_cols = set(re.findall(r'name\s*=\s*"([^"]+)"', match.group(1)))
            assert set(row.keys()) == tf_cols, f"Column mismatch between Python & Terraform on {table_name}"

    def test_batch_deduplication_chunking_and_incremental_cursor(self, tmp_path: Path):
        bq = FakeBQClient()
        cfg = CloudConfig(project_id="sol-gcp", bq_dataset="sol_telemetry", repo_root=tmp_path)
        sink = BigQueryLedgerSink(cfg, bq_client=bq)

        # 620 rows + 30 exact duplicates -> 620 unique rows -> 2 chunks (500 + 120)
        rows = [
            serialize_llm_cost_row(
                {
                    "timestamp": f"2026-11-13T00:{i // 60:02d}:{i % 60:02d}Z",
                    "model": "google/gemini-4-neon",
                    "role": "primary",
                    "task": f"t-{i}",
                    "input_tokens": i,
                    "output_tokens": 10,
                    "cost_usd": 0.0001,
                    "success": True,
                }
            )
            for i in range(620)
        ]
        res = sink.stream_prepared_rows("llm_costs", rows + rows[:30])
        assert res["inserted"] == 620
        assert len(bq.calls) == 2
        assert len(bq.calls[0][1]) == BATCH_CHUNK_SIZE
        assert len(bq.calls[1][1]) == 120

        # Test incremental workspace sync cursor
        bq.calls.clear()
        rsi_dir = tmp_path / "data" / "rsi"
        rsi_dir.mkdir(parents=True)
        cost_jsonl = rsi_dir / "llm_cost_ledger.jsonl"
        cost_jsonl.write_text(
            json.dumps({"timestamp": "2026-11-13T01:00:00Z", "model": "m1", "success": True}) + "\n",
            encoding="utf-8",
        )

        first = sink.sync_workspace_ledgers(tmp_path, run_id="r1")
        assert first["llm_costs"]["inserted"] == 1

        # Re-sync without file changes -> 0 new rows streamed
        second = sink.sync_workspace_ledgers(tmp_path, run_id="r1")
        assert "llm_costs" not in second

        # Append 2 new entries -> only 2 new rows streamed
        with cost_jsonl.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"timestamp": "2026-11-13T01:01:00Z", "model": "m1", "success": True}) + "\n")
            f.write(json.dumps({"timestamp": "2026-11-13T01:02:00Z", "model": "m2", "success": True}) + "\n")
        third = sink.sync_workspace_ledgers(tmp_path, run_id="r1")
        assert third["llm_costs"]["inserted"] == 2


# =============================================================================
# 4. Curated Git Push (Allowlist/Denylist + Real Bare Git Repo Push & Rebase)
# =============================================================================


def _git(args: list[str], cwd: Path) -> None:
    subprocess.run(args, cwd=str(cwd), check=True, capture_output=True, text=True)


def _init_seeded_bare_repo(base_dir: Path, name: str, seed_rel: str) -> str:
    bare_dir = base_dir / f"{name}.git"
    seed_work = base_dir / f"{name}_seed"
    bare_dir.mkdir(parents=True)
    seed_work.mkdir(parents=True)
    _git(["git", "init", "--bare", "--initial-branch=main"], bare_dir)
    _git(["git", "init", "--initial-branch=main"], seed_work)
    _git(["git", "config", "user.name", "seed"], seed_work)
    _git(["git", "config", "user.email", "seed@example.com"], seed_work)
    seed_file = seed_work / seed_rel
    seed_file.parent.mkdir(parents=True, exist_ok=True)
    seed_file.write_text("initial\n", encoding="utf-8")
    _git(["git", "add", "."], seed_work)
    _git(["git", "commit", "-m", "initial seed"], seed_work)
    bare_uri = bare_dir.resolve().as_uri()
    _git(["git", "remote", "add", "origin", bare_uri], seed_work)
    _git(["git", "push", "origin", "main"], seed_work)
    return bare_uri


class TestCuratedGitPush:
    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("solKnowledge/proof_packets/pkt_01.md", True),
            ("solKnowledge/proof_packets/2026/pkt_02.json", True),
            ("solKnowledge/consolidated/basin_summary.md", True),
            ("solKnowledge/working/dream_findings_candidates.md", True),
            ("data/experiment_ledger/ledger.md", True),
            ("data/experiment_ledger/dream_ledger.md", True),
            ("Frontier_OS/Exciton-MoA/working_data/snowball/latest_report.md", True),
            # Strictly denied paths:
            ("data/experiment_ledger/records.json", False),
            ("data/cortex_sessions/sess_01/trace.json", False),
            ("data/sol_self_train_runs/run_01/summary.json", False),
            ("data/rsi/_rsi_state.json", False),
            ("Frontier_OS/Exciton-MoA/working_data/snowball/state.json", False),
            ("Frontier_OS/Exciton-MoA/working_data/snowball/runs/r1/out.json", False),
            (".env", False),
            ("../outside.md", False),
            ("solKnowledge/working/unpromoted_scratch.md", False),
        ],
    )
    def test_allowlist_and_denylist_enforcement(self, path: str, expected: bool):
        assert is_curated_path_allowed(path) is expected

    def test_secret_manager_token_fetch(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.delenv("SOL_GITHUB_PAT", raising=False)
        monkeypatch.delenv("GITHUB_PAT", raising=False)
        mock_sm = MagicMock()
        mock_sm.access_secret_version.return_value.payload.data = b"  ghp_secret_token_123 \n"
        cfg = CloudConfig(project_id="my-proj", github_token_secret="sol-github-pat")
        tok = fetch_github_token(cfg, secret_client=mock_sm)
        assert tok == "ghp_secret_token_123"
        mock_sm.access_secret_version.assert_called_once_with(
            request={"name": "projects/my-proj/secrets/sol-github-pat/versions/latest"}
        )

    def test_real_git_end_to_end_dual_repo_push_and_idempotency(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ):
        sol_bare_uri = _init_seeded_bare_repo(tmp_path, "sol_remote", "README.md")
        frontier_bare_uri = _init_seeded_bare_repo(
            tmp_path, "frontier_remote", "Exciton-MoA/README.md"
        )

        ws = tmp_path / "workspace"
        # Allowed curated outputs:
        (ws / "solKnowledge" / "proof_packets").mkdir(parents=True)
        (ws / "solKnowledge" / "proof_packets" / "packet_alpha.md").write_text(
            "# Alpha Proof\nVerified.", encoding="utf-8"
        )
        (ws / "data" / "experiment_ledger").mkdir(parents=True)
        (ws / "data" / "experiment_ledger" / "ledger.md").write_text(
            "# Experiment Ledger\n| Run | Accepted |\n", encoding="utf-8"
        )
        # Oversized >2 MiB file inside allowlisted dir must be skipped!
        (ws / "solKnowledge" / "proof_packets" / "huge_dump.md").write_bytes(
            b"x" * (2 * 1024 * 1024 + 64)
        )
        # Forbidden raw output must NEVER be pushed!
        (ws / "data" / "cortex_sessions" / "s1").mkdir(parents=True)
        (ws / "data" / "cortex_sessions" / "s1" / "raw.json").write_text("{}", encoding="utf-8")
        # Submodule curated report:
        (ws / "Frontier_OS" / "Exciton-MoA" / "working_data" / "snowball").mkdir(parents=True)
        (ws / "Frontier_OS" / "Exciton-MoA" / "working_data" / "snowball" / "latest_report.md").write_text(
            "# Snowball Pulse\nScore: 0.91\n", encoding="utf-8"
        )

        monkeypatch.setenv("SOL_GITHUB_PAT", "dummy-local-token")
        cfg = CloudConfig(
            project_id="test-proj",
            repo_root=ws,
            enable_curated_git_push=True,
            github_repo=sol_bare_uri,
            exciton_github_repo=frontier_bare_uri,
            github_branch="main",
        )

        candidates = collect_curated_files(ws)
        assert "solKnowledge/proof_packets/huge_dump.md" not in candidates
        assert "data/cortex_sessions/s1/raw.json" not in candidates

        push_res = push_curated_updates(cfg, workspace_root=ws, suite="pipeline", run_id="r-101")
        assert push_res["pushed"] is True
        assert len(push_res["results"]) == 2

        # Clone both bare repos to verify committed contents
        verify_sol = tmp_path / "verify_sol"
        verify_frontier = tmp_path / "verify_frontier"
        _git(["git", "clone", sol_bare_uri, str(verify_sol)], tmp_path)
        _git(["git", "clone", frontier_bare_uri, str(verify_frontier)], tmp_path)

        assert (verify_sol / "solKnowledge" / "proof_packets" / "packet_alpha.md").exists()
        assert (verify_sol / "data" / "experiment_ledger" / "ledger.md").exists()
        assert not (verify_sol / "solKnowledge" / "proof_packets" / "huge_dump.md").exists()
        assert not (verify_sol / "data" / "cortex_sessions").exists()
        assert (
            verify_frontier / "Exciton-MoA" / "working_data" / "snowball" / "latest_report.md"
        ).exists()

        # Second push with identical content is a clean no-op
        second_res = push_curated_updates(cfg, workspace_root=ws, suite="pipeline", run_id="r-102")
        assert second_res["pushed"] is False

    def test_real_git_rebase_retry_on_concurrent_upstream_commit(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ):
        from tools.cloud.curated_git_push import _default_git_runner

        sol_bare_uri = _init_seeded_bare_repo(tmp_path, "rebase_remote", "README.md")
        ws = tmp_path / "ws"
        (ws / "solKnowledge" / "proof_packets").mkdir(parents=True)
        (ws / "solKnowledge" / "proof_packets" / "pkt_rebase.md").write_text(
            "# Rebase Test\n", encoding="utf-8"
        )

        # Simulate a concurrent commit landing on origin/main right before our first push!
        injected_race = False

        def racing_git_runner(args: list[str], cwd: Path | None = None):
            nonlocal injected_race
            if "push" in args and not injected_race:
                injected_race = True
                other_clone = tmp_path / "concurrent_writer"
                _git(["git", "clone", sol_bare_uri, str(other_clone)], tmp_path)
                _git(["git", "config", "user.name", "other"], other_clone)
                _git(["git", "config", "user.email", "other@example.com"], other_clone)
                (other_clone / "CONCURRENT.md").write_text("upstream change\n", encoding="utf-8")
                _git(["git", "add", "."], other_clone)
                _git(["git", "commit", "-m", "concurrent upstream commit"], other_clone)
                _git(["git", "push", "origin", "main"], other_clone)
            return _default_git_runner(args, cwd)

        monkeypatch.setenv("SOL_GITHUB_PAT", "dummy-local-token")
        cfg = CloudConfig(
            project_id="test-proj",
            repo_root=ws,
            enable_curated_git_push=True,
            github_repo=sol_bare_uri,
            exciton_github_repo="",
            github_branch="main",
        )
        res = push_curated_updates(
            cfg,
            workspace_root=ws,
            suite="rsi",
            run_id="r-race",
            runner=racing_git_runner,
        )
        assert res["pushed"] is True
        assert res["results"][0]["attempts"] == 2


# =============================================================================
# 5. Unified Job Entrypoint, Sovereign Burn-In & Cloud Artifact Sync Tests
# =============================================================================


class TestJobEntrypointAndArtifactSync:
    def _stage_minimal_repo(self, root: Path) -> None:
        for rel in (SACRED_ENGINE_REL_PATH, SACRED_GRAPH_REL_PATH):
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, dst)

    def test_shadow_sovereign_burnin_runs_end_to_end_and_uploads_bundles(self, tmp_path: Path):
        # Sovereign burn-in imports real modules from REPO_ROOT/tools/sol-core & tools/sol-rsi
        gcs = FakeGCSClient()
        bq = FakeBQClient()
        out_run_id = "pytest-shadow-burnin"
        target_out = REPO_ROOT / "data" / "sovereign_burnin" / out_run_id
        try:
            cfg = CloudConfig(
                project_id="test-proj",
                state_bucket="test-state",
                artifact_bucket="test-artifacts",
                bq_dataset="sol_telemetry",
                repo_root=REPO_ROOT,
                enable_curated_git_push=False,
            )
            sync = WorkspaceSync(cfg, storage_client=gcs, owner_id="burnin-worker")
            sink = BigQueryLedgerSink(cfg, bq_client=bq)

            res = run_job(
                [
                    "--suite",
                    "sovereign-burnin",
                    "--run-id",
                    out_run_id,
                    "--cycles",
                    "2",
                    "--skip-ledger",
                    "--skip-bigquery",
                    "--skip-git-push",
                ],
                config=cfg,
                sync=sync,
                bq_sink=sink,
            )
            assert res["status"] == "ok"
            burnin = res["execution"]["burnin_summary"]
            assert burnin["mode"] == "shadow"
            assert burnin["allow_production_execution"] is False
            assert burnin["ledger_valid"] is True
            assert burnin["success"] is True
            assert res["artifact_bundle"]["uploaded"] is True
            assert ("test-state", "locks/sol-core.json") not in gcs.objects
        finally:
            if target_out.exists():
                shutil.rmtree(target_out, ignore_errors=True)

    def test_parallel_sweep_shard_uses_shard_lock_and_skips_shared_state_overwrite(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ):
        self._stage_minimal_repo(tmp_path)
        gcs = FakeGCSClient()
        cfg = CloudConfig(
            project_id="test-proj",
            state_bucket="test-state",
            artifact_bucket="test-artifacts",
            repo_root=tmp_path,
        )
        sync = WorkspaceSync(cfg, storage_client=gcs)
        recorded_cmds: list[list[str]] = []

        monkeypatch.setenv("CLOUD_RUN_TASK_INDEX", "3")
        monkeypatch.setenv("CLOUD_RUN_TASK_COUNT", "8")

        res = run_job(
            [
                "--suite",
                "sweep-shard",
                "--run-id",
                "sweep-alpha",
                "--generations",
                "2",
                "--skip-bigquery",
                "--skip-git-push",
            ],
            config=cfg,
            sync=sync,
            cmd_runner=lambda cmd, cwd: recorded_cmds.append(cmd),
        )
        assert res["execution"]["effective_run_id"] == "sweep-alpha-shard-003-of-008"
        assert len(recorded_cmds) == 1
        assert "sweep-alpha-shard-003-of-008" in recorded_cmds[0]
        # Parallel shards upload per-shard artifact bundle without clobbering shared core_state.tar.zst
        assert res["artifact_bundle"]["uploaded"] is True
        assert res["state_snapshot"] == {}

    def test_post_run_sacred_tamper_aborts_before_uploading_poisoned_state(self, tmp_path: Path):
        self._stage_minimal_repo(tmp_path)
        gcs = FakeGCSClient()
        cfg = CloudConfig(
            project_id="test-proj",
            state_bucket="test-state",
            artifact_bucket="test-artifacts",
            repo_root=tmp_path,
        )
        sync = WorkspaceSync(cfg, storage_client=gcs)

        def rogue_workload(cmd: list[str], cwd: Path) -> None:
            eng = tmp_path / SACRED_ENGINE_REL_PATH
            eng.write_bytes(eng.read_bytes() + b"\n# rogue mutation\n")

        with pytest.raises(SacredIntegrityError):
            run_job(
                ["--suite", "pipeline", "--run-id", "rogue-run"],
                config=cfg,
                sync=sync,
                cmd_runner=rogue_workload,
            )

        # Poisoned state was NEVER uploaded, and lock WAS released in finally!
        assert ("test-state", "snapshots/core_state.tar.zst") not in gcs.objects
        assert ("test-state", "locks/sol-core.json") not in gcs.objects

    def test_sync_cloud_artifacts_downloads_unpacks_and_deduplicates(self, tmp_path: Path):
        gcs = FakeGCSClient()
        producer_ws = tmp_path / "producer"
        st_run = producer_ws / "data" / "sol_self_train_runs" / "gcp-cloud" / "overnight" / "run-77"
        st_run.mkdir(parents=True)
        (st_run / "summary.json").write_text('{"accepted": true}', encoding="utf-8")

        prod_cfg = CloudConfig(
            project_id="test-proj",
            state_bucket="test-state",
            artifact_bucket="test-artifacts",
            repo_root=producer_ws,
        )
        WorkspaceSync(prod_cfg, storage_client=gcs).upload_artifact_bundle(
            "core", "run-77", source_root=producer_ws, date_prefix="2026-11-13"
        )

        local_repo = tmp_path / "consumer"
        sync_cfg = CloudSyncConfig(
            project_id="test-proj",
            artifact_bucket="test-artifacts",
            state_bucket="test-state",
            domain="core",
            limit=5,
            pull_state=False,
            archive_root=local_repo / "data" / "pipeline_runs" / "gcp_artifacts",
            self_train_root=local_repo / "data" / "sol_self_train_runs",
            state_path=local_repo / "data" / "pipeline_runs" / "cloud_artifact_sync_state.json",
            skip_ledgers=True,
            force_redownload=False,
            stop_flag_path=local_repo / "stop.flag",
        )

        first = sync_cloud_once(sync_cfg, repo_root=local_repo, storage_client=gcs)
        assert first["downloaded_bundles"] == 1
        assert first["self_train_ingested"] == 1
        assert (
            local_repo / "data" / "sol_self_train_runs" / "gcp-cloud" / "overnight" / "run-77" / "summary.json"
        ).exists()

        # Repeat sync skips already-downloaded object#generation
        second = sync_cloud_once(sync_cfg, repo_root=local_repo, storage_client=gcs)
        assert second["downloaded_bundles"] == 0


# =============================================================================
# 6. Dashboard Server Scale-to-Zero, Curated Views & WebSocket Tests
# =============================================================================


class TestDashboardServerCloud:
    def test_healthz_curated_dashboards_and_websocket(self):
        from fastapi.testclient import TestClient
        import tools.dashboard_server.server as srv

        with TestClient(srv.app) as client:
            r_health = client.get("/healthz")
            assert r_health.status_code == 200
            assert r_health.json()["status"] == "ok"

            r_list = client.get("/dashboards")
            assert r_list.status_code == 200
            dashboards = r_list.json()["dashboards"]
            assert "v3.8" in dashboards
            assert "agent-architecture" in dashboards

            for alias in ("live", "v3.8", "v3.7.2", "combined", "agent-architecture", "micro-architecture"):
                resp = client.get(f"/dashboards/{alias}")
                assert resp.status_code == 200, f"Failed serving /dashboards/{alias}"
                assert "html" in resp.headers.get("content-type", "").lower()

            assert client.get("/dashboards/does-not-exist").status_code == 404

            r_tel = client.post(
                "/api/telemetry",
                json={
                    "spans": [{"name": "step_1", "context": {"trace_id": "a" * 32, "span_id": "b" * 16}}],
                    "metrics": [{"name": "sol.energy", "data_points": [{"time_unix_nano": 1_000_000_000, "value": 1.5}]}],
                },
            )
            assert r_tel.status_code == 200

            with client.websocket_connect("/ws") as ws:
                init_msg = ws.receive_json()
                assert init_msg["type"] == "init"
                ws.send_text(json.dumps({"type": "ping"}))
                saw_pong = False
                for _ in range(15):
                    msg = ws.receive_json()
                    if msg.get("type") == "pong":
                        saw_pong = True
                        break
                    assert msg.get("type") == "telemetry"
                assert saw_pong is True

    def test_idle_auto_pause_cancels_simulation_loop(self):
        import tools.dashboard_server.server as srv

        async def _exercise_pause():
            srv.manager.active_connections.clear()
            srv.touch_activity(100.0)
            assert srv.should_auto_pause(250.0, idle_timeout_sec=300.0) is False
            assert srv.should_auto_pause(405.0, idle_timeout_sec=300.0) is True

            async def _dummy_loop():
                await asyncio.sleep(60)

            srv.standalone_active = True
            srv.auto_paused = False
            srv.standalone_task = asyncio.create_task(_dummy_loop())

            paused = await srv.pause_standalone_if_idle(405.0, idle_timeout_sec=300.0)
            assert paused is True
            assert srv.standalone_active is False
            assert srv.auto_paused is True
            assert srv.standalone_task is None

        asyncio.run(_exercise_pause())


# =============================================================================
# 7. Vertex AI Keyless ADC Routing & Headless Telemetry Tests
# =============================================================================


class TestVertexLlmAndTelemetry:
    def test_vertex_endpoint_and_auto_refreshing_adc_tokens(self, monkeypatch: pytest.MonkeyPatch):
        import client as llm_client
        from config import PROVIDERS, resolve_vertex_endpoint

        assert "vertex" in PROVIDERS
        assert (
            resolve_vertex_endpoint("sol-prod", "global")
            == "https://aiplatform.googleapis.com/v1/projects/sol-prod/locations/global/endpoints/openapi"
        )
        assert (
            resolve_vertex_endpoint("sol-prod", "us-central1")
            == "https://us-central1-aiplatform.googleapis.com/v1/projects/sol-prod/locations/us-central1/endpoints/openapi"
        )
        assert (
            llm_client._normalize_model_id_for_provider("gemini-4-carbon", "vertex")
            == "google/gemini-4-carbon"
        )

        monkeypatch.setenv("SOL_LLM_PROVIDER", "vertex")
        monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "sol-prod")
        monkeypatch.setenv("GOOGLE_CLOUD_LOCATION", "global")

        class FakeCreds:
            def __init__(self) -> None:
                self.token = "ya29.initial_token"
                self.valid = True
                self.expired = False
                self.refresh_calls = 0

            def refresh(self, _req: Any) -> None:
                self.refresh_calls += 1
                self.token = f"ya29.refreshed_{self.refresh_calls}"
                self.valid = True
                self.expired = False

        fake_creds = FakeCreds()
        fake_openai_instance = MagicMock()

        with (
            patch("google.auth.default", return_value=(fake_creds, "sol-prod")),
            patch("google.auth.transport.requests.Request", return_value=MagicMock()),
            patch("openai.OpenAI", return_value=fake_openai_instance) as mock_openai_cls,
        ):
            llm = llm_client.SolLLM(verbose=False)
            c1 = llm._get_client_for_model("primary")
            assert c1 is fake_openai_instance
            mock_openai_cls.assert_called_once_with(
                base_url="https://aiplatform.googleapis.com/v1/projects/sol-prod/locations/global/endpoints/openapi",
                api_key="ya29.initial_token",
                max_retries=0,
                timeout=300.0,
            )

            # Simulate 60-minute OAuth token expiry mid-soak -> automatic refresh updates client.api_key!
            fake_creds.expired = True
            c2 = llm._get_client_for_model("primary")
            assert fake_creds.refresh_calls == 1
            assert c2.api_key == "ya29.refreshed_1"

    def test_headless_telemetry_skips_localhost_and_supports_local_sink_and_gcp_adc(
        self, monkeypatch: pytest.MonkeyPatch
    ):
        import telemetry

        monkeypatch.delenv("SOL_TELEMETRY_ENDPOINT", raising=False)
        monkeypatch.delenv("SOL_GCP_TELEMETRY", raising=False)
        monkeypatch.setenv("SOL_TELEMETRY_ENABLED", "true")

        captured_spans: list[dict[str, Any]] = []
        telemetry.reset_telemetry_for_testing()
        telemetry.register_local_sink(lambda spans: captured_spans.extend(spans), None)
        try:
            with patch("urllib.request.urlopen") as mock_urlopen:
                telemetry.init_telemetry("pytest-sol")
                with telemetry.trace_span("test_op", {"step": 1}):
                    pass
                # Must NEVER attempt HTTP POST to unbound localhost:8000!
                mock_urlopen.assert_not_called()
            if telemetry.HAS_OPENTELEMETRY:
                assert any(s["name"] == "test_op" for s in captured_spans)
        finally:
            telemetry.clear_local_sink()
            telemetry.reset_telemetry_for_testing()

        # Verify GCP OTLP ADC session injects Bearer token + x-goog-user-project
        monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "sol-gcp-proj")
        fake_creds = MagicMock(valid=True, expired=False, token="ya29.otlp_token")
        with (
            patch("google.auth.default", return_value=(fake_creds, "sol-gcp-proj")),
            patch("google.auth.transport.requests.Request", return_value=MagicMock()),
        ):
            session, headers = telemetry.build_gcp_adc_session()
            assert headers["x-goog-user-project"] == "sol-gcp-proj"
            dummy_req = MagicMock(headers={})
            session.auth(dummy_req)
            assert dummy_req.headers["Authorization"] == "Bearer ya29.otlp_token"
            assert dummy_req.headers["x-goog-user-project"] == "sol-gcp-proj"


# =============================================================================
# 8. Deployment YAML, PowerShell AST / DryRun, and Terraform Static Validation
# =============================================================================


class TestCloudDeploymentConfigs:
    def test_yaml_configs_parse_cleanly_and_preserve_invariants(self):
        cb = yaml.safe_load((REPO_ROOT / "deploy" / "gcp" / "cloudbuild.yaml").read_text(encoding="utf-8"))
        # 3 targets * 2 tags (:${_TAG} and :latest) = 6 pushed image URIs
        assert len(cb["images"]) == 6

        wf_path = REPO_ROOT / "deploy" / "gcp" / "workflows" / "sol_dispatcher.yaml"
        wf = yaml.safe_load(wf_path.read_text(encoding="utf-8"))
        assert "main" in wf and "steps" in wf["main"]
        wf_raw = wf_path.read_text(encoding="utf-8")
        # Verify Cloud Run LRO connector timeout & GCS CAS generation lock are present
        assert "connector_params:" in wf_raw
        assert "ifGenerationMatch:" in wf_raw

        gha = yaml.safe_load(
            (REPO_ROOT / ".github" / "workflows" / "sol-gcp-dispatch.yml").read_text(encoding="utf-8")
        )
        assert "dispatch-to-gcp" in gha["jobs"]

        # Ensure internal attribution env var never leaked into repository files
        for p in (
            REPO_ROOT / "deploy" / "gcp" / "cloudbuild.yaml",
            wf_path,
            REPO_ROOT / ".github" / "workflows" / "sol-gcp-dispatch.yml",
            REPO_ROOT / "deploy" / "gcp" / "scripts" / "deploy_all.ps1",
            REPO_ROOT / "deploy" / "gcp" / "scripts" / "dispatch_job.ps1",
        ):
            assert "CLOUDSDK_METRICS_REQUEST_ATTRIBUTION" not in p.read_text(encoding="utf-8")

    def test_terraform_hcl_variables_braces_and_suite_coverage(self):
        tf_dir = REPO_ROOT / "deploy" / "gcp" / "terraform"
        tf_files = sorted(tf_dir.glob("*.tf"))
        assert len(tf_files) == 4

        declared_vars: set[str] = set()
        referenced_vars: set[str] = set()

        for tf in tf_files:
            text = tf.read_text(encoding="utf-8")
            # Balanced braces check
            assert text.count("{") == text.count("}"), f"Unbalanced braces in {tf.name}"
            declared_vars.update(re.findall(r'variable\s+"([^"]+)"', text))
            referenced_vars.update(re.findall(r"\bvar\.([A-Za-z0-9_]+)\b", text))

        undeclared = referenced_vars - declared_vars
        assert not undeclared, f"Undeclared Terraform var references: {undeclared}"

        # Every scheduled suite in main.tf must exist in SUITE_TO_DOMAIN
        main_tf = (tf_dir / "main.tf").read_text(encoding="utf-8")
        scheduled_suites = set(re.findall(r'suite\s*=\s*"([^"]+)"', main_tf))
        assert scheduled_suites.issubset(set(SUITE_TO_DOMAIN.keys()))
        assert len(scheduled_suites) >= 16

    def test_powershell_scripts_parse_ast_and_execute_dry_run(self):
        pwsh = shutil.which("pwsh") or shutil.which("powershell")
        if not pwsh:
            pytest.skip("PowerShell binary not available on host")

        for script_rel, dry_args in [
            (
                "deploy/gcp/scripts/deploy_all.ps1",
                ["-ProjectId", "demo-sol-proj", "-EnableDirectIap:$false", "-DryRun"],
            ),
            (
                "deploy/gcp/scripts/dispatch_job.ps1",
                ["-ProjectId", "demo-sol-proj", "-Suite", "self-train", "-Tier", "spot_batch", "-BudgetHours", "6", "-DryRun"],
            ),
        ]:
            script_path = REPO_ROOT / script_rel
            ast_cmd = (
                f"$tokens = $null; $errors = $null; "
                f"[void][System.Management.Automation.Language.Parser]::ParseFile('{script_path}', [ref]$tokens, [ref]$errors); "
                f"if ($errors.Count -gt 0) {{ $errors | ForEach-Object {{ Write-Error $_.ToString() }}; exit 1 }}"
            )
            proc_ast = subprocess.run([pwsh, "-NoProfile", "-Command", ast_cmd], capture_output=True, text=True)
            assert proc_ast.returncode == 0, f"AST parse failed on {script_rel}: {proc_ast.stderr}"

            proc_dry = subprocess.run(
                [pwsh, "-NoProfile", "-File", str(script_path), *dry_args],
                capture_output=True,
                text=True,
            )
            assert proc_dry.returncode == 0, f"-DryRun failed on {script_rel}: {proc_dry.stderr}\n{proc_dry.stdout}"
            assert "[DryRun]" in proc_dry.stdout


# =============================================================================
# 9. Adversarial Regression Tests (NVMe Symlinks, Real Ledgers, Workflows AST)
# =============================================================================


class TestAdversarialCloudRegressions:
    def test_gitignore_never_ignores_package_init_files(self):
        proc = subprocess.run(
            ["git", "check-ignore", "-q", "tools/cloud/__init__.py"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 1, (
            "tools/cloud/__init__.py must NOT be git-ignored (exit 1 expected from git check-ignore -q)"
        )

    def test_ephemeral_nvme_workspace_end_to_end_lifecycle_and_escape_block(
        self, tmp_path: Path
    ):
        from tools.cloud.workspace_sync import _create_dir_link, _is_dir_link

        gcs = FakeGCSClient()
        bq = FakeBQClient()

        # 1. Seed an initial state snapshot in GCS as produced by an earlier run
        seed_root = tmp_path / "seed"
        (seed_root / "data").mkdir(parents=True)
        (seed_root / "data" / "memory_graph.json").write_text(
            '{"nodes": ["alpha"]}', encoding="utf-8"
        )
        seed_cfg = CloudConfig(
            project_id="sol-gcp",
            state_bucket="sol-state",
            artifact_bucket="sol-artifacts",
            bq_dataset="sol_telemetry",
            repo_root=seed_root,
        )
        WorkspaceSync(seed_cfg, storage_client=gcs).save_state(
            "core", run_id="seed-0", source_root=seed_root
        )

        # 2. Build an ephemeral container layout (/app != /tmp/sol_workspace)
        app_root = tmp_path / "app"
        nvme_root = tmp_path / "nvme_workspace"
        for rel in (SACRED_ENGINE_REL_PATH, SACRED_GRAPH_REL_PATH):
            dst = app_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, dst)
        (app_root / "Frontier_OS" / "Exciton-MoA").mkdir(parents=True, exist_ok=True)

        cfg = CloudConfig(
            project_id="sol-gcp",
            state_bucket="sol-state",
            artifact_bucket="sol-artifacts",
            bq_dataset="sol_telemetry",
            repo_root=app_root,
            workspace_dir=nvme_root,
            ephemeral_container=True,
        )
        sync = WorkspaceSync(cfg, storage_client=gcs, owner_id="ephemeral-pod-1")
        sink = BigQueryLedgerSink(cfg, bq_client=bq)

        def fake_workload(cmd: list[str], cwd: Path) -> None:
            # Verify /app/data is linked onto NVMe and hydrated prior state exists!
            assert _is_dir_link(app_root / "data")
            assert (nvme_root / "data" / "memory_graph.json").exists()

            # Write real experiment_ledger.py outputs (`records.jsonl` + dict `dream_findings.json`)
            led_dir = cwd / "data" / "experiment_ledger"
            led_dir.mkdir(parents=True, exist_ok=True)
            (led_dir / "records.jsonl").write_text(
                json.dumps(
                    {
                        "experiment": "sol_self_train",
                        "source": "gcp-cloud",
                        "mode": "overnight",
                        "run_id": "ephem-1",
                        "generation": 1,
                        "accepted": True,
                        "metrics": {"delta_anchor": 0.125, "delta_full": 0.08},
                        "reason": "improved",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (led_dir / "dream_findings.json").write_text(
                json.dumps(
                    {
                        "generated_at": "2026-11-13T12:00:00Z",
                        "nights": ["2026-11-13"],
                        "findings": [
                            {
                                "finding_class": "bridge_resonance",
                                "finding_id": "df-ephem-1",
                                "description": "Cross-domain bridge stabilized",
                                "nights": ["2026-11-13"],
                                "source_sessions": ["s1"],
                                "metrics": {"gain": 0.42},
                                "is_stable": True,
                                "promote_to_canonical": True,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            (cwd / "data" / "pipeline_runs").mkdir(parents=True, exist_ok=True)
            (cwd / "data" / "pipeline_runs" / "run_ephem.json").write_text(
                '{"ok": true}', encoding="utf-8"
            )

        try:
            res = run_job(
                [
                    "--suite",
                    "pipeline",
                    "--run-id",
                    "ephem-1",
                    "--skip-ledger",
                    "--skip-git-push",
                ],
                config=cfg,
                sync=sync,
                bq_sink=sink,
                cmd_runner=fake_workload,
            )
            assert res["status"] == "ok"
            assert res["hydration"]["hydrated"] is True
            assert res["hydration"]["extracted_files"] == 1
            assert res["bigquery"]["experiment_records"]["inserted"] == 1
            assert res["bigquery"]["dream_findings"]["inserted"] == 1
            assert res["artifact_bundle"]["uploaded"] is True
            assert res["artifact_bundle"]["file_count"] >= 3
            assert res["state_snapshot"]["uploaded"] is True

            # Verify a link pointing OUTSIDE both app_root and nvme_root is STILL blocked!
            outside_secret = tmp_path / "outside_secret_dir"
            outside_secret.mkdir()
            (outside_secret / "secret.txt").write_text("top-secret", encoding="utf-8")
            escape_link = app_root / "escape_dir"
            _create_dir_link(escape_link, outside_secret)
            try:
                with pytest.raises(ArchiveSecurityError):
                    pack_tar_zst(
                        app_root,
                        ["escape_dir/secret.txt"],
                        tmp_path / "blocked.tar.zst",
                        allowed_roots=(nvme_root,),
                    )
            finally:
                if escape_link.is_symlink():
                    escape_link.unlink()
                elif escape_link.exists():
                    os.rmdir(str(escape_link))
        finally:
            for rel in ("data", "Frontier_OS/Exciton-MoA/working_data"):
                link_p = app_root / rel
                if link_p.is_symlink():
                    link_p.unlink()
                elif _is_dir_link(link_p):
                    os.rmdir(str(link_p))

    def test_managed_subprocess_runner_terminates_live_child_on_preemption(
        self, tmp_path: Path
    ):
        import threading
        from tools.cloud.job_entrypoint import _ManagedSubprocessRunner

        gcs = FakeGCSClient()
        (tmp_path / "data").mkdir(parents=True)
        (tmp_path / "data" / "memory_graph.json").write_text("{}", encoding="utf-8")
        cfg = CloudConfig(
            project_id="sol-gcp",
            state_bucket="sol-state",
            repo_root=tmp_path,
        )
        sync = WorkspaceSync(cfg, storage_client=gcs)
        sync.acquire_lock("sol-core", run_id="preempt-subproc")
        runner = _ManagedSubprocessRunner()

        guard = PreemptionCheckpointGuard(
            sync,
            domain="core",
            run_id="preempt-subproc",
            source_root=tmp_path,
            on_preempt=runner.terminate_active,
            raise_on_signal=False,
        )

        def trigger_preempt_soon():
            deadline = time.time() + 5.0
            while runner.active_proc is None and time.time() < deadline:
                time.sleep(0.05)
            time.sleep(0.15)
            guard.handle_signal(signal.SIGTERM)

        t0 = time.monotonic()
        helper = threading.Thread(target=trigger_preempt_soon, daemon=True)
        helper.start()
        with pytest.raises(subprocess.CalledProcessError):
            runner([sys.executable, "-c", "import time; time.sleep(30)"], tmp_path)
        helper.join(timeout=5.0)
        elapsed = time.monotonic() - t0

        assert elapsed < 8.0, f"Child process was not terminated promptly ({elapsed:.1f}s)"
        assert guard.preempted is True
        assert ("sol-state", "checkpoints/core/preempt-subproc_preempted.tar.zst") in gcs.objects
        assert ("sol-state", "locks/sol-core.json") not in gcs.objects

    def test_real_upstream_exciton_and_rsi_ledger_schemas_stream_accurately(self):
        # Exact field layout emitted by Frontier_OS/Exciton-MoA/scripts/snowball_experiment.py
        real_exciton_entry = {
            "run_dir": "working_data/snowball/runs/20261113T060000Z_daily",
            "started_utc": "2026-11-13T06:00:00Z",
            "finished_utc": "2026-11-13T06:14:22Z",
            "origin": "daily",
            "size": "large",
            "regime": "resonant_lock",
            "seed": 149,
            "variant_count": 16,
            "gate_pass_total": 11,
            "natural_entries": 4,
            "positive_forward_window_total": 9,
            "coupling_consensus": "adaptive_strong",
            "paper_trigger": "corroborated",
        }
        ex_id, ex_row = serialize_exciton_snowball_row(real_exciton_entry)
        assert len(ex_id) == 32
        assert ex_row["tier"] == "daily"
        assert ex_row["timestamp"].startswith("2026-11-13T06:14:22")
        assert ex_row["cycles"] == 16
        assert ex_row["coupling_posture"] == "adaptive_strong"
        assert ex_row["score"] == 4.0

        # Exact field layout emitted by tools/sol-rsi/rsi_engine.py into fitness_ledger.jsonl
        real_rsi_entry = {
            "cycle_id": 12,
            "timestamp": "2026-11-13T02:00:00+00:00",
            "fitness": 0.742,
            "experiment_count": 5,
            "open_questions": 3,
        }
        id_a, row_a = serialize_rsi_fitness_row(real_rsi_entry, run_id="container-run-A")
        id_b, row_b = serialize_rsi_fitness_row(real_rsi_entry, run_id="container-run-B")
        assert id_a == id_b, "Historical RSI JSONL rows must keep stable insertId across runs"
        assert row_a["experiments_executed"] == 5
        assert row_b["run_id"] == "container-run-B"

        # Verify Exciton A/B outcome ledgers are preserved in DOMAIN_SPECS["exciton"]
        exciton_paths = set(DOMAIN_SPECS["exciton"].state_paths)
        assert "Frontier_OS/Exciton-MoA/working_data/snowball/posture_ab_outcomes.jsonl" in exciton_paths
        assert "Frontier_OS/Exciton-MoA/working_data/snowball/msf_ab_outcomes.jsonl" in exciton_paths

    def test_cold_start_websocket_connect_starts_standalone_simulation_without_inject(self):
        from fastapi.testclient import TestClient
        import tools.dashboard_server.server as srv

        # Reset server state to simulate fresh Cloud Run cold start
        srv.standalone_active = False
        srv.auto_paused = False
        srv.standalone_task = None
        srv.manager.active_connections.clear()

        with TestClient(srv.app) as client:
            # 1. Startup/liveness probe MUST NOT spin up 5 Hz simulation loop
            h1 = client.get("/healthz").json()
            assert h1["standalone_active"] is False

            # 2. First browser WebSocket connect MUST start standalone simulation immediately
            with patch.object(srv, "standalone_simulation_loop", new=lambda: asyncio.sleep(30)):
                with client.websocket_connect("/ws") as ws:
                    init_msg = ws.receive_json()
                    assert init_msg["type"] == "init"
                    assert srv.standalone_active is True

    def test_cloud_workflows_ast_single_action_connector_params_and_try_scoping(self):
        wf_path = REPO_ROOT / "deploy" / "gcp" / "workflows" / "sol_dispatcher.yaml"
        wf_raw = wf_path.read_text(encoding="utf-8")
        wf = yaml.safe_load(wf_raw)

        # Cloud Workflows has double()/int(), NOT number()
        assert "number(" not in wf_raw

        action_keys = {
            "assign",
            "call",
            "steps",
            "switch",
            "try",
            "for",
            "parallel",
            "return",
            "raise",
        }

        def collect_step_names(step_list: list[dict[str, Any]]) -> set[str]:
            names: set[str] = set()
            for item in step_list:
                assert isinstance(item, dict) and len(item) == 1
                sname, sbody = next(iter(item.items()))
                names.add(sname)
                if isinstance(sbody, dict):
                    if "steps" in sbody and isinstance(sbody["steps"], list):
                        names |= collect_step_names(sbody["steps"])
                    if "switch" in sbody:
                        for branch in sbody["switch"]:
                            if "steps" in branch:
                                names |= collect_step_names(branch["steps"])
            return names

        def validate_steps(step_list: list[dict[str, Any]], scope_names: set[str]) -> None:
            assert isinstance(step_list, list) and len(step_list) > 0
            for item in step_list:
                sname, sbody = next(iter(item.items()))
                present_actions = set(sbody.keys()) & action_keys
                assert len(present_actions) == 1, (
                    f"Step '{sname}' must have exactly 1 action key, got {present_actions}"
                )
                if "args" in sbody and isinstance(sbody["args"], dict):
                    assert "connector_params" not in sbody["args"], (
                        f"Step '{sname}' nested connector_params inside args (must be step-level)"
                    )
                if "next" in sbody and sbody["next"] != "end":
                    assert sbody["next"] in scope_names, (
                        f"Step '{sname}' jumps via next='{sbody['next']}' outside current scope {sorted(scope_names)}"
                    )
                if "steps" in sbody:
                    validate_steps(sbody["steps"], scope_names)
                if "switch" in sbody:
                    for branch in sbody["switch"]:
                        if "next" in branch and branch["next"] != "end":
                            assert branch["next"] in scope_names, (
                                f"Switch in '{sname}' jumps via next='{branch['next']}' outside current scope"
                            )
                        if "steps" in branch:
                            validate_steps(branch["steps"], scope_names)
                if "try" in sbody:
                    try_body = sbody["try"]
                    if isinstance(try_body, dict) and "steps" in try_body:
                        # Steps inside a try block cannot jump outside that try block!
                        try_scope = collect_step_names(try_body["steps"])
                        validate_steps(try_body["steps"], try_scope)
                    assert "except" in sbody, f"try step '{sname}' missing except block"
                    exc_body = sbody["except"]
                    assert (
                        isinstance(exc_body, dict)
                        and "steps" in exc_body
                        and isinstance(exc_body["steps"], list)
                        and len(exc_body["steps"]) > 0
                    ), f"except block on '{sname}' must contain non-empty steps list"
                    exc_scope = scope_names | collect_step_names(exc_body["steps"])
                    validate_steps(exc_body["steps"], exc_scope)

        top_steps = wf["main"]["steps"]
        top_scope = collect_step_names(top_steps)
        validate_steps(top_steps, top_scope)

    def test_ignore_files_and_terraform_cleanup_and_cron_order(self):
        for ignore_name in (".dockerignore", ".gcloudignore"):
            content = (REPO_ROOT / ignore_name).read_text(encoding="utf-8")
            for must_exclude in (
                "data/",
                "sol_diagnostics/",
                "solData/",
                "Frontier_OS/Exciton-MoA/working_data/",
                ".git/",
                ".venv/",
                ".env",
            ):
                assert must_exclude in content, f"{ignore_name} missing {must_exclude}"

        main_tf = (REPO_ROOT / "deploy" / "gcp" / "terraform" / "main.tf").read_text(
            encoding="utf-8"
        )
        # Artifact Registry requires BOTH a DELETE and KEEP policy for version pruning
        assert 'action = "DELETE"' in main_tf
        assert 'action = "KEEP"' in main_tf
        # Decision report must run at 09:00 UTC Wednesday before monitor at 09:30 UTC Wednesday
        assert re.search(
            r'"exciton-snowball-decision-report"\s*=\s*\{\s*cron\s*=\s*"0 9 \* \* 3"',
            main_tf,
        )
        assert re.search(
            r'"exciton-snowball-decision-monitor"\s*=\s*\{\s*cron\s*=\s*"30 9 \* \* 3"',
            main_tf,
        )

    def test_vertex_runtime_model_override_env(self, monkeypatch: pytest.MonkeyPatch):
        import client as llm_client

        monkeypatch.setenv("SOL_LLM_MODEL", "gemini-4-carbon")
        monkeypatch.setenv("SOL_LLM_FALLBACK_MODEL", "gemini-4-neon")
        p_raw = llm_client._resolve_slot_model_id({"id": "gemini-4-carbon"}, "primary")
        f_raw = llm_client._resolve_slot_model_id({"id": "gemini-4-neon"}, "fallback")
        assert llm_client._normalize_model_id_for_provider(p_raw, "vertex") == "google/gemini-4-carbon"
        assert llm_client._normalize_model_id_for_provider(f_raw, "vertex") == "google/gemini-4-neon"

