"""
SOL LLM — Client
==================
Unified LLM client for the SOL RSI & autonomous research pipelines.

Supports:
  - Google Cloud Vertex AI / Gemini Enterprise Agent Platform (`provider="vertex"` or
    `SOL_LLM_PROVIDER=vertex` / `GOOGLE_GENAI_USE_ENTERPRISE=TRUE`) using keyless
    Application Default Credentials (`google.auth.default`) with automatic 60-minute
    OAuth token refresh for multi-hour runs.
  - Google AI Studio (`provider="google"`, `GOOGLE_API_KEY`)
  - GitHub Models (`provider="github"`, `GITHUB_TOKEN`)
  - OpenAI Direct (`provider="openai"`, `OPENAI_API_KEY`)

Features:
  - Thinking-inclusive token & real-rate cost accounting (`visible + thinking` tokens)
  - Per-task `reasoning_effort` (`low` / `medium` / `high`) and `max_tokens` caps
  - Single-layer retry control (`OpenAI(..., max_retries=0, timeout=...)`)
  - Instant `QuotaCircuitBreaker` on fatal project/monthly spend-cap `429` errors
  - Zero unlogged attempts (every primary & fallback HTTP attempt is recorded)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import threading
import time
import hashlib
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from .config import (
        DEFAULT_BUDGET,
        GITHUB_MODELS_ENDPOINT,
        MODELS,
        TASK_MAX_TOKENS,
        TASK_REASONING_EFFORTS,
        TASK_TEMPERATURES,
        resolve_vertex_endpoint,
    )
except ImportError:
    from config import (
        DEFAULT_BUDGET,
        GITHUB_MODELS_ENDPOINT,
        MODELS,
        TASK_MAX_TOKENS,
        TASK_REASONING_EFFORTS,
        TASK_TEMPERATURES,
        resolve_vertex_endpoint,
    )


# ---------------------------------------------------------------------------
# .env auto-loading
# ---------------------------------------------------------------------------


def _load_dotenv() -> None:
    """Load .env from SOL root if keys are missing from environment."""
    env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    if not env_path.exists():
        return
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key, val = key.strip(), val.strip()
            if key and val and key not in os.environ:
                os.environ[key] = val


_load_dotenv()


# ---------------------------------------------------------------------------
# Fatal Quota / Billing Error Classifier
# ---------------------------------------------------------------------------

_FATAL_QUOTA_PATTERNS: tuple[str, ...] = (
    "spending cap",
    "monthly spending cap",
    "exceeded your current quota",
    "insufficient_quota",
    "billing_hard_limit",
    "billing account",
    "api_key_invalid",
    "api key not valid",
)


def _is_fatal_quota_error(err_text: str | None) -> bool:
    """Return True if an API error represents a non-retryable project/billing cap."""
    if not err_text:
        return False
    lowered = err_text.lower()
    return any(pat in lowered for pat in _FATAL_QUOTA_PATTERNS)


# ---------------------------------------------------------------------------
# Response wrapper
# ---------------------------------------------------------------------------


@dataclass
class LLMResponse:
    """Wrapper around an LLM API response with thinking-inclusive cost tracking."""

    content: str = ""
    parsed: dict | list | None = None  # For JSON mode
    model: str = ""
    role: str = ""  # "primary", "reasoning", or "fallback"
    input_tokens: int = 0
    output_tokens: int = 0  # Total billable output tokens (visible + thinking)
    visible_output_tokens: int = 0
    thinking_tokens: int = 0
    cached_input_tokens: int = 0
    total_tokens: int = 0
    finish_reason: str = ""
    reasoning_effort: str = ""
    cost_usd: float = 0.0
    latency_sec: float = 0.0
    task: str = ""
    success: bool = True
    fatal_quota: bool = False
    error: str | None = None
    thought_tokens: int = 0
    interaction_id: str = ""
    previous_interaction_id: str = ""
    thinking_level: str = ""
    thought_step_count: int = 0
    thought_summaries: list[str] = field(default_factory=list)
    thought_signature_digests: list[str] = field(default_factory=list)
    function_calls: list[dict[str, Any]] = field(default_factory=list)
    tool_executions: list[dict[str, Any]] = field(default_factory=list)

    @property
    def text(self) -> str:
        return self.content

    @property
    def total_input_tokens(self) -> int:
        return self.input_tokens

    @property
    def total_output_tokens(self) -> int:
        return self.output_tokens

    @property
    def total_thought_tokens(self) -> int:
        return self.thinking_tokens or self.thought_tokens

    @property
    def total_cached_input_tokens(self) -> int:
        return self.cached_input_tokens

    def to_dict(self) -> dict:
        return asdict(self)


def _extract_step_text_items(raw_items: Any) -> str:
    """Extract concatenated text from a list/tuple of Content items or string."""
    if raw_items is None:
        return ""
    if isinstance(raw_items, str):
        return raw_items
    if isinstance(raw_items, (list, tuple)):
        parts: list[str] = []
        for item in raw_items:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                item_type = item.get("type", "text")
                if item_type in ("text", "output_text", "thought", None):
                    txt = item.get("text") or item.get("content") or ""
                    if isinstance(txt, str):
                        parts.append(txt)
            else:
                item_type = getattr(item, "type", "text")
                if item_type in ("text", "output_text", "thought", None):
                    txt = getattr(item, "text", None)
                    if isinstance(txt, str):
                        parts.append(txt)
        return "".join(parts)
    return str(raw_items)


def _coerce_arguments_dict(raw_args: Any) -> dict[str, Any]:
    """Normalize function_call arguments from SDK object, dict, or JSON string."""
    if raw_args is None:
        return {}
    if isinstance(raw_args, dict):
        return dict(raw_args)
    if isinstance(raw_args, str):
        s = raw_args.strip()
        if not s:
            return {}
        try:
            parsed = json.loads(s)
            return dict(parsed) if isinstance(parsed, dict) else {"value": parsed}
        except Exception:
            return {"raw": raw_args}
    if hasattr(raw_args, "items"):
        try:
            return dict(raw_args.items())
        except Exception:
            pass
    if hasattr(raw_args, "__dict__"):
        return {k: v for k, v in vars(raw_args).items() if not k.startswith("_")}
    return {}


def extract_gemini_interaction_telemetry(interaction: Any) -> dict[str, Any]:
    """Extract multi-hop output text, thought summaries, signature digests, function_calls, and token usage."""
    interaction_id = str(getattr(interaction, "id", "") or "")
    steps = getattr(interaction, "outputs", None) or getattr(interaction, "steps", None) or []

    model_output_chunks: list[str] = []
    thought_summaries: list[str] = []
    thought_signature_digests: list[str] = []
    function_calls: list[dict[str, Any]] = []
    thought_step_count = 0

    for step in steps:
        step_type = getattr(step, "type", None) or (step.get("type") if isinstance(step, dict) else None)
        if step_type == "thought":
            thought_step_count += 1
            raw_summary = getattr(step, "summary", None) or getattr(step, "text", None) or (
                step.get("summary") or step.get("text") if isinstance(step, dict) else ""
            )
            summary_str = _extract_step_text_items(raw_summary).strip()
            if summary_str:
                thought_summaries.append(summary_str)
            sig = getattr(step, "signature", None) or getattr(step, "thought_signature", None) or (
                step.get("signature") or step.get("thought_signature") if isinstance(step, dict) else None
            )
            sig_bytes = sig if isinstance(sig, bytes) else str(sig or summary_str or f"step-{thought_step_count}").encode("utf-8")
            thought_signature_digests.append(hashlib.sha256(sig_bytes).hexdigest())
        elif step_type == "function_call":
            call_id = str(
                getattr(step, "id", None)
                or getattr(step, "call_id", None)
                or (step.get("id") or step.get("call_id") if isinstance(step, dict) else "")
                or f"fc-{len(function_calls) + 1}"
            )
            fn_name = str(
                getattr(step, "name", None)
                or (step.get("name") if isinstance(step, dict) else "")
                or ""
            )
            raw_args = getattr(step, "arguments", None) if not isinstance(step, dict) else step.get("arguments")
            fn_args = _coerce_arguments_dict(raw_args)
            function_calls.append(
                {
                    "id": call_id,
                    "name": fn_name,
                    "arguments": fn_args,
                }
            )
            sig = getattr(step, "signature", None) or (step.get("signature") if isinstance(step, dict) else None)
            if sig:
                sig_bytes = sig if isinstance(sig, bytes) else str(sig).encode("utf-8")
                sig_hex = hashlib.sha256(sig_bytes).hexdigest()
                if sig_hex not in thought_signature_digests:
                    thought_signature_digests.append(sig_hex)
        elif step_type in ("model_output", "text", "output_text"):
            raw_content = getattr(step, "content", None) if not isinstance(step, dict) else step.get("content")
            raw_text = getattr(step, "text", None) if not isinstance(step, dict) else step.get("text")
            if isinstance(raw_content, (list, tuple)):
                chunk_text = _extract_step_text_items(raw_content)
            elif isinstance(raw_text, str) and raw_text:
                chunk_text = raw_text
            elif isinstance(raw_content, str) and raw_content:
                chunk_text = raw_content
            else:
                chunk_text = ""
            if chunk_text:
                model_output_chunks.append(chunk_text)

    output_text = getattr(interaction, "output_text", None)
    if model_output_chunks:
        joined_chunks = "".join(model_output_chunks)
        # Prefer multi-hop concatenation if it is at least as complete as output_text
        if not output_text or len(joined_chunks) >= len(str(output_text)):
            content = joined_chunks
        else:
            content = str(output_text)
    else:
        content = str(output_text or "")

    usage = getattr(interaction, "usage", None) or getattr(interaction, "usage_metadata", None)

    def _read_usage_int(*keys: str) -> int:
        if usage is None:
            return 0
        for k in keys:
            val = usage.get(k) if isinstance(usage, dict) else getattr(usage, k, None)
            if val is not None and int(val) > 0:
                return int(val)
        return 0

    input_tokens = _read_usage_int(
        "total_input_tokens", "input_tokens", "prompt_token_count", "prompt_tokens"
    )
    output_tokens = _read_usage_int(
        "total_output_tokens", "output_tokens", "candidates_token_count", "completion_tokens"
    )
    thought_tokens = _read_usage_int(
        "total_thought_tokens", "thought_tokens", "thoughts_token_count"
    )
    cached_input_tokens = _read_usage_int(
        "total_cached_input_tokens", "cached_input_tokens", "cached_content_token_count", "cached_tokens"
    )

    return {
        "interaction_id": interaction_id,
        "content": content,
        "thought_step_count": thought_step_count,
        "thought_summaries": thought_summaries,
        "thought_signature_digests": thought_signature_digests,
        "function_calls": function_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "thought_tokens": thought_tokens,
        "cached_input_tokens": cached_input_tokens,
        "total_input_tokens": input_tokens,
        "total_output_tokens": output_tokens,
        "total_thought_tokens": thought_tokens,
        "total_cached_input_tokens": cached_input_tokens,
    }


def _poll_interaction_until_complete(
    client: Any,
    interaction: Any,
    poll_interval_s: float = 0.5,
    max_wait_s: float = 120.0,
) -> Any:
    """Poll `client.interactions.get` when status is in_progress / queued."""
    if hasattr(client.interactions, "get"):
        status = str(getattr(interaction, "status", "") or "").lower()
        poll_deadline = time.time() + max(0.1, float(max_wait_s))
        while status in ("in_progress", "queued", "running", "pending", "processing") and time.time() < poll_deadline:
            time.sleep(max(0.005, float(poll_interval_s)))
            interaction = client.interactions.get(id=interaction.id)
            status = str(getattr(interaction, "status", "") or "").lower()
    return interaction


def run_gemini_interaction_with_tools(
    client: Any,
    *,
    model: str = "gemini-4-carbon",
    input_payload: Any = None,
    prompt: Any = None,
    system_instruction: str = "",
    thinking_level: str = "high",
    max_output_tokens: int = 32768,
    previous_interaction_id: str | None = None,
    tools: list[dict[str, Any]] | None = None,
    tool_dispatcher: Any | None = None,
    max_tool_rounds: int = 2,
    response_format: dict[str, Any] | None = None,
    background: bool = False,
    poll_interval_s: float = 0.5,
    max_wait_s: float = 120.0,
) -> dict[str, Any]:
    """
    Execute a stateful Gemini Interactions API turn with optional multi-turn
    `function_call` -> `function_result` loops chained via `previous_interaction_id`.

    Accumulates `thought_summaries`, `thought_signature_digests`, `tool_executions`,
    and token `usage` across all tool turns and final structured JSON output turns.
    """
    if input_payload is None and prompt is not None:
        input_payload = prompt
    effective_max_tokens = max(
        int(max_output_tokens or 32768),
        32768 if str(model).startswith("gemini-4") else 4096,
    )
    gen_config: dict[str, Any] = {
        "max_output_tokens": effective_max_tokens,
        "thinking_level": thinking_level or "high",
        "thinking_summaries": "auto",
    }

    has_tools = bool(tools and tool_dispatcher is not None and max_tool_rounds > 0)
    max_rounds = int(max_tool_rounds) if has_tools else 0

    current_input: Any = input_payload
    current_prev_id: str | None = previous_interaction_id or None

    all_thought_summaries: list[str] = []
    all_thought_signature_digests: list[str] = []
    all_function_calls: list[dict[str, Any]] = []
    tool_executions: list[dict[str, Any]] = []
    interaction_chain: list[str] = []

    total_thought_steps = 0
    total_input_tokens = 0
    total_output_tokens = 0
    total_thought_tokens = 0
    total_cached_input_tokens = 0
    final_content = ""
    last_interaction_id = previous_interaction_id or ""

    for round_idx in range(max_rounds + 1):
        create_kwargs: dict[str, Any] = {
            "model": model,
            "input": current_input,
            "generation_config": gen_config,
        }
        if system_instruction:
            create_kwargs["system_instruction"] = system_instruction
        if current_prev_id:
            create_kwargs["previous_interaction_id"] = current_prev_id
        if background:
            create_kwargs["background"] = True
        if tools and (not has_tools or round_idx < max_rounds):
            create_kwargs["tools"] = tools

        # When tools are active, omit response_format on tool-exploration turns so
        # the model can freely emit step.type == "function_call" without JSON grammar lock.
        if response_format is not None and (not has_tools or round_idx >= max_rounds):
            create_kwargs["response_format"] = response_format

        try:
            interaction = client.interactions.create(**create_kwargs)
        except Exception:
            if "response_format" in create_kwargs and tools:
                # Some endpoints require tools on a function_result turn and disallow response_format simultaneously
                fallback_kwargs = dict(create_kwargs)
                fallback_kwargs.pop("response_format", None)
                fallback_kwargs["tools"] = tools
                interaction = client.interactions.create(**fallback_kwargs)
            else:
                raise

        interaction = _poll_interaction_until_complete(
            client,
            interaction,
            poll_interval_s=poll_interval_s,
            max_wait_s=max_wait_s,
        )
        telemetry = extract_gemini_interaction_telemetry(interaction)

        if telemetry["interaction_id"]:
            last_interaction_id = telemetry["interaction_id"]
            interaction_chain.append(telemetry["interaction_id"])
        total_thought_steps += int(telemetry["thought_step_count"])
        for ts in telemetry["thought_summaries"]:
            if ts not in all_thought_summaries:
                all_thought_summaries.append(ts)
        for sig_d in telemetry["thought_signature_digests"]:
            if sig_d not in all_thought_signature_digests:
                all_thought_signature_digests.append(sig_d)

        total_input_tokens += int(telemetry["input_tokens"])
        total_output_tokens += int(telemetry["output_tokens"])
        total_thought_tokens += int(telemetry["thought_tokens"])
        total_cached_input_tokens = max(total_cached_input_tokens, int(telemetry["cached_input_tokens"]))

        if telemetry["content"]:
            final_content = telemetry["content"]

        fcalls = telemetry["function_calls"]
        if not fcalls or not has_tools or round_idx >= max_rounds:
            break

        function_results: list[dict[str, Any]] = []
        for fc in fcalls:
            all_function_calls.append(fc)
            t0_call = time.perf_counter()
            try:
                tool_res = tool_dispatcher(fc["name"], fc["arguments"])
            except Exception as exc:
                tool_res = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
            elapsed_ms = round((time.perf_counter() - t0_call) * 1000.0, 3)
            tool_executions.append(
                {
                    "round_index": round_idx,
                    "call_id": fc["id"],
                    "tool_name": fc["name"],
                    "arguments": fc["arguments"],
                    "result": tool_res,
                    "duration_ms": elapsed_ms,
                    "interaction_id": telemetry["interaction_id"],
                }
            )
            function_results.append(
                {
                    "type": "function_result",
                    "name": fc["name"],
                    "call_id": fc["id"],
                    "result": [
                        {
                            "type": "text",
                            "text": json.dumps(tool_res, sort_keys=True, default=str),
                        }
                    ],
                }
            )

        current_prev_id = telemetry["interaction_id"] or current_prev_id
        current_input = function_results

    # If response_format was requested alongside tools and the model ended without valid JSON text,
    # perform a final schema-constrained synthesis turn chained to the last interaction ID.
    if response_format is not None and has_tools:
        needs_json_turn = not final_content.strip()
        if not needs_json_turn:
            try:
                txt = final_content.strip()
                if txt.startswith("```"):
                    txt = txt.split("\n", 1)[1] if "\n" in txt else txt[3:]
                    if txt.endswith("```"):
                        txt = txt[:-3]
                json.loads(txt.strip())
            except Exception:
                needs_json_turn = True
        if needs_json_turn and last_interaction_id:
            final_kwargs: dict[str, Any] = {
                "model": model,
                "input": "Synthesize the final structured JSON response incorporating the substrate tool results above.",
                "generation_config": gen_config,
                "previous_interaction_id": last_interaction_id,
                "response_format": response_format,
            }
            if system_instruction:
                final_kwargs["system_instruction"] = system_instruction
            try:
                final_inter = client.interactions.create(**final_kwargs)
                final_inter = _poll_interaction_until_complete(
                    client,
                    final_inter,
                    poll_interval_s=poll_interval_s,
                    max_wait_s=max_wait_s,
                )
                f_tel = extract_gemini_interaction_telemetry(final_inter)
                if f_tel["interaction_id"]:
                    last_interaction_id = f_tel["interaction_id"]
                    interaction_chain.append(f_tel["interaction_id"])
                total_thought_steps += int(f_tel["thought_step_count"])
                for ts in f_tel["thought_summaries"]:
                    if ts not in all_thought_summaries:
                        all_thought_summaries.append(ts)
                for sig_d in f_tel["thought_signature_digests"]:
                    if sig_d not in all_thought_signature_digests:
                        all_thought_signature_digests.append(sig_d)
                total_input_tokens += int(f_tel["input_tokens"])
                total_output_tokens += int(f_tel["output_tokens"])
                total_thought_tokens += int(f_tel["thought_tokens"])
                total_cached_input_tokens = max(total_cached_input_tokens, int(f_tel["cached_input_tokens"]))
                if f_tel["content"]:
                    final_content = f_tel["content"]
            except Exception:
                pass

    return {
        "interaction_id": last_interaction_id,
        "interaction_chain": interaction_chain,
        "content": final_content,
        "thought_step_count": max(total_thought_steps, len(all_thought_summaries)),
        "thought_summaries": all_thought_summaries,
        "thought_signature_digests": all_thought_signature_digests,
        "function_calls": all_function_calls,
        "tool_executions": tool_executions,
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens,
        "thought_tokens": total_thought_tokens,
        "cached_input_tokens": total_cached_input_tokens,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_thought_tokens": total_thought_tokens,
        "total_cached_input_tokens": total_cached_input_tokens,
    }


# ---------------------------------------------------------------------------
# Cost Ledger (persistent tracking)
# ---------------------------------------------------------------------------

_SOL_ROOT = Path(__file__).resolve().parent.parent.parent
_COST_LEDGER = _SOL_ROOT / "data" / "rsi" / "llm_cost_ledger.jsonl"
_LEDGER_FILE_LOCK = threading.RLock()


def _log_cost(response: LLMResponse) -> None:
    """Append a cost entry to the persistent ledger (thread-safe)."""
    with _LEDGER_FILE_LOCK:
        _COST_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "model": response.model,
            "role": response.role,
            "task": response.task,
            "reasoning_effort": response.reasoning_effort,
            "input_tokens": response.input_tokens,
            "cached_input_tokens": response.cached_input_tokens,
            "output_tokens": response.output_tokens,
            "visible_output_tokens": response.visible_output_tokens,
            "thinking_tokens": response.thinking_tokens,
            "total_tokens": response.total_tokens,
            "finish_reason": response.finish_reason,
            "cost_usd": response.cost_usd,
            "latency_sec": response.latency_sec,
            "success": response.success,
            "fatal_quota": response.fatal_quota,
        }
        with open(_COST_LEDGER, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


def load_daily_cost() -> float:
    """Load total billed cost for today from the ledger (thread-safe)."""
    with _LEDGER_FILE_LOCK:
        if not _COST_LEDGER.exists():
            return 0.0
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        total = 0.0
        with open(_COST_LEDGER, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entry = json.loads(line)
                        if entry.get("timestamp", "").startswith(today):
                            total += float(entry.get("cost_usd", 0.0) or 0.0)
                    except json.JSONDecodeError:
                        pass
        return total


def load_recent_calls_count(seconds: int) -> int:
    """Load count of calls in the last X seconds from the ledger (thread-safe)."""
    with _LEDGER_FILE_LOCK:
        if not _COST_LEDGER.exists():
            return 0
        now = datetime.now(timezone.utc)
        count = 0
        with open(_COST_LEDGER, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entry = json.loads(line)
                        ts_str = entry.get("timestamp", "")
                        if ts_str:
                            dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                            if (now - dt).total_seconds() <= seconds:
                                count += 1
                    except (json.JSONDecodeError, ValueError):
                        pass
        return count


def load_daily_calls_count() -> int:
    """Load total number of calls made today from the ledger (thread-safe)."""
    with _LEDGER_FILE_LOCK:
        if not _COST_LEDGER.exists():
            return 0
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        count = 0
        with open(_COST_LEDGER, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entry = json.loads(line)
                        if entry.get("timestamp", "").startswith(today):
                            count += 1
                    except (json.JSONDecodeError, ValueError):
                        pass
        return count


def _resolve_effective_provider(slot_provider: str) -> str:
    """Resolve provider override for cloud Vertex / Agent Platform execution."""
    forced = os.environ.get("SOL_LLM_PROVIDER", "").strip().lower()
    if forced:
        return forced
    if slot_provider == "google" and os.environ.get(
        "GOOGLE_GENAI_USE_ENTERPRISE", ""
    ).strip().lower() in {"1", "true", "yes"}:
        return "vertex"
    return slot_provider


def _resolve_slot_model_id(model_cfg: dict, model_key: str) -> str:
    """Allow runtime model override via SOL_LLM_MODEL / SOL_LLM_FALLBACK_MODEL / SOL_LLM_REASONING_MODEL."""
    if model_key == "fallback":
        override = (
            os.environ.get("SOL_LLM_FALLBACK_MODEL", "").strip()
            or os.environ.get("SOL_LLM_MODEL", "").strip()
        )
    elif model_key == "reasoning":
        override = (
            os.environ.get("SOL_LLM_REASONING_MODEL", "").strip()
            or os.environ.get("SOL_LLM_MODEL", "").strip()
        )
    else:
        override = os.environ.get("SOL_LLM_MODEL", "").strip()
    return override or model_cfg["id"]


def _normalize_model_id_for_provider(model_id: str, provider_key: str) -> str:
    """Ensure publisher prefix compatibility on Vertex AI OpenAI endpoints."""
    if provider_key == "vertex" and "/" not in model_id and model_id.startswith("gemini"):
        return f"google/{model_id}"
    return model_id


def extract_usage_tokens(usage: Any) -> dict[str, int]:
    """
    Universal usage extractor across Google Gemini OpenAI-compat and OpenAI native responses.

    - On Gemini OpenAI-compat (`v1beta/openai/chat/completions`), `completion_tokens` reports
      visible `candidatesTokenCount` only while `total_tokens` includes `thoughtsTokenCount`
      (`total_tokens == prompt_tokens + visible_completion_tokens + thoughts_tokens`).
    - On OpenAI o-series / GPT-5, `completion_tokens` already includes
      `completion_tokens_details.reasoning_tokens` (`total_tokens == prompt_tokens + completion_tokens`).
    """
    if usage is None:
        return {
            "input_tokens": 0,
            "cached_input_tokens": 0,
            "visible_output_tokens": 0,
            "thinking_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
        }

    in_tok = int(getattr(usage, "prompt_tokens", 0) or 0)
    vis_raw = int(getattr(usage, "completion_tokens", 0) or 0)
    tot_raw = int(getattr(usage, "total_tokens", 0) or 0)

    comp_details = getattr(usage, "completion_tokens_details", None)
    det_reason = int(getattr(comp_details, "reasoning_tokens", 0) or 0)

    prompt_details = getattr(usage, "prompt_tokens_details", None)
    cached_in = min(in_tok, int(getattr(prompt_details, "cached_tokens", 0) or 0))

    if tot_raw > in_tok + vis_raw:
        # Gemini OpenAI-compat convention: thoughts live in total_tokens - prompt_tokens - completion_tokens
        think_tok = max(det_reason, tot_raw - in_tok - vis_raw)
        vis_tok = vis_raw
        billable_out = vis_tok + think_tok
    else:
        # OpenAI native or zero-thought response: completion_tokens already encompasses reasoning_tokens
        think_tok = min(det_reason, vis_raw)
        billable_out = vis_raw
        vis_tok = max(0, billable_out - think_tok)

    tot_tok = max(tot_raw, in_tok + billable_out)
    return {
        "input_tokens": in_tok,
        "cached_input_tokens": cached_in,
        "visible_output_tokens": vis_tok,
        "thinking_tokens": think_tok,
        "output_tokens": billable_out,
        "total_tokens": tot_tok,
    }


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class SolLLM:
    """
    LLM client for the SOL RSI & AMB pipelines.

    Wraps OpenAI-compatible endpoints (Vertex AI Agent Platform, Google AI Studio,
    GitHub Models, OpenAI) with thinking-inclusive cost accounting, per-task
    `reasoning_effort`, single-layer retries, and a fatal-quota circuit breaker.
    """

    def __init__(
        self,
        budget: dict | None = None,
        verbose: bool = True,
        ledger_path: Path | None = None,
    ):
        self.budget = {**DEFAULT_BUDGET, **(budget or {})}
        self.verbose = verbose
        self._ledger_override = ledger_path

        # Cumulative tracking for this session (across ALL HTTP attempts, including fallbacks)
        self.session_calls = 0
        self.session_cost_usd = 0.0
        self.session_tokens_in = 0
        self.session_tokens_out = 0  # Total billable output (visible + thinking)
        self.session_visible_tokens_out = 0
        self.session_thinking_tokens = 0
        self.fatal_quota_error: str | None = None

        # Resolve primary API key for backward compatibility (prioritizing Google Gemini 4)
        self.api_key = (
            os.environ.get("GOOGLE_API_KEY")
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GITHUB_TOKEN")
            or os.environ.get("GITHUB_MODELS_TOKEN")
            or os.environ.get("GH_TOKEN")
            or os.environ.get("OPENAI_API_KEY")
        )

        self._clients: dict[str, Any] = {}
        self._vertex_creds: Any = None
        self._vertex_auth_request: Any = None
        self._telemetry_lock = threading.RLock()

    def _write_ledger_entry(self, response: LLMResponse) -> None:
        if self._ledger_override is None:
            _log_cost(response)
            return
        with _LEDGER_FILE_LOCK:
            self._ledger_override.parent.mkdir(parents=True, exist_ok=True)
            entry = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "model": response.model,
                "role": response.role,
                "task": response.task,
                "reasoning_effort": response.reasoning_effort,
                "input_tokens": response.input_tokens,
                "cached_input_tokens": response.cached_input_tokens,
                "output_tokens": response.output_tokens,
                "visible_output_tokens": response.visible_output_tokens,
                "thinking_tokens": response.thinking_tokens,
                "total_tokens": response.total_tokens,
                "finish_reason": response.finish_reason,
                "cost_usd": response.cost_usd,
                "latency_sec": response.latency_sec,
                "success": response.success,
                "fatal_quota": response.fatal_quota,
            }
            with open(self._ledger_override, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")

    def _record_attempt(self, response: LLMResponse) -> None:
        """Atomically record every HTTP attempt into session counters and persistent ledger."""
        with self._telemetry_lock:
            self.session_calls += 1
            self.session_cost_usd += response.cost_usd
            self.session_tokens_in += response.input_tokens
            self.session_tokens_out += response.output_tokens
            self.session_visible_tokens_out += response.visible_output_tokens
            self.session_thinking_tokens += response.thinking_tokens
            if response.fatal_quota and not self.fatal_quota_error:
                self.fatal_quota_error = response.error or "Fatal project quota/spending cap reached"
            self._write_ledger_entry(response)

    def _ensure_vertex_token(self) -> tuple[str, str]:
        """Acquire or refresh Google ADC OAuth token + project ID for Vertex AI."""
        import google.auth
        import google.auth.transport.requests

        if self._vertex_creds is None:
            creds, detected_project = google.auth.default(
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )
            self._vertex_creds = creds
            self._vertex_auth_request = google.auth.transport.requests.Request()
            self._detected_gcp_project = detected_project
        else:
            creds = self._vertex_creds

        if (
            not getattr(creds, "valid", False)
            or getattr(creds, "expired", False)
            or not getattr(creds, "token", None)
        ):
            creds.refresh(self._vertex_auth_request)

        project_id = (
            os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
            or os.environ.get("GCP_PROJECT", "").strip()
            or (getattr(self, "_detected_gcp_project", None) or "")
        )
        if not project_id:
            raise EnvironmentError(
                "Vertex AI provider requires GOOGLE_CLOUD_PROJECT (or project-bound ADC credentials)."
            )
        if not creds.token:
            raise EnvironmentError(
                "Failed to obtain OAuth access token from Google Application Default Credentials."
            )
        return creds.token, project_id

    def _is_google_genai_model(self, model_key: str) -> bool:
        model_cfg = MODELS.get(model_key, {})
        provider_key = _resolve_effective_provider(model_cfg.get("provider", "google"))
        if provider_key == "vertex":
            return False
        if model_cfg.get("sdk") == "google-genai":
            return True
        try:
            from .config import PROVIDERS
        except ImportError:
            from config import PROVIDERS
        return PROVIDERS.get(provider_key, {}).get("sdk") == "google-genai"

    def _get_genai_client(self, api_key: str | None = None):
        """Instantiate google-genai Client for stateful Gemini 4 Interactions API calls."""
        try:
            from google import genai
        except ImportError as exc:
            raise ImportError("google-genai package required: pip install google-genai") from exc
        key = api_key or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        return genai.Client(api_key=key)

    def _call_gemini_interactions(
        self,
        client: Any,
        messages: list[dict],
        model_key: str,
        max_tokens: int,
        json_mode: bool = False,
        schema: dict | None = None,
        thinking_level: str | None = None,
        previous_interaction_id: str | None = None,
        background: bool = False,
        poll_interval_s: float = 0.5,
        max_wait_s: float | None = None,
        tools: list[dict[str, Any]] | None = None,
        tool_dispatcher: Any | None = None,
        max_tool_rounds: int = 2,
    ) -> LLMResponse:
        """Call Google Gemini Interactions API (`client.interactions.create`) for gemini-4-carbon."""
        model_cfg = MODELS[model_key]
        raw_id = str(model_cfg["id"])
        model_id = raw_id if raw_id in ("gemini-4-carbon", "gemini-4-neon") else "gemini-4-carbon"
        effective_thinking = thinking_level or model_cfg.get("thinking_level", "high")
        # gemini-4-* requires max_output_tokens >= 32768 so reasoning tokens never starve JSON output
        effective_max_tokens = max(
            int(max_tokens or 32768),
            int(model_cfg.get("max_output_tokens", 32768)),
            32768 if model_id.startswith("gemini-4") else 4096,
        )

        system_parts: list[str] = []
        user_parts: list[str] = []
        for msg in messages:
            role = msg.get("role", "user")
            content = str(msg.get("content", ""))
            if role == "system":
                if content.strip():
                    system_parts.append(content)
            else:
                user_parts.append(content)

        system_instruction = "\n\n".join(system_parts).strip()
        user_input = "\n\n".join(user_parts).strip() or "Proceed."

        response_format: dict[str, Any] | None = None
        if json_mode:
            fmt: dict[str, Any] = {
                "type": "text",
                "mime_type": "application/json",
            }
            schema_dict = (
                schema.model_json_schema()
                if schema is not None and hasattr(schema, "model_json_schema")
                else schema
            )
            if isinstance(schema_dict, dict) and schema_dict.get("type") == "object" and "properties" in schema_dict:
                fmt["schema"] = schema_dict
            response_format = fmt

        timeout_sec = float(max_wait_s if max_wait_s is not None else self.budget.get("timeout_sec", 120))
        telemetry = run_gemini_interaction_with_tools(
            client=client,
            model=model_id,
            input_payload=user_input,
            system_instruction=system_instruction,
            thinking_level=effective_thinking,
            max_output_tokens=effective_max_tokens,
            previous_interaction_id=previous_interaction_id,
            tools=tools,
            tool_dispatcher=tool_dispatcher,
            max_tool_rounds=max_tool_rounds,
            response_format=response_format,
            background=background,
            poll_interval_s=poll_interval_s,
            max_wait_s=timeout_sec,
        )
        return LLMResponse(
            content=telemetry["content"],
            model=model_id,
            role=model_key,
            input_tokens=telemetry["input_tokens"],
            output_tokens=telemetry["output_tokens"],
            thought_tokens=telemetry["thought_tokens"],
            cached_input_tokens=telemetry["cached_input_tokens"],
            interaction_id=telemetry["interaction_id"],
            previous_interaction_id=previous_interaction_id or "",
            thinking_level=effective_thinking,
            thought_step_count=telemetry["thought_step_count"],
            thought_summaries=telemetry["thought_summaries"],
            thought_signature_digests=telemetry["thought_signature_digests"],
            function_calls=telemetry["function_calls"],
            tool_executions=telemetry["tool_executions"],
            success=True,
        )

    def _get_client_for_model(self, model_key: str):
        """Lazily resolve the OpenAI client for a specific model slot/provider (thread-safe)."""
        with self._telemetry_lock:
            return self._get_client_for_model_unlocked(model_key)

    def _get_client_for_model_unlocked(self, model_key: str):
        model_cfg = MODELS[model_key]
        provider_key = _resolve_effective_provider(model_cfg.get("provider", "github"))
        http_timeout = float(self.budget.get("timeout_sec", 150.0) or 150.0)

        if provider_key == "vertex":
            token, project_id = self._ensure_vertex_token()
            if provider_key in self._clients:
                client = self._clients[provider_key]
                client.api_key = token
                return client

            try:
                from openai import OpenAI
            except ImportError as exc:
                raise ImportError("openai package required: pip install openai") from exc

            location = (
                os.environ.get("GOOGLE_CLOUD_LOCATION", "global").strip() or "global"
            )
            endpoint = resolve_vertex_endpoint(project_id=project_id, location=location)
            client = OpenAI(
                base_url=endpoint,
                api_key=token,
                max_retries=0,
                timeout=http_timeout,
            )
            self._clients[provider_key] = client
            return client

        if provider_key in self._clients:
            return self._clients[provider_key]

        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ImportError("openai package required: pip install openai") from exc

        try:
            from .config import PROVIDERS
        except ImportError:
            from config import PROVIDERS

        prov_cfg = PROVIDERS.get(provider_key)
        if not prov_cfg:
            raise ValueError(
                f"Unknown provider '{provider_key}' for model slot '{model_key}'."
            )

        env_var = prov_cfg.get("env_var", "")
        api_key = os.environ.get(env_var)
        if not api_key and prov_cfg.get("fallback_env_var"):
            api_key = os.environ.get(prov_cfg["fallback_env_var"])

        if provider_key == "github" and not api_key:
            api_key = (
                os.environ.get("GITHUB_TOKEN")
                or os.environ.get("GITHUB_MODELS_TOKEN")
                or os.environ.get("GH_TOKEN")
            )

        if not api_key:
            raise EnvironmentError(
                f"API key for provider '{provider_key}' ({env_var}) not found in environment. "
                f"Please define it in your .env file."
            )

        endpoint = prov_cfg.get("endpoint", "")
        if provider_key == "google" and "generativelanguage.googleapis.com" in endpoint:
            if "/v1beta/openai" not in endpoint and "/v1/openai" not in endpoint:
                endpoint = endpoint.rstrip("/") + "/v1beta/openai"

        client = OpenAI(
            base_url=endpoint,
            api_key=api_key,
            max_retries=0,
            timeout=http_timeout,
        )
        self._clients[provider_key] = client
        return client

    # ------------------------------------------------------------------
    # Budget & circuit-breaker checks
    # ------------------------------------------------------------------

    def _check_budget(self) -> tuple[bool, str]:
        """Return (ok, reason) — False if budget or quota circuit-breaker exhausted."""
        if self.fatal_quota_error:
            return False, f"fatal quota circuit-breaker tripped ({self.fatal_quota_error[:180]})"
        if self.session_calls >= self.budget["max_calls_per_cycle"]:
            return False, f"max_calls_per_cycle reached ({self.session_calls})"
        if self.session_cost_usd >= self.budget["max_cost_per_cycle_usd"]:
            return False, f"cycle cost cap reached (${self.session_cost_usd:.2f})"

        prior_daily = load_daily_cost() if self._ledger_override is None else 0.0
        # Note: load_daily_cost already includes entries flushed by this session; avoid double-adding!
        effective_daily = max(prior_daily, self.session_cost_usd)
        if effective_daily >= self.budget["max_cost_per_day_usd"]:
            return False, f"daily cost cap reached (${effective_daily:.2f})"

        if self._ledger_override is None:
            max_min_calls = self.budget.get("max_calls_per_minute", 60)
            recent_calls = load_recent_calls_count(60)
            if recent_calls >= max_min_calls and self.budget.get("wait_on_rate_limit", True):
                waited = 0.0
                if self.verbose:
                    print(
                        f"    [LLM] Sliding-window rate limit ({recent_calls}/{max_min_calls} calls/60s); "
                        "pacing briefly..."
                    )
                while recent_calls >= max_min_calls and waited < 62.0:
                    time.sleep(2.0)
                    waited += 2.0
                    recent_calls = load_recent_calls_count(60)
            if recent_calls >= max_min_calls:
                return (
                    False,
                    f"rate limit: too many calls in the last minute ({recent_calls}/{max_min_calls})",
                )

            max_day_calls = self.budget.get("max_calls_per_day", 2000)
            daily_calls = load_daily_calls_count()
            if daily_calls >= max_day_calls:
                return (
                    False,
                    f"rate limit: too many calls today ({daily_calls}/{max_day_calls})",
                )

        return True, "OK"

    # ------------------------------------------------------------------
    # Core completion
    # ------------------------------------------------------------------

    def _resolve_task_max_tokens(self, task: str, explicit_max_tokens: int | None) -> int:
        if explicit_max_tokens is not None:
            return int(explicit_max_tokens)
        if task in TASK_MAX_TOKENS:
            return min(int(TASK_MAX_TOKENS[task]), int(self.budget["max_tokens_per_call"]))
        return int(self.budget["max_tokens_per_call"])

    def _resolve_task_reasoning_effort(
        self, task: str, explicit_effort: str | None
    ) -> str | None:
        if explicit_effort is not None:
            cleaned = explicit_effort.strip().lower()
            return cleaned or None
        return TASK_REASONING_EFFORTS.get(task)

    def _call_model(
        self,
        messages: list[dict],
        model_key: str,
        max_tokens: int,
        temperature: float,
        json_mode: bool = False,
        task: str = "general",
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        """Call a specific model once, compute thinking-inclusive cost, and record the attempt."""
        model_cfg = MODELS[model_key]
        provider_key = _resolve_effective_provider(model_cfg.get("provider", "github"))
        raw_model_id = _resolve_slot_model_id(model_cfg, model_key)
        effective_model_id = _normalize_model_id_for_provider(raw_model_id, provider_key)
        is_reasoning = bool(model_cfg.get("is_reasoning", False))

        eff_effort = reasoning_effort if is_reasoning else None

        response = LLMResponse(
            model=effective_model_id,
            role=model_key,
            task=task,
            reasoning_effort=eff_effort or "",
        )

        t0 = time.time()
        try:
            client = self._get_client_for_model(model_key)

            kwargs: dict[str, Any] = {
                "model": effective_model_id,
                "messages": messages,
            }

            is_openai_o_series = bool(
                is_reasoning
                and provider_key in {"openai", "github"}
                and raw_model_id.startswith(("o1", "o3", "o4", "gpt-5"))
            )

            if is_openai_o_series:
                kwargs["max_completion_tokens"] = max_tokens
                if eff_effort:
                    kwargs["reasoning_effort"] = eff_effort
            else:
                kwargs["max_tokens"] = max_tokens
                kwargs["temperature"] = temperature
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}
                if eff_effort and provider_key in {"google", "vertex"}:
                    kwargs["reasoning_effort"] = eff_effort

            result = client.chat.completions.create(**kwargs)

            choice0 = result.choices[0] if getattr(result, "choices", None) else None
            response.content = (
                (choice0.message.content if choice0 and getattr(choice0, "message", None) else "")
                or ""
            )
            response.finish_reason = str(getattr(choice0, "finish_reason", "") or "")

            tok_info = extract_usage_tokens(getattr(result, "usage", None))
            response.input_tokens = tok_info["input_tokens"]
            response.cached_input_tokens = tok_info["cached_input_tokens"]
            response.visible_output_tokens = tok_info["visible_output_tokens"]
            response.thinking_tokens = tok_info["thinking_tokens"]
            response.output_tokens = tok_info["output_tokens"]
            response.total_tokens = tok_info["total_tokens"]
            response.success = True

        except Exception as e:
            response.success = False
            response.error = f"{type(e).__name__}: {e}"
            response.fatal_quota = _is_fatal_quota_error(response.error)
            if self.verbose:
                tag = " [FATAL_QUOTA_CIRCUIT_BREAKER]" if response.fatal_quota else ""
                print(f"    [LLM] {model_key} ({effective_model_id}) error{tag}: {response.error}")

        response.latency_sec = round(time.time() - t0, 2)

        uncached_in = max(0, response.input_tokens - response.cached_input_tokens)
        cached_rate = float(
            model_cfg.get("cost_per_1k_cached_input", model_cfg["cost_per_1k_input"])
        )
        in_cost = (uncached_in / 1000.0) * float(model_cfg["cost_per_1k_input"]) + (
            response.cached_input_tokens / 1000.0
        ) * cached_rate
        out_cost = (response.output_tokens / 1000.0) * float(model_cfg["cost_per_1k_output"])
        response.cost_usd = round(in_cost + out_cost, 6)

        # Record EVERY HTTP attempt immediately (zero silent/unlogged spinouts!)
        self._record_attempt(response)

        if self.verbose and response.success:
            eff_lbl = f" (effort={response.reasoning_effort})" if response.reasoning_effort else ""
            fin_lbl = f" [finish={response.finish_reason}]" if response.finish_reason and response.finish_reason != "stop" else ""
            print(
                f"    [LLM] {response.role}/{response.model}{eff_lbl}: "
                f"in={response.input_tokens} + out={response.output_tokens} "
                f"(vis={response.visible_output_tokens}, think={response.thinking_tokens}) tokens, "
                f"${response.cost_usd:.4f}, {response.latency_sec}s{fin_lbl}"
            )

        return response

    def complete(
        self,
        prompt: str,
        system: str = "",
        task: str = "general",
        temperature: float | None = None,
        max_tokens: int | None = None,
        slot: str = "primary",
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        """Send a prompt to the LLM with automatic fallback and fatal-quota circuit breaking."""
        ok, reason = self._check_budget()
        if not ok:
            return LLMResponse(
                success=False,
                fatal_quota=bool(self.fatal_quota_error),
                error=f"Budget exhausted: {reason}",
                task=task,
            )

        temp = (
            temperature
            if temperature is not None
            else TASK_TEMPERATURES.get(task, 0.4)
        )
        max_tok = self._resolve_task_max_tokens(task, max_tokens)
        eff = self._resolve_task_reasoning_effort(task, reasoning_effort)

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        primary_slot = slot if slot in MODELS else "primary"
        fallback_slot = "fallback" if primary_slot != "fallback" else "primary"

        response = self._try_with_retries(
            messages,
            primary_slot,
            max_tok,
            temp,
            task=task,
            reasoning_effort=eff,
        )

        if (
            not response.success
            and not response.fatal_quota
            and not self.fatal_quota_error
            and fallback_slot in MODELS
        ):
            if self.verbose:
                print(f"    [LLM] {primary_slot} failed, trying {fallback_slot}...")
            response = self._try_with_retries(
                messages,
                fallback_slot,
                max_tok,
                temp,
                task=task,
                reasoning_effort=eff,
            )

        return response

    @staticmethod
    def _parse_json_payload(raw_content: str) -> tuple[dict | list | None, str | None]:
        """Extract and parse a JSON payload from model text output."""
        text = raw_content.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            if "```" in text:
                text = text.rsplit("```", 1)[0]
            text = text.strip()
        try:
            return json.loads(text), None
        except json.JSONDecodeError as first_err:
            # Fallback 1: fenced ```json ... ``` block preceded or followed by reasoning prose
            fenced = re.findall(r"```(?:json)?\s*([\s\S]*?)```", raw_content, flags=re.IGNORECASE)
            for block in fenced:
                cand = block.strip()
                if cand:
                    try:
                        return json.loads(cand), None
                    except json.JSONDecodeError:
                        pass
            # Fallback 2: outermost JSON object/array via raw_decode
            decoder = json.JSONDecoder()
            for idx, ch in enumerate(raw_content):
                if ch in ("{", "["):
                    try:
                        obj, _ = decoder.raw_decode(raw_content[idx:])
                        if isinstance(obj, (dict, list)):
                            return obj, None
                    except json.JSONDecodeError:
                        continue
            # Fallback 3: repair unescaped backslashes (e.g. Lean 4 `/\` inside JSON string literals)
            repaired_bs = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", text)
            if repaired_bs != text:
                try:
                    return json.loads(repaired_bs), None
                except json.JSONDecodeError:
                    pass
            return None, f"JSON parse failed: {first_err}"

    def complete_json(
        self,
        prompt: str,
        system: str = "",
        schema: dict | None = None,
        task: str = "general",
        temperature: float | None = None,
        max_tokens: int | None = None,
        slot: str = "primary",
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        """Request structured JSON output from the LLM with thinking-safe fallback."""
        schema_instruction = ""
        if schema:
            schema_instruction = (
                "\n\nRespond with a JSON object matching this schema:\n"
                f"```json\n{json.dumps(schema, indent=2)}\n```\n"
                "Return ONLY valid JSON, no markdown fencing."
            )

        full_system = (system or "") + schema_instruction
        if not full_system.strip():
            full_system = "Respond with valid JSON only. No markdown fencing."

        ok, reason = self._check_budget()
        if not ok:
            return LLMResponse(
                success=False,
                fatal_quota=bool(self.fatal_quota_error),
                error=f"Budget exhausted: {reason}",
                task=task,
            )

        temp = (
            temperature
            if temperature is not None
            else TASK_TEMPERATURES.get(task, 0.4)
        )
        max_tok = self._resolve_task_max_tokens(task, max_tokens)
        eff = self._resolve_task_reasoning_effort(task, reasoning_effort)

        messages = [
            {"role": "system", "content": full_system},
            {"role": "user", "content": prompt},
        ]

        primary_slot = slot if slot in MODELS else "primary"
        fallback_slot = "fallback" if primary_slot != "fallback" else "primary"

        response = self._try_with_retries(
            messages,
            primary_slot,
            max_tok,
            temp,
            json_mode=True,
            task=task,
            reasoning_effort=eff,
        )
        if response.success and response.content:
            response.parsed, response.error = self._parse_json_payload(response.content)
            if response.error and self.verbose:
                print(f"    [LLM] {primary_slot} JSON parse error: {response.error}")
        elif response.success and not response.content:
            response.error = f"Empty visible JSON output (finish_reason={response.finish_reason or 'unknown'}, thinking_tokens={response.thinking_tokens})"

        # Never fall back across slots if fatal quota circuit-breaker tripped or budget exhausted!
        if (
            (not response.success or response.parsed is None)
            and not response.fatal_quota
            and not self.fatal_quota_error
            and fallback_slot in MODELS
        ):
            ok_fb, _ = self._check_budget()
            if ok_fb:
                # Downgrade thinking effort to "low" if primary spun out at finish_reason == "length"
                fb_effort = "low" if response.finish_reason == "length" else (eff or "low")
                fb_messages = list(messages)
                if response.finish_reason == "length":
                    fb_messages = [
                        fb_messages[0],
                        {
                            "role": "user",
                            "content": prompt
                            + "\n\nCRITICAL OUTPUT BUDGET NOTE: Keep internal thinking brief and emit the compact JSON object immediately.",
                        },
                    ]
                if self.verbose:
                    print(
                        f"    [LLM] {primary_slot} JSON failed ({response.error}), "
                        f"trying {fallback_slot} (effort={fb_effort})..."
                    )
                fb_resp = self._try_with_retries(
                    fb_messages,
                    fallback_slot,
                    max_tok,
                    temp,
                    json_mode=True,
                    task=task,
                    reasoning_effort=fb_effort,
                )
                if fb_resp.success and fb_resp.content:
                    fb_resp.parsed, fb_resp.error = self._parse_json_payload(fb_resp.content)
                    if fb_resp.error and self.verbose:
                        print(f"    [LLM] {fallback_slot} JSON parse error: {fb_resp.error}")
                elif fb_resp.success and not fb_resp.content:
                    fb_resp.error = f"Empty visible JSON output (finish_reason={fb_resp.finish_reason or 'unknown'}, thinking_tokens={fb_resp.thinking_tokens})"
                response = fb_resp

        return response

    def _try_with_retries(
        self,
        messages: list[dict],
        model_key: str,
        max_tokens: int,
        temperature: float,
        json_mode: bool = False,
        task: str = "general",
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        """Try a model with single-layer exponential backoff, halting immediately on fatal quota."""
        max_retries = int(self.budget.get("max_retries", 2))
        delay = float(self.budget.get("retry_delay_sec", 4.0))

        last_response = LLMResponse(success=False, error="no attempts made", task=task)
        for attempt in range(max_retries + 1):
            if self.fatal_quota_error:
                return LLMResponse(
                    success=False,
                    fatal_quota=True,
                    error=f"Fatal quota circuit-breaker active: {self.fatal_quota_error}",
                    task=task,
                )
            if attempt > 0:
                if self.verbose:
                    print(f"    [LLM] Retry {attempt}/{max_retries} after {delay:.1f}s...")
                time.sleep(delay)
                delay *= 2.0

            response = self._call_model(
                messages=messages,
                model_key=model_key,
                max_tokens=max_tokens,
                temperature=temperature,
                json_mode=json_mode,
                task=task,
                reasoning_effort=reasoning_effort,
            )
            if response.success or response.fatal_quota:
                return response
            last_response = response

        return last_response

    def session_summary(self) -> dict:
        """Return summary of this session's thinking-inclusive LLM usage."""
        return {
            "calls": self.session_calls,
            "cost_usd": round(self.session_cost_usd, 4),
            "tokens_in": self.session_tokens_in,
            "tokens_out": self.session_tokens_out,
            "visible_tokens_out": self.session_visible_tokens_out,
            "thinking_tokens": self.session_thinking_tokens,
            "fatal_quota_error": self.fatal_quota_error,
        }

    @staticmethod
    def is_available() -> bool:
        """Check if an LLM client can be created (API key or GCP Vertex project present)."""
        if any(
            os.environ.get(k)
            for k in (
                "GITHUB_TOKEN",
                "GITHUB_MODELS_TOKEN",
                "GH_TOKEN",
                "GOOGLE_API_KEY",
                "OPENAI_API_KEY",
            )
        ):
            return True
        primary_prov = _resolve_effective_provider(
            MODELS.get("primary", {}).get("provider", "github")
        )
        if primary_prov == "vertex" and (
            os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("GCP_PROJECT")
        ):
            return True
        return False


