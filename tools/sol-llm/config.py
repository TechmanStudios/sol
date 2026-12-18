"""
SOL LLM — Model Configuration
================================
Loads model slots, budgets, and temperatures from models.json.
Falls back to hardcoded defaults if the JSON file is missing.

Supports multi-provider routing including keyless Google Cloud Agent Platform /
Vertex AI (`provider = "vertex"`, `aiplatform.googleapis.com`) alongside AI Studio
(`"google"`), GitHub Models (`"github"`), OpenAI, and Anthropic.

To change models, edit models.json or run:
    python tools/sol-llm/update_models.py set primary <model-id>
"""

import json
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Load external config (models.json) with hardcoded fallback
# ---------------------------------------------------------------------------
_CONFIG_DIR = Path(__file__).resolve().parent
_MODELS_JSON = _CONFIG_DIR / "models.json"


def _load_json_config() -> dict:
    """Load models.json if it exists, otherwise return empty dict."""
    if _MODELS_JSON.exists():
        with open(_MODELS_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def load_config() -> dict:
    """Public helper returning the parsed models.json dictionary alongside normalized MODELS."""
    cfg = _load_json_config()
    if "slots" in cfg and "models" not in cfg:
        cfg["models"] = cfg["slots"]
    return cfg


def _save_json_config(cfg: dict) -> None:
    """Write config back to models.json."""
    with open(_MODELS_JSON, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
        f.write("\n")


def resolve_vertex_endpoint(
    project_id: str | None = None,
    location: str | None = None,
) -> str:
    """Build the OpenAI-compatible Gemini Enterprise Agent Platform / Vertex AI URL."""
    proj = (
        (project_id or "").strip()
        or os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
        or os.environ.get("GCP_PROJECT", "").strip()
    )
    loc = (
        (location or "").strip()
        or os.environ.get("GOOGLE_CLOUD_LOCATION", "global").strip()
        or "global"
    )
    host = (
        "aiplatform.googleapis.com"
        if loc == "global"
        else f"{loc}-aiplatform.googleapis.com"
    )
    if not proj:
        return f"https://{host}/v1"
    return (
        f"https://{host}/v1/projects/{proj}"
        f"/locations/{loc}/endpoints/openapi"
    )


_CFG = _load_json_config()

# ---------------------------------------------------------------------------
# Provider registry (merges models.json with built-in cloud providers)
# ---------------------------------------------------------------------------
_DEFAULT_PROVIDERS = {
    "github": {
        "name": "GitHub Models",
        "endpoint": "https://models.inference.ai.azure.com",
        "env_var": "GITHUB_TOKEN",
        "sdk": "openai",
    },
    "google": {
        "name": "Google (Gemini AI Studio)",
        "endpoint": "https://generativelanguage.googleapis.com",
        "env_var": "GOOGLE_API_KEY",
        "fallback_env_var": "GEMINI_API_KEY",
        "sdk": "openai",
    },
    "vertex": {
        "name": "Google Cloud Vertex AI / Agent Platform",
        "endpoint": resolve_vertex_endpoint(),
        "env_var": "GOOGLE_CLOUD_PROJECT",
        "location_env_var": "GOOGLE_CLOUD_LOCATION",
        "default_location": "global",
        "auth": "adc",
        "sdk": "openai",
    },
    "openai": {
        "name": "OpenAI (Direct)",
        "endpoint": "https://api.openai.com/v1",
        "env_var": "OPENAI_API_KEY",
        "sdk": "openai",
    },
    "anthropic": {
        "name": "Anthropic (Claude)",
        "endpoint": "https://api.anthropic.com",
        "env_var": "ANTHROPIC_API_KEY",
        "sdk": "anthropic",
    },
}

_providers = dict(_DEFAULT_PROVIDERS)
_providers.update(_CFG.get("providers", {}))
# Ensure "vertex" always exists even when models.json predates GCP migration
_providers.setdefault("vertex", _DEFAULT_PROVIDERS["vertex"])

_github_provider = _providers.get("github", {})
GITHUB_MODELS_ENDPOINT = _github_provider.get(
    "endpoint", "https://models.inference.ai.azure.com"
)

PROVIDERS = _providers

# ---------------------------------------------------------------------------
# Model registry — loaded from models.json slots
# ---------------------------------------------------------------------------
_json_slots = _CFG.get("slots", {})

if _json_slots:
    MODELS = {}
    for slot_name, slot_data in _json_slots.items():
        MODELS[slot_name] = {
            "id": slot_data["id"],
            "name": slot_data.get("name", slot_data["id"]),
            "role": slot_name,
            "provider": slot_data.get("provider", "github"),
            "context_window": slot_data.get("context_window", 128_000),
            "cost_per_1k_input": slot_data.get("cost_per_1k_input", 0.004),
            "cost_per_1k_cached_input": slot_data.get(
                "cost_per_1k_cached_input", slot_data.get("cost_per_1k_input", 0.004)
            ),
            "cost_per_1k_output": slot_data.get("cost_per_1k_output", 0.020),
            "is_reasoning": slot_data.get("is_reasoning", False),
        }
else:
    MODELS = {
        "primary": {
            "id": "gemini-4-carbon",
            "name": "Gemini 4 Carbon",
            "role": "primary",
            "provider": "google",
            "context_window": 1_048_576,
            "cost_per_1k_input": 0.004,
            "cost_per_1k_cached_input": 0.0002,
            "cost_per_1k_output": 0.020,
            "is_reasoning": True,
        },
        "fallback": {
            "id": "gemini-4-neon",
            "name": "Gemini 4 Neon",
            "role": "fallback",
            "provider": "google",
            "context_window": 1_048_576,
            "cost_per_1k_input": 0.003,
            "cost_per_1k_cached_input": 0.00015,
            "cost_per_1k_output": 0.015,
            "is_reasoning": True,
        },
        "reasoning": {
            "id": "gemini-4-carbon",
            "name": "Gemini 4 Carbon",
            "role": "reasoning",
            "provider": "google",
            "context_window": 1_048_576,
            "cost_per_1k_input": 0.004,
            "cost_per_1k_cached_input": 0.0002,
            "cost_per_1k_output": 0.020,
            "is_reasoning": True,
        },
    }

# ---------------------------------------------------------------------------
# Budget & safety defaults
# ---------------------------------------------------------------------------
DEFAULT_BUDGET = _CFG.get(
    "budget",
    {
        "max_tokens_per_call": 12288,
        "max_calls_per_cycle": 1000,
        "max_cost_per_cycle_usd": 25.00,
        "max_cost_per_day_usd": 25.00,
        "max_calls_per_minute": 300,
        "max_calls_per_day": 10000,
        "max_retries": 2,
        "retry_delay_sec": 4.0,
        "timeout_sec": 300,
    },
)

# ---------------------------------------------------------------------------
# Temperature, reasoning_effort & max_tokens defaults per task type
# ---------------------------------------------------------------------------
TASK_TEMPERATURES = _CFG.get(
    "temperatures",
    {
        "hypothesis": 0.7,
        "morphism_proposal": 0.45,
        "interpretation": 0.3,
        "claim_draft": 0.2,
        "consolidation": 0.4,
        "question_gen": 0.6,
        "theorem_synthesis": 0.2,
        "proof_repair": 0.1,
        "red_team_falsifier": 0.5,
    },
)

TASK_REASONING_EFFORTS = _CFG.get(
    "reasoning_efforts",
    {
        "red_team_falsifier": "high",
        "lakatos_adversarial_audit": "high",
        "counterexample_search": "high",
        "physics_morphism_search": "high",
        "morphism_proposal": "high",
        "code_generation": "high",
        "hypothesis": "low",
        "interpretation": "low",
        "claim_draft": "low",
        "question_gen": "low",
        "consolidation": "low",
        "lean_proof_repair": "low",
        "proof_repair": "low",
        "theorem_synthesis": "low",
    },
)

TASK_MAX_TOKENS = _CFG.get(
    "task_max_tokens",
    {
        "red_team_falsifier": 16384,
        "lakatos_adversarial_audit": 16384,
        "counterexample_search": 24576,
        "physics_morphism_search": 24576,
        "morphism_proposal": 24576,
        "code_generation": 24576,
        "hypothesis": 4096,
        "interpretation": 4096,
        "claim_draft": 4096,
        "question_gen": 4096,
        "consolidation": 8192,
        "lean_proof_repair": 8192,
        "proof_repair": 8192,
        "theorem_synthesis": 8192,
    },
)
