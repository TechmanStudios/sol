#!/usr/bin/env python3
"""
Offline Unit Tests for Thinking-Inclusive `SolLLM` Token/Cost Metering,
Per-Task `reasoning_effort`, Zero-Unlogged Fallback Spinouts, Single-Layer
`OpenAI(max_retries=0)` Configuration, and Instant Fatal-Quota Circuit Breaking.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_LLM = _SOL_ROOT / "tools" / "sol-llm"
for _p in (_PKG_ROOT, _SOL_LLM):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from client import SolLLM, extract_usage_tokens
from sol_amb.manifold_morph_engine import AdaptiveBudgetGovernor


def _make_mock_completion(
    content: str,
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    reasoning_tokens: int = 0,
    cached_tokens: int = 0,
    finish_reason: str = "stop",
) -> Any:
    usage = SimpleNamespace(
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=total_tokens,
        completion_tokens_details=SimpleNamespace(reasoning_tokens=reasoning_tokens),
        prompt_tokens_details=SimpleNamespace(cached_tokens=cached_tokens),
    )
    choice = SimpleNamespace(
        message=SimpleNamespace(content=content),
        finish_reason=finish_reason,
    )
    return SimpleNamespace(choices=[choice], usage=usage)


def test_extract_usage_tokens_gemini_and_openai_conventions() -> None:
    # 1. Gemini OpenAI-compat 0-visible-output thinking spinout (32,768 hidden thinking tokens!)
    spinout_usage = SimpleNamespace(
        prompt_tokens=2467,
        completion_tokens=0,
        total_tokens=2467 + 32768,
        completion_tokens_details=None,
        prompt_tokens_details=None,
    )
    u1 = extract_usage_tokens(spinout_usage)
    assert u1["input_tokens"] == 2467
    assert u1["visible_output_tokens"] == 0
    assert u1["thinking_tokens"] == 32768
    assert u1["output_tokens"] == 32768
    assert u1["total_tokens"] == 35235

    # 2. Gemini OpenAI-compat normal response (1,100 visible + 5,000 thinking in total_tokens)
    gem_usage = SimpleNamespace(
        prompt_tokens=2500,
        completion_tokens=1100,
        total_tokens=8600,
        completion_tokens_details=SimpleNamespace(reasoning_tokens=5000),
        prompt_tokens_details=SimpleNamespace(cached_tokens=500),
    )
    u2 = extract_usage_tokens(gem_usage)
    assert u2["input_tokens"] == 2500
    assert u2["cached_input_tokens"] == 500
    assert u2["visible_output_tokens"] == 1100
    assert u2["thinking_tokens"] == 5000
    assert u2["output_tokens"] == 6100

    # 3. OpenAI native convention (completion_tokens=6100 already includes reasoning_tokens=5000)
    oai_usage = SimpleNamespace(
        prompt_tokens=2500,
        completion_tokens=6100,
        total_tokens=8600,
        completion_tokens_details=SimpleNamespace(reasoning_tokens=5000),
        prompt_tokens_details=None,
    )
    u3 = extract_usage_tokens(oai_usage)
    assert u3["visible_output_tokens"] == 1100
    assert u3["thinking_tokens"] == 5000
    assert u3["output_tokens"] == 6100  # Zero double-counting!


def test_truncation_spinout_logs_both_attempts_and_downgrades_fallback_effort(tmp_path: Path) -> None:
    ledger_file = tmp_path / "test_ledger.jsonl"
    llm = SolLLM(verbose=False, ledger_path=ledger_file)

    recorded_kwargs: List[Dict[str, Any]] = []

    def _fake_create(**kwargs: Any) -> Any:
        recorded_kwargs.append(kwargs)
        if len(recorded_kwargs) == 1:
            # Primary (Carbon) spins out at finish_reason="length" after 8,000 thinking tokens
            return _make_mock_completion(
                content="",
                prompt_tokens=2000,
                completion_tokens=0,
                total_tokens=10000,
                finish_reason="length",
            )
        # Fallback (Neon) receives downgraded effort="low" and emits valid JSON
        return _make_mock_completion(
            content='{"ok": true}',
            prompt_tokens=2020,
            completion_tokens=120,
            total_tokens=2640,  # 500 thinking + 120 visible = 620 output
            finish_reason="stop",
        )

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=_fake_create)))
    llm._clients["google"] = fake_client

    resp = llm.complete_json(
        prompt="Synthesize theorem",
        system="Return JSON",
        schema={"ok": "boolean"},
        task="theorem_synthesis",
        slot="reasoning",
    )

    assert resp.success and resp.parsed == {"ok": True}
    assert len(recorded_kwargs) == 2
    assert recorded_kwargs[0]["reasoning_effort"] == "medium"
    assert recorded_kwargs[1]["reasoning_effort"] == "low"

    # BOTH HTTP attempts (Carbon spinout + Neon fallback) must be counted in session_cost_usd & ledger!
    # Attempt 1 (Carbon: 2k * $0.004 + 8k * $0.020) = $0.008 + $0.160 = $0.168
    # Attempt 2 (Neon: 2.02k * $0.003 + 0.62k * $0.015) = $0.00606 + $0.0093 = $0.01536
    assert llm.session_calls == 2
    assert llm.session_thinking_tokens == 8000 + 500
    assert llm.session_visible_tokens_out == 120
    assert llm.session_tokens_out == 8620
    assert abs(llm.session_cost_usd - (0.168 + 0.01536)) < 1e-5

    rows = [json.loads(line) for line in ledger_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 2
    assert rows[0]["thinking_tokens"] == 8000
    assert rows[1]["thinking_tokens"] == 500


def test_fatal_quota_circuit_breaker_halts_in_one_call_without_retry_storm(tmp_path: Path) -> None:
    ledger_file = tmp_path / "quota_ledger.jsonl"
    llm = SolLLM(
        budget={"max_retries": 3, "retry_delay_sec": 0.01},
        verbose=False,
        ledger_path=ledger_file,
    )

    http_attempts = 0

    def _quota_429(**_kwargs: Any) -> Any:
        nonlocal http_attempts
        http_attempts += 1
        raise RuntimeError(
            "Error code: 429 - Your project has exceeded its monthly spending cap. "
            "Please go to AI Studio at https://aistudio.google.com/spend"
        )

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=_quota_429)))
    llm._clients["google"] = fake_client

    resp = llm.complete_json(prompt="test", task="theorem_synthesis", slot="reasoning")
    assert not resp.success
    assert resp.fatal_quota
    # Must fire EXACTLY 1 HTTP request (0 retries on Carbon, 0 fallback to Neon!)
    assert http_attempts == 1
    assert llm.fatal_quota_error is not None

    gov = AdaptiveBudgetGovernor(min_target_usd=0.50, max_target_usd=1.25, hard_cap_usd=1.50)
    assert not gov.can_launch_wave(llm, force_if_unsolved=True)
    assert not gov.needs_pareto_deepening(llm)

    # Subsequent calls short-circuit immediately without touching HTTP
    resp2 = llm.complete_json(prompt="test2", task="red_team_falsifier", slot="fallback")
    assert not resp2.success and resp2.fatal_quota
    assert http_attempts == 1


def test_openai_client_configured_with_zero_sdk_retries_and_timeout(monkeypatch: Any, tmp_path: Path) -> None:
    monkeypatch.setenv("GOOGLE_API_KEY", "dummy-test-key")
    llm = SolLLM(budget={"timeout_sec": 142}, verbose=False, ledger_path=tmp_path / "l.jsonl")
    client = llm._get_client_for_model("reasoning")
    assert client.max_retries == 0
    assert float(client.timeout) == 142.0
