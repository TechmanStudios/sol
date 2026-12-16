"""
SOL Cloud Workspace Sync & Spot Preemption Guard
================================================
Implements the Stage -> Execute -> Archive lifecycle on local NVMe / tmpfs:
  1. Acquires a GCS generation lease lock (`if_generation_match=0`) with CAS stale-TTL recovery.
  2. Hydrates compact `.tar.zst` domain state snapshots in <2s, bypassing 57k-file FUSE overhead.
  3. Traps GCE Spot VM `SIGTERM` / `SIGINT` preemption signals (30s window), immediately
     flushing in-progress checkpoints back to GCS, releasing the lock, and exiting with a
     retryable code (`143`) so Cloud Batch resumes seamlessly on a fresh node.
  4. Compresses newly generated session artifacts into dated `.tar.zst` bundles in GCS.
"""
from __future__ import annotations

import io
import json
import logging
import os
import shutil
import signal
import socket
import tarfile
import tempfile
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

from . import CloudConfig, DOMAIN_SPECS, DomainSpec

logger = logging.getLogger("sol.cloud.workspace_sync")

EXIT_PREEMPTED = 143


class LockContentionError(RuntimeError):
    """Raised when another active worker holds the GCS generation lease lock."""


class ArchiveSecurityError(ValueError):
    """Raised when a tar archive contains unsafe path traversal or special entries."""


class PreemptionInterrupt(SystemExit):
    """Raised after flushing emergency state upon Spot VM SIGTERM/SIGINT."""

    def __init__(self, signum: int, exit_code: int = EXIT_PREEMPTED):
        super().__init__(exit_code)
        self.signum = signum
        self.exit_code = exit_code


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _is_precondition_failed(exc: BaseException) -> bool:
    code = getattr(exc, "code", None)
    if code == 412:
        return True
    name = type(exc).__name__
    msg = str(exc)
    return "PreconditionFailed" in name or "412" in msg or "Precondition" in msg


def _is_not_found(exc: BaseException) -> bool:
    code = getattr(exc, "code", None)
    if code == 404:
        return True
    name = type(exc).__name__
    msg = str(exc)
    return "NotFound" in name or "404" in msg


def _require_zstd():
    try:
        import zstandard as zstd

        return zstd
    except ImportError as exc:
        raise ImportError(
            "zstandard is required for .tar.zst state/artifact archives. "
            "Install with: uv pip install zstandard"
        ) from exc


def _is_dir_link(path: Path) -> bool:
    """Return True if ``path`` is a POSIX symlink or Windows NTFS directory junction."""
    if path.is_symlink():
        return True
    try:
        os.readlink(str(path))
        return True
    except OSError:
        return False


def _create_dir_link(link_path: Path, target_dir: Path) -> None:
    """Create a directory symlink, falling back to an NTFS junction on unprivileged Windows."""
    try:
        link_path.symlink_to(target_dir, target_is_directory=True)
    except OSError:
        if os.name == "nt":
            import _winapi

            _winapi.CreateJunction(str(target_dir), str(link_path))
        else:
            raise


def _resolve_allowed_roots(
    primary_root: Path, allowed_roots: Sequence[Path] | None = None
) -> tuple[Path, ...]:
    roots = [primary_root.resolve()]
    if allowed_roots:
        for extra in allowed_roots:
            resolved_extra = Path(extra).resolve()
            if resolved_extra not in roots:
                roots.append(resolved_extra)
    return tuple(roots)


def _is_within_roots(resolved_path: Path, roots: tuple[Path, ...]) -> bool:
    return any(resolved_path.is_relative_to(root) for root in roots)


def _validate_lexical_chain(
    base_root: Path, norm_rel: str, roots: tuple[Path, ...]
) -> Path:
    """Ensure no intermediate symlink/junction along ``base_root / norm_rel`` escapes ``roots``."""
    cur = base_root
    parts = [p for p in norm_rel.split("/") if p]
    for idx, part in enumerate(parts):
        cur = cur / part
        is_last = idx == len(parts) - 1
        if _is_dir_link(cur):
            resolved_cur = cur.resolve()
            if not _is_within_roots(resolved_cur, roots):
                raise ArchiveSecurityError(
                    f"Symlink escapes allowed workspace roots: {norm_rel}"
                )
            if is_last and not resolved_cur.is_dir():
                raise ArchiveSecurityError(
                    f"Refusing to follow non-directory symlink: {norm_rel}"
                )
    resolved_final = cur.resolve()
    if not _is_within_roots(resolved_final, roots):
        raise ArchiveSecurityError(f"Path escapes source_root: {norm_rel}")
    return cur


