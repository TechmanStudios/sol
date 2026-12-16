"""
SOL Cloud Curated Git Push
==========================
Pushes ONLY promoted human-readable knowledge and summary ledgers to GitHub,
strictly blocking raw multi-thousand-file experiment directories (`data/cortex_sessions/`,
`data/sol_self_train_runs/`, `working_data/snowball/runs/`, etc.) from ever bloating Git.

Security properties:
  - Strict path allowlist + explicit raw-data denylist + max file size guard (2 MiB).
  - Fetches fine-grained GitHub PAT from Secret Manager (or `SOL_GITHUB_PAT` env).
  - Passes Git HTTP auth via transient `http.extraheader` rather than embedding PATs in URLs.
  - Handles both `TechmanStudios/sol` and the `Frontier_OS` submodule repository cleanly.
"""
from __future__ import annotations

import base64
import fnmatch
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable

from . import CloudConfig

logger = logging.getLogger("sol.cloud.curated_git_push")

MAX_CURATED_FILE_BYTES = 2 * 1024 * 1024  # 2 MiB safety cap per curated markdown/json file

# Exact relative glob patterns permitted for Git writeback
CURATED_ALLOWLIST_PATTERNS: tuple[str, ...] = (
    "solKnowledge/proof_packets/*",
    "solKnowledge/proof_packets/**/*",
    "solKnowledge/consolidated/*",
    "solKnowledge/consolidated/**/*",
    "solKnowledge/working/dream_findings_candidates.md",
    "data/experiment_ledger/ledger.md",
    "data/experiment_ledger/dream_ledger.md",
    "Frontier_OS/Exciton-MoA/working_data/snowball/latest_report.md",
)

# Defense-in-depth denylist prefixes that are NEVER allowed into Git
RAW_DENYLIST_PREFIXES: tuple[str, ...] = (
    "data/cortex_sessions/",
    "data/sol_self_train_runs/",
    "data/dream_sessions/",
    "data/pipeline_runs/",
    "data/rsi/",
    "data/sovereign_burnin/",
    "data/resonance_runs",
    "Frontier_OS/Exciton-MoA/working_data/snowball/runs/",
    "Frontier_OS/Exciton-MoA/working_data/snowball/consumers/",
    "Frontier_OS/Exciton-MoA/working_data/repro_baseline/",
)

DENYLIST_EXACT_FILES: frozenset[str] = frozenset(
    {
        ".env",
        "Frontier_OS/Exciton-MoA/working_data/snowball/state.json",
        "Frontier_OS/Exciton-MoA/working_data/snowball/ledger.jsonl",
        "data/memory_graph.json",
        "data/_bq_sync_cursor.json",
    }
)


def normalize_rel_path(path: str | Path) -> str:
    """Normalize a relative path to POSIX forward slashes and reject traversal."""
    norm = str(path).replace("\\", "/").strip()
    while norm.startswith("./"):
        norm = norm[2:]
    if not norm or norm.startswith("/") or ":" in norm.split("/")[0]:
        raise ValueError(f"Path must be relative: {path}")
    parts = norm.split("/")
    if any(p in {"..", ""} for p in parts):
        raise ValueError(f"Unsafe relative path segments in: {path}")
    return norm


def is_curated_path_allowed(rel_path: str | Path) -> bool:
    """Return True if and only if `rel_path` matches the curated allowlist and no denylist."""
    try:
        norm = normalize_rel_path(rel_path)
    except ValueError:
        return False

    if norm in DENYLIST_EXACT_FILES:
        return False
    if any(part.startswith(".git") or part == "__pycache__" for part in norm.split("/")):
        return False
    if any(norm.startswith(prefix) for prefix in RAW_DENYLIST_PREFIXES):
        return False

    for pattern in CURATED_ALLOWLIST_PATTERNS:
        if fnmatch.fnmatchcase(norm, pattern):
            return True
        # Python fnmatch `**/` does not match zero directories for single-level files;
        # the explicit `/*` and `/**/*` patterns cover 1 and >=2 levels.
    return False


