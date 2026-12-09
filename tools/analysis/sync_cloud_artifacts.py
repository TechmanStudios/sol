"""
SOL Cloud Artifact Sync Utility
===============================
Local developer utility mirroring `sync_github_artifacts.py` for pulling and
unpacking `.tar.zst` run bundles or domain state snapshots from Google Cloud
Storage (`gs://<artifact-bucket>/` and `gs://<state-bucket>/`) into local `data/`.

Example:
    python tools/analysis/sync_cloud_artifacts.py --domain core --limit 5
    python tools/analysis/sync_cloud_artifacts.py --domain rsi --pull-state
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.cloud import DOMAIN_SPECS
from tools.cloud.workspace_sync import unpack_tar_zst


@dataclass
class CloudSyncConfig:
    project_id: str
    artifact_bucket: str
    state_bucket: str
    domain: str
    limit: int
    pull_state: bool
    archive_root: Path
    self_train_root: Path
    state_path: Path
    skip_ledgers: bool
    force_redownload: bool
    stop_flag_path: Path


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_sync_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"synced_objects": {}}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"synced_objects": {}}


def _save_sync_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _refresh_ledgers(repo_root: Path, self_train_root: Path) -> None:
    subprocess.run(
        [
            sys.executable,
            "tools/sol-evolve/self_train_consolidate.py",
            "--root",
            str(self_train_root),
            "--out-dir",
            str(self_train_root / "_ledger"),
        ],
        cwd=str(repo_root),
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            "tools/analysis/experiment_ledger.py",
            "--self-train-root",
            str(self_train_root),
            "--out-dir",
            "data/experiment_ledger",
        ],
        cwd=str(repo_root),
        check=True,
    )


def _get_storage_client(project_id: str) -> Any:
    from google.cloud import storage

    return storage.Client(project=project_id or None)


def sync_cloud_once(
    config: CloudSyncConfig,
    *,
    repo_root: Path = REPO_ROOT,
    storage_client: Any | None = None,
) -> dict[str, Any]:
    sync_state = _load_sync_state(config.state_path)
    synced_objects = sync_state.setdefault("synced_objects", {})

    client = storage_client or _get_storage_client(config.project_id)
    downloaded = 0
    self_train_ingested = 0
    state_hydrated = False
    errors: list[str] = []

    domains = (
        sorted(DOMAIN_SPECS.keys())
        if config.domain == "all"
        else [config.domain]
    )

    if config.pull_state:
        if not config.state_bucket:
            errors.append("pull_state requested, but --state-bucket / SOL_GCS_STATE_BUCKET is empty")
        else:
            st_bucket = client.bucket(config.state_bucket)
            for dom in domains:
                obj_name = f"snapshots/{dom}_state.tar.zst"
                blob = st_bucket.blob(obj_name)
                try:
                    with tempfile.TemporaryDirectory(prefix="sol_cloud_state_") as tmp:
                        local_tar = Path(tmp) / f"{dom}_state.tar.zst"
                        blob.download_to_filename(str(local_tar))
                        unpack_tar_zst(local_tar, repo_root)
                        state_hydrated = True
                except Exception as exc:
                    errors.append(f"state={obj_name} error={exc}")

    if config.artifact_bucket:
        art_bucket = client.bucket(config.artifact_bucket)
        for dom in domains:
            prefix = f"{dom}/"
            try:
                blobs = [
                    b
                    for b in client.list_blobs(config.artifact_bucket, prefix=prefix)
                    if str(getattr(b, "name", "")).endswith(".tar.zst")
                ]
            except Exception as exc:
                errors.append(f"domain={dom} list_blobs_error={exc}")
                continue

            # Sort newest first by object name (`<domain>/<YYYY-MM-DD>/<run_id>.tar.zst`) or updated
            blobs.sort(
                key=lambda b: (
                    str(getattr(b, "updated", "") or ""),
                    str(getattr(b, "name", "")),
                ),
                reverse=True,
            )
            selected = blobs[: max(0, config.limit)]
            # Unpack oldest-to-newest among selected
            selected.reverse()

            for blob in selected:
                obj_name = str(blob.name)
                gen = str(getattr(blob, "generation", "") or "latest")
                obj_key = f"{config.artifact_bucket}/{obj_name}#{gen}"
                if obj_key in synced_objects and not config.force_redownload:
                    continue

                stem = Path(obj_name).name
                if stem.endswith(".tar.zst"):
                    stem = stem[: -len(".tar.zst")]

                dest_dir = config.archive_root / dom / stem
                if dest_dir.exists() and config.force_redownload:
                    shutil.rmtree(dest_dir)

                try:
                    with tempfile.TemporaryDirectory(prefix="sol_cloud_art_") as tmp:
                        local_tar = Path(tmp) / f"{stem}.tar.zst"
                        art_bucket.blob(obj_name).download_to_filename(str(local_tar))
                        unpack_info = unpack_tar_zst(local_tar, dest_dir)
                        downloaded += 1

                    extracted_st = dest_dir / "data" / "sol_self_train_runs"
                    if extracted_st.exists():
                        for src_dir in extracted_st.iterdir():
                            if not src_dir.is_dir() or src_dir.name.startswith("_"):
                                continue
                            target_src = config.self_train_root / src_dir.name
                            shutil.copytree(src_dir, target_src, dirs_exist_ok=True)
                            self_train_ingested += 1

                    synced_objects[obj_key] = {
                        "bucket": config.artifact_bucket,
                        "object": obj_name,
                        "domain": dom,
                        "synced_at": _utc_now_iso(),
                        "extracted_files": unpack_info["extracted_files"],
                        "dest_dir": str(dest_dir).replace("\\", "/"),
                    }
                except Exception as exc:
                    errors.append(f"object={obj_name} error={exc}")

    if self_train_ingested > 0 and not config.skip_ledgers:
        try:
            _refresh_ledgers(repo_root=repo_root, self_train_root=config.self_train_root)
        except Exception as exc:
            errors.append(f"ledger_refresh_error={exc}")

    sync_state["last_synced_at"] = _utc_now_iso()
    _save_sync_state(config.state_path, sync_state)

    return {
        "domains": domains,
        "downloaded_bundles": downloaded,
        "state_hydrated": state_hydrated,
        "self_train_ingested": self_train_ingested,
        "errors": errors,
        "state_path": str(config.state_path).replace("\\", "/"),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sync SOL & Exciton `.tar.zst` bundles from Google Cloud Storage"
    )
    parser.add_argument(
        "--project",
        default=os.environ.get("GOOGLE_CLOUD_PROJECT", ""),
        help="Google Cloud Project ID",
    )
    parser.add_argument(
        "--artifact-bucket",
        default=os.environ.get("SOL_GCS_ARTIFACT_BUCKET", ""),
        help="GCS bucket holding raw `.tar.zst` run bundles",
    )
    parser.add_argument(
        "--state-bucket",
        default=os.environ.get("SOL_GCS_STATE_BUCKET", ""),
        help="GCS bucket holding domain state snapshots",
    )
    parser.add_argument(
        "--domain",
        choices=["all", *sorted(DOMAIN_SPECS.keys())],
        default="all",
        help="Domain prefix to sync (`core`, `rsi`, `exciton`, or `all`)",
    )
    parser.add_argument("--limit", type=int, default=10, help="Max bundles per domain to download")
    parser.add_argument(
        "--pull-state",
        action="store_true",
        help="Also download and unpack latest `<domain>_state.tar.zst` into repo root",
    )
    parser.add_argument(
        "--archive-root",
        type=Path,
        default=Path("data") / "pipeline_runs" / "gcp_artifacts",
    )
    parser.add_argument(
        "--self-train-root",
        type=Path,
        default=Path("data") / "sol_self_train_runs",
    )
    parser.add_argument(
        "--state-path",
        type=Path,
        default=Path("data") / "pipeline_runs" / "cloud_artifact_sync_state.json",
    )
    parser.add_argument("--skip-ledgers", action="store_true")
    parser.add_argument("--force-redownload", action="store_true")
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--interval-sec", type=int, default=600)
    parser.add_argument(
        "--stop-flag-path",
        type=Path,
        default=Path("data") / "pipeline_runs" / "cloud_artifact_sync.stop",
    )
    return parser


def _print_summary(summary: dict[str, Any]) -> None:
    print("[cloud-artifact-sync] summary")
    print(f"- domains: {', '.join(summary['domains'])}")
    print(f"- downloaded_bundles: {summary['downloaded_bundles']}")
    print(f"- state_hydrated: {summary['state_hydrated']}")
    print(f"- self_train_ingested: {summary['self_train_ingested']}")
    print(f"- state: {summary['state_path']}")
    errors = summary.get("errors", [])
    if errors:
        print(f"- errors: {len(errors)}")
        for err in errors[:10]:
            print(f"  - {err}")


def main() -> int:
    args = build_parser().parse_args()
    cfg = CloudSyncConfig(
        project_id=args.project,
        artifact_bucket=args.artifact_bucket,
        state_bucket=args.state_bucket,
        domain=args.domain,
        limit=args.limit,
        pull_state=bool(args.pull_state),
        archive_root=(REPO_ROOT / args.archive_root).resolve(),
        self_train_root=(REPO_ROOT / args.self_train_root).resolve(),
        state_path=(REPO_ROOT / args.state_path).resolve(),
        skip_ledgers=bool(args.skip_ledgers),
        force_redownload=bool(args.force_redownload),
        stop_flag_path=(REPO_ROOT / args.stop_flag_path).resolve(),
    )

    if not args.watch:
        summary = sync_cloud_once(cfg, repo_root=REPO_ROOT)
        _print_summary(summary)
        return 0

    while not cfg.stop_flag_path.exists():
        summary = sync_cloud_once(cfg, repo_root=REPO_ROOT)
        _print_summary(summary)
        remaining = max(5, int(args.interval_sec))
        while remaining > 0 and not cfg.stop_flag_path.exists():
            time.sleep(min(5, remaining))
            remaining -= 5
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