def pack_tar_zst(
    source_root: Path,
    rel_paths: Iterable[str | Path],
    archive_path: Path,
    *,
    metadata: dict[str, Any] | None = None,
    compression_level: int = 3,
    modified_since: float | None = None,
    allowed_roots: Sequence[Path] | None = None,
) -> dict[str, Any]:
    """Pack selected paths relative to ``source_root`` into a `.tar.zst` archive."""
    zstd = _require_zstd()
    source_root = source_root.resolve()
    roots = _resolve_allowed_roots(source_root, allowed_roots)
    archive_path = archive_path.resolve()
    archive_path.parent.mkdir(parents=True, exist_ok=True)

    included: list[str] = []
    file_count = 0

    cctx = zstd.ZstdCompressor(level=compression_level)
    with archive_path.open("wb") as raw_out:
        with cctx.stream_writer(raw_out) as zst_stream:
            with tarfile.open(fileobj=zst_stream, mode="w|") as tar:
                for rel in rel_paths:
                    raw_str = str(rel).replace("\\", "/").strip()
                    if (
                        not raw_str
                        or raw_str.startswith("/")
                        or ":" in raw_str.split("/")[0]
                    ):
                        raise ArchiveSecurityError(
                            f"Refusing to pack unsafe relative path: {rel}"
                        )
                    norm_rel = raw_str.lstrip("/")
                    if (
                        not norm_rel
                        or norm_rel == "."
                        or ".." in Path(norm_rel).parts
                    ):
                        raise ArchiveSecurityError(
                            f"Refusing to pack unsafe relative path: {rel}"
                        )
                    lexical_target = _validate_lexical_chain(
                        source_root, norm_rel, roots
                    )
                    target = lexical_target.resolve()
                    if not target.exists():
                        continue

                    if target.is_file():
                        if _is_dir_link(lexical_target):
                            raise ArchiveSecurityError(
                                f"Refusing to pack file symlink: {norm_rel}"
                            )
                        if (
                            modified_since is not None
                            and target.stat().st_mtime < modified_since
                        ):
                            continue
                        included.append(norm_rel)
                        tar.add(str(target), arcname=norm_rel, recursive=False)
                        file_count += 1
                    elif target.is_dir():
                        dir_added = False
                        norm_prefix = norm_rel.rstrip("/")
                        for item in sorted(target.rglob("*")):
                            if _is_dir_link(item) or not item.is_file():
                                continue
                            resolved_item = item.resolve()
                            if not _is_within_roots(resolved_item, roots):
                                raise ArchiveSecurityError(
                                    f"Nested path escapes workspace roots: {norm_rel}"
                                )
                            if (
                                modified_since is not None
                                and item.stat().st_mtime < modified_since
                            ):
                                continue
                            if not dir_added:
                                included.append(norm_rel)
                                dir_added = True
                            rel_sub = item.relative_to(target).as_posix()
                            arc = f"{norm_prefix}/{rel_sub}"
                            tar.add(str(item), arcname=arc, recursive=False)
                            file_count += 1

                manifest = {
                    "created_at": _utc_now_iso(),
                    "included_paths": included,
                    "file_count": file_count,
                    **(metadata or {}),
                }
                manifest_bytes = json.dumps(manifest, indent=2).encode("utf-8")
                info = tarfile.TarInfo(name="_sol_archive_manifest.json")
                info.size = len(manifest_bytes)
                info.mtime = int(time.time())
                info.mode = 0o644
                tar.addfile(info, io.BytesIO(manifest_bytes))

    return {
        "archive_path": str(archive_path),
        "size_bytes": archive_path.stat().st_size,
        "included_paths": included,
        "file_count": file_count,
    }