def collect_curated_files(
    workspace_root: Path,
    *,
    max_file_bytes: int = MAX_CURATED_FILE_BYTES,
) -> list[str]:
    """Scan known curated roots under `workspace_root` and return sorted allowed relative paths."""
    root = workspace_root.resolve()
    candidate_roots = [
        root / "solKnowledge" / "proof_packets",
        root / "solKnowledge" / "consolidated",
        root / "solKnowledge" / "working" / "dream_findings_candidates.md",
        root / "data" / "experiment_ledger" / "ledger.md",
        root / "data" / "experiment_ledger" / "dream_ledger.md",
        root
        / "Frontier_OS"
        / "Exciton-MoA"
        / "working_data"
        / "snowball"
        / "latest_report.md",
    ]

    allowed: list[str] = []
    for cand in candidate_roots:
        if not cand.exists():
            continue
        if cand.is_file():
            rel = cand.relative_to(root).as_posix()
            if is_curated_path_allowed(rel) and cand.stat().st_size <= max_file_bytes:
                allowed.append(rel)
        elif cand.is_dir():
            for fpath in sorted(cand.rglob("*")):
                if not fpath.is_file() or fpath.is_symlink():
                    continue
                rel = fpath.relative_to(root).as_posix()
                if is_curated_path_allowed(rel) and fpath.stat().st_size <= max_file_bytes:
                    allowed.append(rel)

    return sorted(set(allowed))


def fetch_github_token(
    config: CloudConfig,
    *,
    secret_client: Any | None = None,
) -> str:
    """Resolve fine-grained GitHub PAT from environment or Secret Manager."""
    for env_key in ("SOL_GITHUB_PAT", "GITHUB_PAT"):
        token = os.environ.get(env_key, "").strip()
        if token:
            return token

    if not config.project_id or not config.github_token_secret:
        raise EnvironmentError(
            "GitHub token unavailable: set SOL_GITHUB_PAT or configure "
            "GOOGLE_CLOUD_PROJECT + SOL_GITHUB_TOKEN_SECRET."
        )

    client = secret_client
    if client is None:
        from google.cloud import secretmanager

        client = secretmanager.SecretManagerServiceClient()

    secret_path = (
        f"projects/{config.project_id}/secrets/"
        f"{config.github_token_secret}/versions/latest"
    )
    response = client.access_secret_version(request={"name": secret_path})
    token = response.payload.data.decode("utf-8").strip()
    if not token:
        raise EnvironmentError(f"Secret {secret_path} returned an empty token.")
    return token


def _build_git_auth_header(token: str) -> str:
    raw = f"x-access-token:{token}".encode("utf-8")
    b64 = base64.b64encode(raw).decode("ascii")
    return f"AUTHORIZATION: basic {b64}"


def _default_git_runner(
    args: list[str], cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "GIT_TERMINAL_PROMPT": "0",
    }
    return subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )


