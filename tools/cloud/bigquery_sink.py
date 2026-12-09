"""
SOL Cloud BigQuery Ledger Sink
==============================
Streams structured JSONL and ExperimentLedger deltas into partitioned, clustered
BigQuery tables (`sol_telemetry.*`) using deterministic `insertId` hashes so
retries and overlapping runs never create duplicate ledger rows.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import logging
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

from . import CloudConfig

logger = logging.getLogger("sol.cloud.bigquery_sink")

TABLES = (
    "experiment_records",
    "dream_findings",
    "llm_costs",
    "rsi_fitness",
    "exciton_snowball",
)

BATCH_CHUNK_SIZE = 500


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sanitize_number(val: Any) -> float | int | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def _sanitize_json_obj(obj: Any) -> Any:
    """Recursively sanitize NaN/Infinity values so JSON is strictly RFC 8259 valid."""
    if isinstance(obj, dict):
        return {str(k): _sanitize_json_obj(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_json_obj(v) for v in obj]
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    if isinstance(obj, (str, int, bool)) or obj is None:
        return obj
    return str(obj)


def _normalize_timestamp(raw: Any, fallback: str | None = None) -> str:
    if isinstance(raw, str) and raw.strip():
        text = raw.strip()
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.isoformat()
        except ValueError:
            pass
    return fallback or _utc_now_iso()


def compute_insert_id(namespace: str, *parts: Any) -> str:
    """Compute a deterministic 32-char hex BigQuery `insertId`."""
    canonical = "|".join([namespace, *(str(p) for p in parts)])
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:32]


def _to_dict(item: Any) -> dict[str, Any]:
    if isinstance(item, dict):
        return dict(item)
    if dataclasses.is_dataclass(item) and not isinstance(item, type):
        return dataclasses.asdict(item)
    raise TypeError(f"Expected dict or dataclass instance, got {type(item).__name__}")


def serialize_experiment_record(
    record: Any, *, ingested_at: str | None = None
) -> tuple[str, dict[str, Any]]:
    d = _to_dict(record)
    experiment = str(d.get("experiment", "unknown"))
    source = str(d.get("source", ""))
    mode = str(d.get("mode", ""))
    run_id = str(d.get("run_id", "unknown"))
    generation = int(d.get("generation", 0) or 0)
    metrics = _sanitize_json_obj(d.get("metrics") or {})

    insert_id = compute_insert_id(
        "exp", experiment, source, mode, run_id, generation
    )
    row = {
        "insert_id": insert_id,
        "ingested_at": _normalize_timestamp(ingested_at),
        "experiment": experiment,
        "source": source,
        "mode": mode,
        "run_id": run_id,
        "generation": generation,
        "accepted": bool(d.get("accepted", False)),
        "delta_anchor": _sanitize_number(metrics.get("delta_anchor")),
        "delta_full": _sanitize_number(metrics.get("delta_full")),
        "metrics_json": json.dumps(metrics, sort_keys=True),
        "reason": str(d.get("reason", "")),
        "summary_path": str(d.get("summary_path", "")),
        "knowledge_domains": [str(x) for x in (d.get("knowledge_domains") or [])],
        "emergence_signals": [str(x) for x in (d.get("emergence_signals") or [])],
        "unknown_mechanics": [str(x) for x in (d.get("unknown_mechanics") or [])],
    }
    return insert_id, row


def serialize_dream_finding(
    finding: Any, *, ingested_at: str | None = None
) -> tuple[str, dict[str, Any]]:
    d = _to_dict(finding)
    finding_class = str(d.get("finding_class", "unknown"))
    finding_id = str(d.get("finding_id", "unknown"))
    nights = [str(x) for x in (d.get("nights") or [])]
    metrics = _sanitize_json_obj(d.get("metrics") or {})

    insert_id = compute_insert_id(
        "dream", finding_class, finding_id, ",".join(sorted(nights))
    )
    row = {
        "insert_id": insert_id,
        "ingested_at": _normalize_timestamp(ingested_at),
        "finding_class": finding_class,
        "finding_id": finding_id,
        "description": str(d.get("description", "")),
        "nights": nights,
        "source_sessions": [str(x) for x in (d.get("source_sessions") or [])],
        "metrics_json": json.dumps(metrics, sort_keys=True),
        "is_stable": bool(d.get("is_stable", False)),
        "promote_to_canonical": bool(d.get("promote_to_canonical", False)),
    }
    return insert_id, row


def serialize_llm_cost_row(entry: Any) -> tuple[str, dict[str, Any]]:
    d = _to_dict(entry)
    ts = _normalize_timestamp(d.get("timestamp"))
    model = str(d.get("model", "unknown"))
    role = str(d.get("role", ""))
    task = str(d.get("task", ""))
    in_tok = int(d.get("input_tokens", 0) or 0)
    out_tok = int(d.get("output_tokens", 0) or 0)

    insert_id = compute_insert_id(
        "llm", d.get("timestamp") or ts, model, role, task, in_tok, out_tok
    )
    row = {
        "insert_id": insert_id,
        "timestamp": ts,
        "model": model,
        "role": role,
        "task": task,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "cost_usd": _sanitize_number(d.get("cost_usd")),
        "latency_sec": _sanitize_number(d.get("latency_sec")),
        "success": bool(d.get("success", False)),
    }
    return insert_id, row


def serialize_rsi_fitness_row(
    entry: Any, *, run_id: str = "rsi_engine"
) -> tuple[str, dict[str, Any]]:
    d = _to_dict(entry)
    ts = _normalize_timestamp(d.get("timestamp"))
    cycle_id = int(d.get("cycle_id", 0) or 0)
    explicit_run_id = d.get("run_id")
    effective_run = str(explicit_run_id or run_id)
    stable_run_key = str(explicit_run_id or "rsi_ledger")
    mode = str(d.get("mode", "persistent"))
    clean = _sanitize_json_obj(d)

    raw_exp_count = (
        d.get("experiments_executed")
        if d.get("experiments_executed") is not None
        else d.get("experiment_count")
    )

    insert_id = compute_insert_id(
        "rsi", stable_run_key, cycle_id, d.get("timestamp") or cycle_id
    )
    row = {
        "insert_id": insert_id,
        "timestamp": ts,
        "run_id": effective_run,
        "cycle_id": cycle_id,
        "mode": mode,
        "fitness": _sanitize_number(
            d.get(
                "fitness",
                (d.get("post") or {}).get("fitness")
                if isinstance(d.get("post"), dict)
                else None,
            )
        ),
        "delta_fitness": _sanitize_number(
            d.get(
                "delta_fitness",
                (d.get("delta") or {}).get("fitness")
                if isinstance(d.get("delta"), dict)
                else None,
            )
        ),
        "experiments_executed": (
            int(raw_exp_count) if raw_exp_count is not None else None
        ),
        "open_questions": (
            int(d["open_questions"])
            if d.get("open_questions") is not None
            else None
        ),
        "payload_json": json.dumps(clean, sort_keys=True),
    }
    return insert_id, row


def serialize_exciton_snowball_row(entry: Any) -> tuple[str, dict[str, Any]]:
    d = _to_dict(entry)
    raw_ts = (
        d.get("timestamp")
        or d.get("finished_utc")
        or d.get("completed_at")
        or d.get("started_utc")
        or d.get("started_at")
    )
    ts = _normalize_timestamp(raw_ts)
    tier = str(d.get("tier") or d.get("origin") or "pulse")
    regime = str(d.get("regime", ""))
    size = str(d.get("size", ""))
    seed = int(d["seed"]) if d.get("seed") is not None else None
    raw_cycles = (
        d.get("cycles") if d.get("cycles") is not None else d.get("variant_count")
    )
    cycles = int(raw_cycles) if raw_cycles is not None else None
    coupling_posture = str(
        d.get("coupling_posture") or d.get("coupling_consensus") or ""
    )
    raw_score = d.get("score")
    if raw_score is None:
        for fallback_key in (
            "best_score",
            "mean_synchrony",
            "natural_entries",
            "gate_pass_total",
            "positive_forward_window_total",
        ):
            if d.get(fallback_key) is not None:
                raw_score = d.get(fallback_key)
                break
    clean = _sanitize_json_obj(d)

    unique_token = (
        d.get("run_id")
        or d.get("run_dir")
        or raw_ts
        or json.dumps(clean, sort_keys=True)
    )
    insert_id = compute_insert_id("exciton", tier, regime, seed, unique_token)
    row = {
        "insert_id": insert_id,
        "timestamp": ts,
        "tier": tier,
        "regime": regime,
        "size": size,
        "seed": seed,
        "cycles": cycles,
        "paper_trigger": str(d.get("paper_trigger", "")),
        "coupling_posture": coupling_posture,
        "score": _sanitize_number(raw_score),
        "payload_json": json.dumps(clean, sort_keys=True),
    }
    return insert_id, row


def _read_jsonl_since(path: Path, offset_line: int = 0) -> tuple[list[dict[str, Any]], int]:
    if not path.exists():
        return [], 0
    rows: list[dict[str, Any]] = []
    line_num = 0
    with path.open("r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            line_num = idx
            if idx <= offset_line:
                continue
            text = line.strip()
            if not text:
                continue
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    rows.append(parsed)
            except json.JSONDecodeError:
                continue
    return rows, line_num


class BigQueryLedgerSink:
    """Streams SOL and Exciton ledger updates to BigQuery with deduplication."""

    def __init__(
        self,
        config: CloudConfig,
        *,
        bq_client: Any | None = None,
    ):
        self.config = config
        self._bq_client = bq_client

    def _get_bq_client(self) -> Any:
        if self._bq_client is None:
            from google.cloud import bigquery

            self._bq_client = bigquery.Client(project=self.config.project_id or None)
        return self._bq_client

    def table_id(self, table_name: str) -> str:
        if table_name not in TABLES:
            raise ValueError(f"Unsupported BigQuery ledger table: {table_name}")
        if not self.config.project_id:
            raise ValueError("GOOGLE_CLOUD_PROJECT is required to stream to BigQuery.")
        return f"{self.config.project_id}.{self.config.bq_dataset}.{table_name}"

    def stream_prepared_rows(
        self, table_name: str, prepared: Sequence[tuple[str, dict[str, Any]]]
    ) -> dict[str, Any]:
        """Insert `(insert_id, row_dict)` pairs into BigQuery in 500-row batches."""
        if not prepared:
            return {"table": table_name, "inserted": 0, "errors": []}
        if not self.config.project_id or not self.config.bq_dataset:
            logger.info(
                "BigQuery project/dataset unset; skipping %d rows for %s.",
                len(prepared),
                table_name,
            )
            return {
                "table": table_name,
                "inserted": 0,
                "skipped": True,
                "errors": [],
            }

        # Deduplicate within the same in-memory batch by insert_id
        deduped_ids: list[str] = []
        deduped_rows: list[dict[str, Any]] = []
        seen: set[str] = set()
        for ins_id, row in prepared:
            if ins_id in seen:
                continue
            seen.add(ins_id)
            deduped_ids.append(ins_id)
            deduped_rows.append(row)

        client = self._get_bq_client()
        full_table = self.table_id(table_name)
        all_errors: list[Any] = []
        inserted_count = 0

        for start in range(0, len(deduped_rows), BATCH_CHUNK_SIZE):
            chunk_rows = deduped_rows[start : start + BATCH_CHUNK_SIZE]
            chunk_ids = deduped_ids[start : start + BATCH_CHUNK_SIZE]
            errors = client.insert_rows_json(
                full_table, chunk_rows, row_ids=chunk_ids
            )
            if errors:
                all_errors.extend(errors)
                logger.error(
                    "BigQuery insert_rows_json errors on %s: %s",
                    full_table,
                    errors[:3],
                )
            else:
                inserted_count += len(chunk_rows)

        return {
            "table": full_table,
            "inserted": inserted_count,
            "errors": all_errors,
        }

    def stream_experiment_records(self, records: Iterable[Any]) -> dict[str, Any]:
        now = _utc_now_iso()
        prepared = [
            serialize_experiment_record(r, ingested_at=now) for r in records
        ]
        return self.stream_prepared_rows("experiment_records", prepared)

    def stream_dream_findings(self, findings: Iterable[Any]) -> dict[str, Any]:
        now = _utc_now_iso()
        prepared = [serialize_dream_finding(f, ingested_at=now) for f in findings]
        return self.stream_prepared_rows("dream_findings", prepared)

    def stream_llm_costs(self, rows: Iterable[Any]) -> dict[str, Any]:
        prepared = [serialize_llm_cost_row(r) for r in rows]
        return self.stream_prepared_rows("llm_costs", prepared)

    def stream_rsi_fitness(
        self, rows: Iterable[Any], *, run_id: str = "rsi_engine"
    ) -> dict[str, Any]:
        prepared = [serialize_rsi_fitness_row(r, run_id=run_id) for r in rows]
        return self.stream_prepared_rows("rsi_fitness", prepared)

    def stream_exciton_snowball(self, rows: Iterable[Any]) -> dict[str, Any]:
        prepared = [serialize_exciton_snowball_row(r) for r in rows]
        return self.stream_prepared_rows("exciton_snowball", prepared)

    def sync_workspace_ledgers(
        self,
        workspace_root: Path | None = None,
        *,
        run_id: str = "cloud-run",
    ) -> dict[str, Any]:
        """Incrementally stream JSONL & ExperimentLedger deltas using a persisted cursor."""
        root = (workspace_root or self.config.repo_root).resolve()
        cursor_path = root / "data" / "_bq_sync_cursor.json"
        cursor: dict[str, Any] = {}
        if cursor_path.exists():
            try:
                cursor = json.loads(cursor_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                cursor = {}

        results: dict[str, Any] = {}

        # 1. Experiment records & dream findings generated by experiment_ledger.py
        #    (`records.jsonl` + legacy `records.json` fallback; `dream_findings.json` dict or list)
        exp_records_jsonl = root / "data" / "experiment_ledger" / "records.jsonl"
        exp_records_json = root / "data" / "experiment_ledger" / "records.json"
        if exp_records_jsonl.exists() or exp_records_json.exists():
            try:
                raw_records: list[dict[str, Any]] = []
                if exp_records_jsonl.exists():
                    jsonl_rows, _ = _read_jsonl_since(exp_records_jsonl, 0)
                    raw_records.extend(jsonl_rows)
                elif exp_records_json.exists():
                    parsed_exp = json.loads(
                        exp_records_json.read_text(encoding="utf-8")
                    )
                    if isinstance(parsed_exp, list):
                        raw_records.extend(
                            x for x in parsed_exp if isinstance(x, dict)
                        )
                    elif isinstance(parsed_exp, dict) and isinstance(
                        parsed_exp.get("records"), list
                    ):
                        raw_records.extend(
                            x for x in parsed_exp["records"] if isinstance(x, dict)
                        )

                if raw_records:
                    seen_exp = set(cursor.get("experiment_record_ids", []))
                    fresh_exp = []
                    for item in raw_records:
                        ins_id, row = serialize_experiment_record(item)
                        if ins_id not in seen_exp:
                            fresh_exp.append((ins_id, row))
                            seen_exp.add(ins_id)
                    res = self.stream_prepared_rows("experiment_records", fresh_exp)
                    results["experiment_records"] = res
                    if not res["errors"] and not res.get("skipped"):
                        cursor["experiment_record_ids"] = sorted(seen_exp)[-10000:]
            except Exception as exc:
                logger.warning("Failed syncing experiment_records: %s", exc)

        dream_json = root / "data" / "experiment_ledger" / "dream_findings.json"
        if dream_json.exists():
            try:
                raw_dreams = json.loads(dream_json.read_text(encoding="utf-8"))
                dream_items: list[dict[str, Any]] = []
                if isinstance(raw_dreams, list):
                    dream_items = [x for x in raw_dreams if isinstance(x, dict)]
                elif isinstance(raw_dreams, dict) and isinstance(
                    raw_dreams.get("findings"), list
                ):
                    dream_items = [
                        x for x in raw_dreams["findings"] if isinstance(x, dict)
                    ]

                if dream_items:
                    seen_dreams = set(cursor.get("dream_finding_ids", []))
                    fresh_dreams = []
                    for item in dream_items:
                        ins_id, row = serialize_dream_finding(item)
                        if ins_id not in seen_dreams:
                            fresh_dreams.append((ins_id, row))
                            seen_dreams.add(ins_id)
                    res = self.stream_prepared_rows("dream_findings", fresh_dreams)
                    results["dream_findings"] = res
                    if not res["errors"] and not res.get("skipped"):
                        cursor["dream_finding_ids"] = sorted(seen_dreams)[-5000:]
            except Exception as exc:
                logger.warning("Failed syncing dream_findings: %s", exc)

        # 2. Append-only JSONL ledgers tracked by line offset
        jsonl_sources = [
            (
                "llm_costs",
                root / "data" / "rsi" / "llm_cost_ledger.jsonl",
                self.stream_llm_costs,
            ),
            (
                "rsi_fitness",
                root / "data" / "rsi" / "fitness_ledger.jsonl",
                lambda rows: self.stream_rsi_fitness(rows, run_id=run_id),
            ),
            (
                "exciton_snowball",
                root
                / "Frontier_OS"
                / "Exciton-MoA"
                / "working_data"
                / "snowball"
                / "ledger.jsonl",
                self.stream_exciton_snowball,
            ),
        ]

        line_offsets: dict[str, int] = dict(cursor.get("line_offsets", {}))
        for key, path, fn in jsonl_sources:
            prev_offset = int(line_offsets.get(key, 0) or 0)
            rows, new_offset = _read_jsonl_since(path, prev_offset)
            if new_offset < prev_offset:
                # File was truncated/rotated; re-read from line 0
                rows, new_offset = _read_jsonl_since(path, 0)
            if rows:
                res = fn(rows)
                results[key] = res
                if not res["errors"] and not res.get("skipped"):
                    line_offsets[key] = new_offset

        cursor["line_offsets"] = line_offsets
        cursor["updated_at"] = _utc_now_iso()
        cursor_path.parent.mkdir(parents=True, exist_ok=True)
        cursor_path.write_text(json.dumps(cursor, indent=2), encoding="utf-8")
        return results
