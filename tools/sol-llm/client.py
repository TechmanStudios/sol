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
  - Automatic fallback on primary failure
  - Cost tracking per call and cumulative
  - Structured JSON output mode
  - Rate limiting / budget enforcement
  - Retry with backoff
"""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from .config import (
        DEFAULT_BUDGET,
        GITHUB_MODELS_ENDPOINT,
        MODELS,
        TASK_TEMPERATURES,
        resolve_vertex_endpoint,
    )
except ImportError:
    from config import (
        DEFAULT_BUDGET,
        GITHUB_MODELS_ENDPOINT,
        MODELS,
        TASK_TEMPERATURES,
        resolve_vertex_endpoint,
    )


# ---------------------------------------------------------------------------
# .env auto-loading
# ---------------------------------------------------------------------------


def _load_dotenv():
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
# Response wrapper
# ---------------------------------------------------------------------------


@dataclass
class LLMResponse:
    """Wrapper around an LLM API response with cost tracking."""

    content: str = ""
    parsed: dict | list | None = None  # For JSON mode
    model: str = ""
    role: str = ""  # "primary" or "fallback"
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    latency_sec: float = 0.0
    task: str = ""
    success: bool = True
    error: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


# ---------------------------------------------------------------------------
# Cost Ledger (persistent tracking)
# ---------------------------------------------------------------------------

_SOL_ROOT = Path(__file__).resolve().parent.parent.parent
_COST_LEDGER = _SOL_ROOT / "data" / "rsi" / "llm_cost_ledger.jsonl"


def _log_cost(response: LLMResponse):
    """Append a cost entry to the persistent ledger."""
    _COST_LEDGER.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": response.model,
        "role": response.role,
        "task": response.task,
        "input_tokens": response.input_tokens,
        "output_tokens": response.output_tokens,
        "cost_usd": response.cost_usd,
        "latency_sec": response.latency_sec,
        "success": response.success,
    }
    with open(_COST_LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def load_daily_cost() -> float:
    """Load total cost for today from the ledger."""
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
                    if entry.get("timestamp", "").startswith(today) and entry.get(
                        "success"
                    ):
                        total += entry.get("cost_usd", 0.0)
                except json.JSONDecodeError:
                    pass
    return total


def load_recent_calls_count(seconds: int) -> int:
    """Load count of calls in the last X seconds from the ledger."""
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
    """Load total number of calls made today from the ledger."""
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


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class SolLLM:
    """
    LLM client for the SOL RSI pipeline.

    Wraps OpenAI-compatible endpoints (Vertex AI Agent Platform, Google AI Studio,
    GitHub Models, OpenAI) with automatic fallback, ADC token rotation, cost
    tracking, and budget enforcement.
    """

    def __init__(
        self,
        budget: dict | None = None,
        verbose: bool = True,
    ):
        self.budget = {**DEFAULT_BUDGET, **(budget or {})}
        self.verbose = verbose

        # Cumulative tracking for this session
        self.session_calls = 0
        self.session_cost_usd = 0.0
        self.session_tokens_in = 0
        self.session_tokens_out = 0

        # Resolve primary API key for backward compatibility (prioritizing Google Gemini 4)
        self.api_key = (
            os.environ.get("GOOGLE_API_KEY")
            or os.environ.get("GITHUB_TOKEN")
            or os.environ.get("GITHUB_MODELS_TOKEN")
            or os.environ.get("GH_TOKEN")
            or os.environ.get("OPENAI_API_KEY")
        )

        self._clients: dict[str, Any] = {}
        self._vertex_creds: Any = None
        self._vertex_auth_request: Any = None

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

    def _get_client_for_model(self, model_key: str):
        """Lazily resolve the OpenAI client for a specific model slot/provider."""
        model_cfg = MODELS[model_key]
        provider_key = _resolve_effective_provider(model_cfg.get("provider", "github"))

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
            client = OpenAI(base_url=endpoint, api_key=token)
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
        )
        self._clients[provider_key] = client
        return client

    # ------------------------------------------------------------------
    # Budget checks
    # ------------------------------------------------------------------

    def _check_budget(self) -> tuple[bool, str]:
        """Return (ok, reason) — False if budget exhausted."""
        if self.session_calls >= self.budget["max_calls_per_cycle"]:
            return False, f"max_calls_per_cycle reached ({self.session_calls})"
        if self.session_cost_usd >= self.budget["max_cost_per_cycle_usd"]:
            return False, f"cycle cost cap reached (${self.session_cost_usd:.2f})"

        daily_cost = load_daily_cost() + self.session_cost_usd
        if daily_cost >= self.budget["max_cost_per_day_usd"]:
            return False, f"daily cost cap reached (${daily_cost:.2f})"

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

    def _call_model(
        self,
        messages: list[dict],
        model_key: str,
        max_tokens: int,
        temperature: float,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Call a specific model and return a response."""
        model_cfg = MODELS[model_key]
        provider_key = _resolve_effective_provider(model_cfg.get("provider", "github"))
        raw_model_id = _resolve_slot_model_id(model_cfg, model_key)
        effective_model_id = _normalize_model_id_for_provider(raw_model_id, provider_key)
        is_reasoning = model_cfg.get("is_reasoning", False)

        response = LLMResponse(
            model=effective_model_id,
            role=model_key,
        )

        t0 = time.time()
        try:
            # Note: _get_client_for_model refreshes expired Vertex ADC tokens automatically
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
            else:
                kwargs["max_tokens"] = max_tokens
                kwargs["temperature"] = temperature
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}

            result = client.chat.completions.create(**kwargs)

            response.content = result.choices[0].message.content or ""
            response.input_tokens = getattr(result.usage, "prompt_tokens", 0)
            response.output_tokens = getattr(result.usage, "completion_tokens", 0)
            response.success = True

        except Exception as e:
            response.success = False
            response.error = f"{type(e).__name__}: {e}"
            if self.verbose:
                print(f"    [LLM] {model_key} ({effective_model_id}) error: {response.error}")

        response.latency_sec = round(time.time() - t0, 2)

        in_cost = (response.input_tokens / 1000) * model_cfg["cost_per_1k_input"]
        out_cost = (response.output_tokens / 1000) * model_cfg["cost_per_1k_output"]
        response.cost_usd = round(in_cost + out_cost, 6)

        return response

    def complete(
        self,
        prompt: str,
        system: str = "",
        task: str = "general",
        temperature: float | None = None,
        max_tokens: int | None = None,
        slot: str = "primary",
    ) -> LLMResponse:
        """Send a prompt to the LLM with automatic fallback."""
        ok, reason = self._check_budget()
        if not ok:
            return LLMResponse(
                success=False,
                error=f"Budget exhausted: {reason}",
                task=task,
            )

        temp = (
            temperature
            if temperature is not None
            else TASK_TEMPERATURES.get(task, 0.4)
        )
        max_tok = max_tokens or self.budget["max_tokens_per_call"]

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        primary_slot = slot if slot in MODELS else "primary"
        fallback_slot = "fallback" if primary_slot != "fallback" else "primary"

        response = self._try_with_retries(messages, primary_slot, max_tok, temp)

        if not response.success and fallback_slot in MODELS:
            if self.verbose:
                print(f"    [LLM] {primary_slot} failed, trying {fallback_slot}...")
            response = self._try_with_retries(messages, fallback_slot, max_tok, temp)

        response.task = task

        self.session_calls += 1
        if isinstance(response, LLMResponse):
            self.session_cost_usd += response.cost_usd
            self.session_tokens_in += response.input_tokens
            self.session_tokens_out += response.output_tokens
            _log_cost(response)

        if self.verbose and response.success:
            print(
                f"    [LLM] {response.role}/{response.model}: "
                f"{response.input_tokens}+{response.output_tokens} tokens, "
                f"${response.cost_usd:.4f}, {response.latency_sec}s"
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
    ) -> LLMResponse:
        """Request structured JSON output from the LLM."""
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
                error=f"Budget exhausted: {reason}",
                task=task,
            )

        temp = (
            temperature
            if temperature is not None
            else TASK_TEMPERATURES.get(task, 0.4)
        )
        max_tok = max_tokens or self.budget["max_tokens_per_call"]

        messages = [
            {"role": "system", "content": full_system},
            {"role": "user", "content": prompt},
        ]

        primary_slot = slot if slot in MODELS else "primary"
        fallback_slot = "fallback" if primary_slot != "fallback" else "primary"

        response = self._try_with_retries(
            messages, primary_slot, max_tok, temp, json_mode=True
        )
        if response.success and response.content:
            response.parsed, response.error = self._parse_json_payload(response.content)
            if response.error and self.verbose:
                print(f"    [LLM] {primary_slot} JSON parse error: {response.error}")

        if (not response.success or response.parsed is None) and fallback_slot in MODELS:
            if self.verbose:
                print(f"    [LLM] {primary_slot} JSON failed, trying {fallback_slot}...")
            fb_resp = self._try_with_retries(
                messages, fallback_slot, max_tok, temp, json_mode=True
            )
            if fb_resp.success and fb_resp.content:
                fb_resp.parsed, fb_resp.error = self._parse_json_payload(fb_resp.content)
                if fb_resp.error and self.verbose:
                    print(f"    [LLM] {fallback_slot} JSON parse error: {fb_resp.error}")
            response = fb_resp

        response.task = task

        self.session_calls += 1
        if isinstance(response, LLMResponse):
            self.session_cost_usd += response.cost_usd
            self.session_tokens_in += response.input_tokens
            self.session_tokens_out += response.output_tokens
            _log_cost(response)

        if self.verbose and response.success:
            print(
                f"    [LLM] {response.role}/{response.model}: "
                f"{response.input_tokens}+{response.output_tokens} tokens, "
                f"${response.cost_usd:.4f}, {response.latency_sec}s"
            )

        return response

    def _try_with_retries(
        self,
        messages: list[dict],
        model_key: str,
        max_tokens: int,
        temperature: float,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Try a model with retries."""
        max_retries = self.budget["max_retries"]
        delay = self.budget["retry_delay_sec"]

        last_response = LLMResponse(success=False, error="no attempts made")
        for attempt in range(max_retries + 1):
            if attempt > 0:
                if self.verbose:
                    print(f"    [LLM] Retry {attempt}/{max_retries} after {delay}s...")
                time.sleep(delay)
                delay *= 2

            response = self._call_model(
                messages=messages,
                model_key=model_key,
                max_tokens=max_tokens,
                temperature=temperature,
                json_mode=json_mode,
            )
            if response.success:
                return response
            last_response = response

        return last_response

    def session_summary(self) -> dict:
        """Return summary of this session's LLM usage."""
        return {
            "calls": self.session_calls,
            "cost_usd": round(self.session_cost_usd, 4),
            "tokens_in": self.session_tokens_in,
            "tokens_out": self.session_tokens_out,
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