def _push_repo_subset(
    *,
    repo_slug: str,
    branch: str,
    token: str,
    sparse_dirs: list[str],
    file_mappings: list[tuple[Path, str]],
    commit_message: str,
    bot_name: str,
    bot_email: str,
    max_push_attempts: int,
    runner: Callable[[list[str], Path | None], subprocess.CompletedProcess[str]],
) -> dict[str, Any]:
    if not file_mappings:
        return {"repo": repo_slug, "committed": False, "files": []}

    auth_cfg = f"http.https://github.com/.extraheader={_build_git_auth_header(token)}"
    if "://" in repo_slug or Path(repo_slug).exists():
        remote_url = repo_slug
    else:
        remote_url = f"https://github.com/{repo_slug}.git"

    with tempfile.TemporaryDirectory(prefix="sol_curated_git_") as tmp:
        clone_dir = Path(tmp) / "repo"
        runner(
            [
                "git",
                "-c",
                auth_cfg,
                "clone",
                "--depth",
                "1",
                "--filter=blob:none",
                "--sparse",
                "--branch",
                branch,
                remote_url,
                str(clone_dir),
            ],
            None,
        )
        runner(
            ["git", "sparse-checkout", "set", "--no-cone", *sparse_dirs],
            clone_dir,
        )
        runner(["git", "config", "user.name", bot_name], clone_dir)
        runner(["git", "config", "user.email", bot_email], clone_dir)

        staged_rels: list[str] = []
        for src_abs, target_rel in file_mappings:
            dest = (clone_dir / target_rel).resolve()
            if not dest.is_relative_to(clone_dir.resolve()):
                raise ValueError(f"Refusing write outside clone dir: {target_rel}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_abs, dest)
            staged_rels.append(target_rel)

        runner(["git", "add", "--", *staged_rels], clone_dir)

        diff_proc = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            cwd=str(clone_dir),
            capture_output=True,
            text=True,
        )
        if diff_proc.returncode == 0:
            return {"repo": repo_slug, "committed": False, "files": []}

        runner(["git", "commit", "-m", commit_message], clone_dir)

        last_err: Exception | None = None
        for attempt in range(1, max_push_attempts + 1):
            try:
                runner(
                    ["git", "-c", auth_cfg, "push", "origin", f"HEAD:{branch}"],
                    clone_dir,
                )
                return {
                    "repo": repo_slug,
                    "committed": True,
                    "files": staged_rels,
                    "attempts": attempt,
                }
            except Exception as exc:
                last_err = exc
                logger.warning(
                    "Git push attempt %d/%d failed on %s; rebasing...",
                    attempt,
                    max_push_attempts,
                    repo_slug,
                )
                if attempt < max_push_attempts:
                    runner(
                        [
                            "git",
                            "-c",
                            auth_cfg,
                            "pull",
                            "--rebase",
                            "origin",
                            branch,
                        ],
                        clone_dir,
                    )
        assert last_err is not None
        raise last_err


def push_curated_updates(
    config: CloudConfig,
    *,
    workspace_root: Path | None = None,
    suite: str = "cloud",
    run_id: str = "manual",
    secret_client: Any | None = None,
    runner: Callable[[list[str], Path | None], subprocess.CompletedProcess[str]]
    | None = None,
    max_push_attempts: int = 3,
) -> dict[str, Any]:
    """Collect curated files and commit/push changes cleanly to GitHub."""
    root = (workspace_root or config.repo_root).resolve()
    curated_rels = collect_curated_files(root)
    if not curated_rels:
        return {"pushed": False, "reason": "no_curated_files", "results": []}

    token = fetch_github_token(config, secret_client=secret_client)
    git_runner = runner or _default_git_runner

    sol_mappings: list[tuple[Path, str]] = []
    exciton_mappings: list[tuple[Path, str]] = []

    for rel in curated_rels:
        if not is_curated_path_allowed(rel):
            raise ValueError(f"Allowlist violation for path: {rel}")
        src_abs = root / rel
        if rel.startswith("Frontier_OS/"):
            sub_rel = rel[len("Frontier_OS/") :]
            exciton_mappings.append((src_abs, sub_rel))
        else:
            sol_mappings.append((src_abs, rel))

    results: list[dict[str, Any]] = []
    if sol_mappings:
        results.append(
            _push_repo_subset(
                repo_slug=config.github_repo,
                branch=config.github_branch,
                token=token,
                sparse_dirs=["/solKnowledge/", "/data/experiment_ledger/"],
                file_mappings=sol_mappings,
                commit_message=f"cloud({suite}): curated knowledge sync [run={run_id}]",
                bot_name="sol-cloud-runner[bot]",
                bot_email="sol-cloud-runner@users.noreply.github.com",
                max_push_attempts=max_push_attempts,
                runner=git_runner,
            )
        )

    if exciton_mappings and config.exciton_github_repo:
        results.append(
            _push_repo_subset(
                repo_slug=config.exciton_github_repo,
                branch=config.github_branch,
                token=token,
                sparse_dirs=["/Exciton-MoA/working_data/snowball/"],
                file_mappings=exciton_mappings,
                commit_message=f"cloud({suite}): snowball report sync [run={run_id}]",
                bot_name="sol-exciton-cloud[bot]",
                bot_email="sol-exciton-cloud@users.noreply.github.com",
                max_push_attempts=max_push_attempts,
                runner=git_runner,
            )
        )

    any_committed = any(r.get("committed") for r in results)
    return {
        "pushed": any_committed,
        "curated_candidates": curated_rels,
        "results": results,
    }
