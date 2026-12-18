"""
SOL LLM Integration Layer
===========================
Provides LLM-powered intelligence for the SOL RSI pipeline via
OpenAI-compatible providers configured in models.json.

Current default provider can be switched (e.g., GitHub Models, OpenAI,
Modal GLM-5 proxy endpoints, etc.) without code changes.
"""

from .client import (
    LLMResponse,
    SolLLM,
    extract_gemini_interaction_telemetry,
    run_gemini_interaction_with_tools,
)
from .prompts import PromptLibrary

__all__ = [
    "SolLLM",
    "LLMResponse",
    "PromptLibrary",
    "extract_gemini_interaction_telemetry",
    "run_gemini_interaction_with_tools",
]