def _validate_tar_member(
    member: tarfile.TarInfo,
    dest_root: Path,
    roots: tuple[Path, ...] | None = None,
) -> bool:
    """Validate tar member against path traversal, absolute paths, and links."""
    effective_roots = roots or (dest_root,)
    name = member.name.replace("\\", "/")
    if not name or name == ".":
        return False
    if name.startswith("/") or name.startswith("\\") or ":" in name.split("/")[0]:
        raise ArchiveSecurityError(f"Absolute or drive path in tar archive: {member.name}")
    parts = Path(name).parts
    if ".." in parts:
        raise ArchiveSecurityError(f"Path traversal in tar archive: {member.name}")
    if member.issym() or member.islnk() or member.ischr() or member.isblk() or member.isfifo():
        raise ArchiveSecurityError(
            f"Unsupported special/link entry in tar archive: {member.name}"
        )
    _validate_lexical_chain(dest_root, name, effective_roots)
    resolved = (dest_root / name).resolve()
    if not _is_within_roots(resolved, effective_roots):
        raise ArchiveSecurityError(f"Tar entry escapes destination: {member.name}")
    return name != "_sol_archive_manifest.json"


def unpack_tar_zst(
    archive_path: Path,
    dest_dir: Path,
    *,
    allowed_roots: Sequence[Path] | None = None,
) -> dict[str, Any]:
    """Safely extract a `.tar.zst` archive into ``dest_dir``."""
    zstd = _require_zstd()
    archive_path = archive_path.resolve()
    dest_root = dest_dir.resolve()
    roots = _resolve_allowed_roots(dest_root, allowed_roots)
    dest_root.mkdir(parents=True, exist_ok=True)

    extracted_files = 0
    manifest: dict[str, Any] = {}

    dctx = zstd.ZstdDecompressor()
    with archive_path.open("rb") as raw_in:
        with dctx.stream_reader(raw_in) as zst_stream:
            with tarfile.open(fileobj=zst_stream, mode="r|") as tar:
                for member in tar:
                    if member.name == "_sol_archive_manifest.json":
                        fobj = tar.extractfile(member)
                        if fobj is not None:
                            try:
                                manifest = json.loads(fobj.read().decode("utf-8"))
                            except json.JSONDecodeError:
                                manifest = {}
                        continue

                    if not _validate_tar_member(member, dest_root, roots):
                        continue

                    out_path = (dest_root / member.name.replace("\\", "/")).resolve()
                    if member.isdir():
                        out_path.mkdir(parents=True, exist_ok=True)
                    elif member.isfile():
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        src = tar.extractfile(member)
                        if src is not None:
                            with out_path.open("wb") as dst:
                                shutil.copyfileobj(src, dst)
                            extracted_files += 1

    return {
        "dest_dir": str(dest_root),
        "extracted_files": extracted_files,
        "manifest": manifest,
    }


@dataclass
class LockLease:
    """Represents an acquired GCS generation lease lock."""

    bucket_name: str
    object_name: str
    owner_id: str
    run_id: str
    generation: int | None
    expires_at: float