# ---------------------------------------------------------------------------
# Forensic Cost Ledger Audit CLI (`python tools/sol-llm/client.py --audit-ledger`)
# ---------------------------------------------------------------------------


def audit_cost_ledger(ledger_path: Path | None = None) -> dict[str, Any]:
    """Read-only forensic diagnostic over `data/rsi/llm_cost_ledger.jsonl`."""
    target = ledger_path or _COST_LEDGER
    if not target.exists():
        return {"exists": False, "rows": 0}

    rows: list[dict[str, Any]] = []
    with open(target, "r", encoding="utf-8") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                rows.append(json.loads(raw))
            except json.JSONDecodeError:
                pass

    gemini4_rows = [r for r in rows if "gemini-4" in str(r.get("model", ""))]
    zero_out_spinouts = [
        r
        for r in gemini4_rows
        if r.get("success")
        and int(r.get("visible_output_tokens", r.get("output_tokens", 0)) or 0) == 0
        and float(r.get("latency_sec", 0.0) or 0.0) >= 60.0
    ]
    latencies = sorted(float(r.get("latency_sec", 0.0) or 0.0) for r in gemini4_rows if r.get("success"))
    p50 = latencies[len(latencies) // 2] if latencies else 0.0
    p95 = latencies[min(len(latencies) - 1, int(len(latencies) * 0.95))] if latencies else 0.0
    max_lat = latencies[-1] if latencies else 0.0

    logged_in = sum(int(r.get("input_tokens", 0) or 0) for r in gemini4_rows)
    logged_out = sum(int(r.get("output_tokens", 0) or 0) for r in gemini4_rows)
    logged_think = sum(int(r.get("thinking_tokens", 0) or 0) for r in gemini4_rows)
    logged_usd = round(sum(float(r.get("cost_usd", 0.0) or 0.0) for r in gemini4_rows), 4)

    return {
        "exists": True,
        "total_rows": len(rows),
        "gemini4_logged_rows": len(gemini4_rows),
        "legacy_zero_output_spinouts_gt60s": len(zero_out_spinouts),
        "gemini4_logged_input_tokens": logged_in,
        "gemini4_logged_output_tokens": logged_out,
        "gemini4_logged_thinking_tokens": logged_think,
        "gemini4_logged_cost_usd": logged_usd,
        "latency_p50_sec": round(p50, 2),
        "latency_p95_sec": round(p95, 2),
        "latency_max_sec": round(max_lat, 2),
    }


def _cli_main() -> int:
    ap = argparse.ArgumentParser(description="SOL LLM Forensic Ledger & Configuration Diagnostic")
    ap.add_argument("--audit-ledger", action="store_true", help="Run read-only audit on llm_cost_ledger.jsonl")
    args = ap.parse_args()
    if args.audit_ledger:
        summary = audit_cost_ledger()
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli_main())
