#!/usr/bin/env python3
"""
AMBPromotionCourt: Combines SOL's Sovereign `PromotionCourt`, `LeanKernelRanger` (`K_0`),
and the Computable Autopoietic Utility (`U`) / Ontological Genesis Utility (`V`) Gates.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI_LIB = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_SOL_CORE, _SOL_RSI_LIB):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from coding_library.sovereign_domain.evidence_packet import SovereignPacket
from coding_library.sovereign_domain.promotion_court import PromotionCourt

from .contracts import (
    AutopoieticUtilityReceipt,
    GenesisConjectureCapsule,
    KernelVerificationReceipt,
    SymbolicConjectureCapsule,
    sha256_text,
)
from .lean_kernel_ranger import LeanKernelRanger


class AMBPromotionCourt:
    """
    Two-Stage Promotion Court enforcing AMB Theorem 1, Theorem 3, and Theorem 7:
      Stage A (`K_0`): `LeanKernelRanger` machine-checks the Lean 4 proof & operator binding.
      Stage B (`U`/`V`): Evaluates computable MDL compression, net runtime speedup (charging
                         pass-dispatch and guard-check ops!), stationary cumulative-union
                         horizon expansion, and (for Genesis Capsules) the Definitional Tax.
    """

    def __init__(
        self,
        kernel_ranger: LeanKernelRanger,
        unexplained_claims_bits: Optional[Dict[str, int]] = None,
        alpha: float = 0.05,
        beta: float = 1.0,
        gamma: float = 4.0,
        kappa: float = 0.08,
        tau_promote: float = 0.15,
        tau_genesis: float = 0.30,
    ) -> None:
        self.kernel_ranger = kernel_ranger
        self.sovereign_court = PromotionCourt()
        self.unexplained_claims_bits: Dict[str, int] = dict(unexplained_claims_bits or {})
        self.entailed_claim_ids: Set[str] = set()
        self.cumulative_horizon_ids: Set[str] = set()
        self.active_interface_bits: int = 0
        self.active_def_bits: int = 0

        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.kappa = kappa
        self.tau_promote = tau_promote
        self.tau_genesis = tau_genesis

    def current_mdl_length(self) -> int:
        residual = sum(
            bits for cid, bits in self.unexplained_claims_bits.items() if cid not in self.entailed_claim_ids
        )
        return self.active_def_bits + self.active_interface_bits + residual

    def adjudicate(
        self,
        capsule: Union[SymbolicConjectureCapsule, GenesisConjectureCapsule],
        benchmark_Work_before: Dict[str, Tuple[bool, float, float]],
        benchmark_Work_after: Dict[str, Tuple[bool, float, float]],
        mission_id: str = "SOL_AMB_MISSION",
    ) -> Tuple[bool, KernelVerificationReceipt, Optional[AutopoieticUtilityReceipt]]:
        """
        `benchmark_Work_*` maps `query_id -> (solved_within_budget, work_ops, stationary_weight_mu0)`.
        """
        mission_tag = f"{mission_id}_{capsule.capsule_id}"
        k_receipt, k_packet = self.kernel_ranger.verify_capsule(capsule, mission_id=mission_tag)
        self.sovereign_court.submit_packet(k_packet)

        if not k_receipt.approved:
            assert not self.sovereign_court.evaluate_promotion(mission_tag)
            return False, k_receipt, None

        # Stage B: Computable Autopoietic Utility (`U` or `V`)
        is_genesis = isinstance(capsule, GenesisConjectureCapsule)
        saved_claim_bits = sum(
            self.unexplained_claims_bits.get(cid, 0)
            for cid in capsule.entailed_claim_ids
            if cid not in self.entailed_claim_ids
        )

        if isinstance(capsule, GenesisConjectureCapsule):
            stmt_bits = capsule.bridge_ast_bits
            def_tax_bits = capsule.definitional_bits
            delta_mdl = float(saved_claim_bits + capsule.precondition_collapse_bits - stmt_bits)
            threshold = self.tau_genesis
        else:
            stmt_bits = capsule.ast_interface_bits
            def_tax_bits = 0
            delta_mdl = float(saved_claim_bits - stmt_bits)
            threshold = self.tau_promote

        delta_w_log = 0.0
        delta_h_bar = 0.0
        for qid, (solved_old, w_old, mu0_w) in benchmark_Work_before.items():
            solved_new, w_new, _ = benchmark_Work_after[qid]
            delta_w_log += mu0_w * math.log(max(1e-9, w_old) / max(1e-9, w_new))
            if solved_new and (qid not in self.cumulative_horizon_ids) and (not solved_old):
                delta_h_bar += mu0_w

        total_score = (
            self.alpha * delta_mdl
            + self.beta * delta_w_log
            + self.gamma * delta_h_bar
            - self.kappa * def_tax_bits
        )
        promoted = total_score >= threshold

        u_receipt = AutopoieticUtilityReceipt(
            capsule_id=capsule.capsule_id,
            is_genesis=is_genesis,
            delta_i_mdl_bits=delta_mdl,
            delta_w_log_speedup=delta_w_log,
            delta_h_bar_stationary=delta_h_bar,
            definitional_tax_bits=def_tax_bits,
            total_score=total_score,
            threshold=threshold,
            promoted=promoted,
        )

        u_packet = SovereignPacket(
            packet_id=f"PKT_UTIL_{capsule.capsule_id}",
            domain="sol_amb_utility",
            level=6,
            actor="AutopoieticUtilityGate",
            actor_type="court",
            mission_id=mission_tag,
            claim=f"Thermodynamic utility evaluation for {capsule.capsule_id}",
            evidence={
                "delta_i_mdl_bits": delta_mdl,
                "delta_w_log_speedup": delta_w_log,
                "delta_h_bar_stationary": delta_h_bar,
                "definitional_tax_bits": def_tax_bits,
                "total_score": total_score,
                "threshold": threshold,
            },
            invariants_checked=["SEAM_C_COMPUTABLE_MDL", "SEAM_E_STATIONARY_HORIZON", "SEAM_F_GUARD_COST"],
            artifacts=[],
            recommendation="promote" if promoted else "reject",
            confidence=1.0,
            reproducibility_hash=sha256_text(f"{capsule.capsule_id}:{total_score:.6f}:{promoted}"),
        )
        self.sovereign_court.submit_packet(u_packet)
        court_ok = self.sovereign_court.evaluate_promotion(mission_tag)
        final_ok = promoted and court_ok

        if final_ok:
            self.entailed_claim_ids.update(capsule.entailed_claim_ids)
            self.active_interface_bits += stmt_bits
            self.active_def_bits += def_tax_bits
            for qid, (solved_new, _, _) in benchmark_Work_after.items():
                if solved_new:
                    self.cumulative_horizon_ids.add(qid)

        return final_ok, k_receipt, u_receipt