class WorkspaceSync:
    """Manages GCS lock acquisition, local NVMe state hydration, and bundle uploads."""

    def __init__(
        self,
        config: CloudConfig,
        *,
        storage_client: Any | None = None,
        owner_id: str | None = None,
    ):
        self.config = config
        self._storage_client = storage_client
        self.owner_id = owner_id or f"{socket.gethostname()}-{os.getpid()}-{uuid.uuid4().hex[:8]}"
        self.active_lease: LockLease | None = None

    def _get_storage_client(self) -> Any:
        if self._storage_client is None:
            from google.cloud import storage

            self._storage_client = storage.Client(
                project=self.config.project_id or None
            )
        return self._storage_client

    # ------------------------------------------------------------------
    # GCS Generation Lease Lock
    # ------------------------------------------------------------------

    def acquire_lock(
        self,
        concurrency_group: str,
        *,
        run_id: str = "manual",
        ttl_sec: int | None = None,
        max_attempts: int = 3,
        retry_sleep_sec: float = 1.0,
    ) -> LockLease | None:
        """Acquire `gs://<state_bucket>/locks/<concurrency_group>.json` via `if_generation_match=0`."""
        if not self.config.state_bucket:
            logger.info("SOL_GCS_STATE_BUCKET unset; skipping remote GCS lock.")
            return None

        effective_ttl = ttl_sec if ttl_sec is not None else self.config.lock_ttl_sec
        client = self._get_storage_client()
        bucket = client.bucket(self.config.state_bucket)
        object_name = f"locks/{concurrency_group}.json"

        for attempt in range(1, max_attempts + 1):
            blob = bucket.blob(object_name)
            now = time.time()
            expires_at = now + effective_ttl
            payload = {
                "concurrency_group": concurrency_group,
                "owner_id": self.owner_id,
                "run_id": run_id,
                "acquired_at": _utc_now_iso(),
                "expires_at": expires_at,
                "ttl_sec": effective_ttl,
            }
            try:
                blob.upload_from_string(
                    json.dumps(payload, indent=2),
                    content_type="application/json",
                    if_generation_match=0,
                )
                lease = LockLease(
                    bucket_name=self.config.state_bucket,
                    object_name=object_name,
                    owner_id=self.owner_id,
                    run_id=run_id,
                    generation=getattr(blob, "generation", None),
                    expires_at=expires_at,
                )
                self.active_lease = lease
                logger.info(
                    "Acquired GCS lock gs://%s/%s (gen=%s)",
                    lease.bucket_name,
                    lease.object_name,
                    lease.generation,
                )
                return lease
            except Exception as exc:
                if not _is_precondition_failed(exc):
                    raise

                # Inspect existing lock for stale TTL expiration
                existing_blob = bucket.blob(object_name)
                try:
                    raw = existing_blob.download_as_text()
                    existing_gen = getattr(existing_blob, "generation", None)
                    existing_data = json.loads(raw)
                except Exception as read_exc:
                    if _is_not_found(read_exc):
                        continue
                    existing_data = {}
                    existing_gen = None

                holder_expires = float(existing_data.get("expires_at", 0.0) or 0.0)
                if holder_expires > 0.0 and holder_expires < time.time():
                    logger.warning(
                        "Evicting expired GCS lock gs://%s/%s held by %s (gen=%s)",
                        self.config.state_bucket,
                        object_name,
                        existing_data.get("owner_id", "unknown"),
                        existing_gen,
                    )
                    try:
                        if existing_gen is not None:
                            existing_blob.delete(if_generation_match=existing_gen)
                        else:
                            existing_blob.delete()
                        continue
                    except Exception as del_exc:
                        if not (
                            _is_precondition_failed(del_exc) or _is_not_found(del_exc)
                        ):
                            raise

                if attempt < max_attempts:
                    time.sleep(retry_sleep_sec)

        raise LockContentionError(
            f"Lock gs://{self.config.state_bucket}/{object_name} is currently held by another active run."
        )

    def release_lock(self, lease: LockLease | None = None) -> bool:
        """Release the acquired GCS generation lock if still owned by this instance."""
        target = lease or self.active_lease
        if target is None or not self.config.state_bucket:
            self.active_lease = None
            return False

        client = self._get_storage_client()
        bucket = client.bucket(target.bucket_name)
        blob = bucket.blob(target.object_name)
        try:
            # Verify ownership if readable before deleting
            try:
                raw = blob.download_as_text()
                data = json.loads(raw)
                if data.get("owner_id") and data.get("owner_id") != target.owner_id:
                    logger.warning(
                        "Skipping lock delete for %s: owned by %s, not %s",
                        target.object_name,
                        data.get("owner_id"),
                        target.owner_id,
                    )
                    return False
                current_gen = getattr(blob, "generation", None) or target.generation
            except Exception as read_exc:
                if _is_not_found(read_exc):
                    self.active_lease = None
                    return False
                current_gen = target.generation

            if current_gen is not None:
                blob.delete(if_generation_match=current_gen)
            else:
                blob.delete()
            logger.info(
                "Released GCS lock gs://%s/%s", target.bucket_name, target.object_name
            )
            return True
        except Exception as exc:
            if _is_not_found(exc) or _is_precondition_failed(exc):
                return False
            raise
        finally:
            if self.active_lease is target:
                self.active_lease = None

    # ------------------------------------------------------------------
    # Local NVMe Workspace Staging & State Hydration
    # ------------------------------------------------------------------

    def _allowed_archive_roots(self) -> tuple[Path, ...]:
        ws = self.config.workspace_dir.resolve()
        repo = self.config.repo_root.resolve()
        if self.config.ephemeral_container or ws != repo:
            return (repo, ws)
        return (repo,)

    def prepare_nvme_workspace(self) -> Path:
        """Ensure workspace exists; in ephemeral containers, link mutable dirs onto NVMe."""
        ws = self.config.workspace_dir.resolve()
        repo = self.config.repo_root.resolve()
        ws.mkdir(parents=True, exist_ok=True)

        if not self.config.ephemeral_container or ws == repo:
            return ws

        # Link mutable high-IOPS directories from /app -> /tmp/sol_workspace (or Local SSD)
        mutable_rel_dirs = [
            "data",
            "Frontier_OS/Exciton-MoA/working_data",
        ]
        for rel in mutable_rel_dirs:
            repo_dir = repo / rel
            nvme_dir = ws / rel
            if not repo_dir.parent.exists():
                continue
            nvme_dir.mkdir(parents=True, exist_ok=True)
            if _is_dir_link(repo_dir):
                continue
            if repo_dir.exists():
                for child in repo_dir.iterdir():
                    dest = nvme_dir / child.name
                    if not dest.exists():
                        if child.is_dir():
                            shutil.copytree(child, dest)
                        else:
                            shutil.copy2(child, dest)
                shutil.rmtree(repo_dir)
            _create_dir_link(repo_dir, nvme_dir)

        return repo

    def hydrate_state(self, domain: str, target_root: Path | None = None) -> dict[str, Any]:
        """Download and unpack `gs://<state_bucket>/snapshots/<domain>_state.tar.zst`."""
        if domain not in DOMAIN_SPECS:
            raise ValueError(f"Unknown SOL cloud domain: {domain}")
        dest = (target_root or self.config.repo_root).resolve()

        if not self.config.state_bucket:
            return {"hydrated": False, "reason": "no_state_bucket", "extracted_files": 0}

        client = self._get_storage_client()
        bucket = client.bucket(self.config.state_bucket)
        object_name = f"snapshots/{domain}_state.tar.zst"
        blob = bucket.blob(object_name)

        with tempfile.TemporaryDirectory(prefix=f"sol_hydrate_{domain}_") as tmp_dir:
            local_archive = Path(tmp_dir) / f"{domain}_state.tar.zst"
            try:
                blob.download_to_filename(str(local_archive))
            except Exception as exc:
                if _is_not_found(exc):
                    logger.info(
                        "No prior state snapshot at gs://%s/%s (clean bootstrap).",
                        self.config.state_bucket,
                        object_name,
                    )
                    return {
                        "hydrated": False,
                        "reason": "snapshot_not_found",
                        "extracted_files": 0,
                    }
                raise

            result = unpack_tar_zst(
                local_archive, dest, allowed_roots=self._allowed_archive_roots()
            )
            logger.info(
                "Hydrated %d state files from gs://%s/%s into %s",
                result["extracted_files"],
                self.config.state_bucket,
                object_name,
                dest,
            )
            return {
                "hydrated": True,
                "object": f"gs://{self.config.state_bucket}/{object_name}",
                **result,
            }

    def save_state(
        self,
        domain: str,
        *,
        run_id: str = "manual",
        source_root: Path | None = None,
        extra_object_name: str | None = None,
    ) -> dict[str, Any]:
        """Pack domain state paths into `.tar.zst` and upload to `SOL_GCS_STATE_BUCKET`."""
        spec: DomainSpec = DOMAIN_SPECS[domain]
        src = (source_root or self.config.repo_root).resolve()

        if not self.config.state_bucket:
            return {"uploaded": False, "reason": "no_state_bucket"}

        client = self._get_storage_client()
        bucket = client.bucket(self.config.state_bucket)
        primary_object = f"snapshots/{domain}_state.tar.zst"

        with tempfile.TemporaryDirectory(prefix=f"sol_save_{domain}_") as tmp_dir:
            archive_path = Path(tmp_dir) / f"{domain}_state.tar.zst"
            pack_info = pack_tar_zst(
                src,
                spec.state_paths,
                archive_path,
                metadata={"domain": domain, "run_id": run_id, "kind": "state_snapshot"},
                allowed_roots=self._allowed_archive_roots(),
            )
            blob = bucket.blob(primary_object)
            blob.upload_from_filename(
                str(archive_path), content_type="application/zstd"
            )

            uploaded_uris = [f"gs://{self.config.state_bucket}/{primary_object}"]
            if extra_object_name:
                extra_blob = bucket.blob(extra_object_name)
                extra_blob.upload_from_filename(
                    str(archive_path), content_type="application/zstd"
                )
                uploaded_uris.append(
                    f"gs://{self.config.state_bucket}/{extra_object_name}"
                )

        return {
            "uploaded": True,
            "uris": uploaded_uris,
            "size_bytes": pack_info["size_bytes"],
            "file_count": pack_info["file_count"],
        }

    def upload_artifact_bundle(
        self,
        domain: str,
        run_id: str,
        *,
        source_root: Path | None = None,
        rel_paths: Iterable[str | Path] | None = None,
        date_prefix: str | None = None,
        modified_since: float | None = None,
    ) -> dict[str, Any]:
        """Compress run outputs into `gs://<artifact_bucket>/<domain>/<YYYY-MM-DD>/<run_id>.tar.zst`."""
        spec: DomainSpec = DOMAIN_SPECS[domain]
        src = (source_root or self.config.repo_root).resolve()
        paths_to_pack = tuple(rel_paths) if rel_paths is not None else spec.artifact_roots

        if not self.config.artifact_bucket:
            return {"uploaded": False, "reason": "no_artifact_bucket"}

        day = date_prefix or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        safe_run_id = "".join(
            ch if (ch.isalnum() or ch in "-_.") else "-" for ch in run_id
        ).strip("-") or "run"
        object_name = f"{domain}/{day}/{safe_run_id}.tar.zst"

        client = self._get_storage_client()
        bucket = client.bucket(self.config.artifact_bucket)

        with tempfile.TemporaryDirectory(prefix=f"sol_bundle_{domain}_") as tmp_dir:
            archive_path = Path(tmp_dir) / f"{safe_run_id}.tar.zst"
            pack_info = pack_tar_zst(
                src,
                paths_to_pack,
                archive_path,
                metadata={
                    "domain": domain,
                    "run_id": run_id,
                    "date": day,
                    "kind": "artifact_bundle",
                },
                modified_since=modified_since,
                allowed_roots=self._allowed_archive_roots(),
            )
            blob = bucket.blob(object_name)
            blob.upload_from_filename(
                str(archive_path), content_type="application/zstd"
            )

        uri = f"gs://{self.config.artifact_bucket}/{object_name}"
        logger.info(
            "Uploaded artifact bundle %s (%d files, %d bytes)",
            uri,
            pack_info["file_count"],
            pack_info["size_bytes"],
        )
        return {
            "uploaded": True,
            "uri": uri,
            "object_name": object_name,
            "size_bytes": pack_info["size_bytes"],
            "file_count": pack_info["file_count"],
        }


