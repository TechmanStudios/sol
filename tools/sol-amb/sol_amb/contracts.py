#!/usr/bin/env python3
"""
Formal Interface Contracts for `tools/sol-amb/` (Phase 1 v1.1 + Phase 3 Genesis).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional, Tuple


CompilationChannel = Literal[
    "tautology",
    "Ia_exact_fast_forward",
    "Ib_interval_enclosure",
    "II_barrier_prune",
    "III_symmetry_quotient",
    "IV_reflection_tactic",
]


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ComputableGuardContract:
    """Seam F compliant total computable conservative guard classifier."""
    guard_id: str
    description: str
    worst_case_ops: int
    guard_source_tag: str

    @property
    def guard_sha256(self) -> str:
        return sha256_text(f"{self.guard_id}:{self.worst_case_ops}:{self.guard_source_tag}")


@dataclass
class SymbolicConjectureCapsule:
    """Phase 1 fixed-ontology (`Delta_L = empty`) conjecture & proof obligation."""
    capsule_id: str
    claim_pattern: str
    source_claim_text: str
    channel: CompilationChannel
    guard: ComputableGuardContract
    lean_theorem_full_name: str
    target_pass_id: str
    target_transform_sha256: str
    ast_interface_bits: int
    entailed_claim_ids: Tuple[str, ...] = ()
    lakatos_counterexamples: List[Dict[str, Any]] = field(default_factory=list)
    inline_lean_snippet: Optional[str] = None


@dataclass
class GenesisConjectureCapsule:
    """Phase 3 Morphogenesis (`Delta_L != empty`) Genesis Capsule emitted when `Xi_t > Xi_crit`."""
    capsule_id: str
    functor_kind: Literal["G_quot", "G_adj_dual", "G_inv", "G_obs"]
    xi_trigger_value: float
    channel: CompilationChannel
    guard: ComputableGuardContract
    lean_type_decl_name: str
    lean_inhabitation_thm: str
    lean_bridge_theorem_name: str
    target_pass_id: str
    target_transform_sha256: str
    definitional_bits: int
    bridge_ast_bits: int
    entailed_claim_ids: Tuple[str, ...] = ()
    precondition_collapse_bits: int = 0
    inline_lean_snippet: Optional[str] = None


@dataclass(frozen=True)
class KernelVerificationReceipt:
    """Immutable Verification Kernel (`K_0` = Lean 4) receipt."""
    capsule_id: str
    lean_version: str
    theorem_full_name: str
    kernel_exit_zero: bool
    axioms_used: Tuple[str, ...]
    no_sorry_or_custom_axioms: bool
    binds_transform_verified: bool
    genesis_positivity_and_inhabitation_ok: bool
    rejection_reason: str = ""
    compiler_diagnostics: str = ""
    verification_latency_sec: float = 0.0

    @property
    def approved(self) -> bool:
        return (
            self.kernel_exit_zero
            and self.no_sorry_or_custom_axioms
            and self.binds_transform_verified
            and self.genesis_positivity_and_inhabitation_ok
        )


@dataclass(frozen=True)
class AutopoieticUtilityReceipt:
    """Computable `U` (Phase 1) or `V` (Phase 3 Genesis with Definitional Tax) receipt."""
    capsule_id: str
    is_genesis: bool
    delta_i_mdl_bits: float
    delta_w_log_speedup: float
    delta_h_bar_stationary: float
    definitional_tax_bits: int
    total_score: float
    threshold: float
    promoted: bool