class PreemptionCheckpointGuard:
    """Context manager catching GCE Spot VM `SIGTERM`/`SIGINT` to flush state before exit."""

    def __init__(
        self,
        sync: WorkspaceSync,
        *,
        domain: str,
        run_id: str,
        source_root: Path | None = None,
        on_preempt: Callable[[int], None] | None = None,
        raise_on_signal: bool = True,
    ):
        self.sync = sync
        self.domain = domain
        self.run_id = run_id
        self.source_root = source_root
        self.on_preempt = on_preempt
        self.raise_on_signal = raise_on_signal
        self.preempted = False
        self.last_checkpoint_result: dict[str, Any] | None = None
        self._prev_handlers: dict[int, Any] = {}
        self._handling = False

    def handle_signal(self, signum: int, _frame: Any = None) -> None:
        if self._handling:
            return
        self._handling = True
        self.preempted = True
        logger.warning(
            "Spot preemption signal (%s) received! Flushing %s checkpoint for run %s...",
            signum,
            self.domain,
            self.run_id,
        )
        try:
            if self.on_preempt is not None:
                self.on_preempt(signum)
            self.last_checkpoint_result = self.sync.save_state(
                self.domain,
                run_id=self.run_id,
                source_root=self.source_root,
                extra_object_name=f"checkpoints/{self.domain}/{self.run_id}_preempted.tar.zst",
            )
        finally:
            try:
                self.sync.release_lock()
            except Exception as exc:
                logger.error("Failed releasing lock during preemption flush: %s", exc)

        if self.raise_on_signal:
            raise PreemptionInterrupt(signum=signum, exit_code=EXIT_PREEMPTED)

    def __enter__(self) -> "PreemptionCheckpointGuard":
        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                self._prev_handlers[sig] = signal.getsignal(sig)
                signal.signal(sig, self.handle_signal)
            except (ValueError, OSError):
                # Non-main thread cannot install OS signal handlers
                pass
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        for sig, prev in self._prev_handlers.items():
            try:
                signal.signal(sig, prev)
            except (ValueError, OSError):
                pass
        self._prev_handlers.clear()
        return False
