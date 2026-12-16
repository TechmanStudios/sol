"""
SOL-AMB: Autopoietic Mathematical Bootstrapping Package for SOL
===============================================================
Bridges empirical `claim_compiler.py` traces, Gemini 4 (`Carbon` / `Neon`)
open-ended conjecture & proof synthesis, real Lean 4.36.0 (`K_0`) proof
verification, `SovereignPacket` / `PromotionCourt` governance, Phase 3
Ontological Genesis (`Xi_t > Xi_crit`), and live Realizer compilation (`R`)
accelerating:
  1. Discrete `Lumina`/`LogosVM` synthesis (`agentic_inventor.py`),
  2. Continuous 140-node / 845-edge `SOLEngine` manifold dynamics, and
  3. `SOL-WAVEGUIDE-RC2` Proof-Carrying Wideword / Prefix-Carry / PDM passes.
"""

from .conjecture_foundry import SOLConjectureFoundry
from .continuous_inventor import (
    AMBContinuousPhysicsRegistry,
    AMBContinuousPhysicsRunner,
    AMBContinuousRSISession,
    AMBContinuousSessionReport,
    ContinuousEvaluationTelemetry,
    ContinuousProtocolQuery,
    build_continuous_manifold_frontier_suite,
)
from .contracts import (
    AutopoieticUtilityReceipt,
    ComputableGuardContract,
    GenesisConjectureCapsule,
    KernelVerificationReceipt,
    SymbolicConjectureCapsule,
)
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import (
    LLMConjectureSynthesizer,
    ScriptedReplayLLMBackend,
    SolLLMBackend,
    SynthesizedContinuousPhysicsResult,
    SynthesizedWaveguideResult,
)
from .persistent_store import (
    DEFAULT_THEOREM_LEDGER_PATH,
    AMBPersistentTheoremStore,
    HydrationReport,
)
from .promotion_gate import AMBPromotionCourt
from .realizer_dsl import (
    CompiledASTRewritePass,
    CompiledBarrierPass,
    CompiledContinuousPhysicsPass,
    CompiledWaveguidePass,
    ContinuousPhysicsSpec,
    EquationalRewriteSpec,
    GateCloneBarrierSpec,
    WaveguidePhysicsSpec,
    compile_continuous_physics_spec,
    compile_equational_rewrite,
    compile_gate_clone_barrier,
    compile_waveguide_physics_spec,
    lakatos_check_continuous_physics,
    lakatos_check_equational_rewrite,
    lakatos_check_gate_clone_barrier,
    lakatos_check_waveguide_physics,
)
from .realizer_inventor import AMBAcceleratedInventor, AMBRealizerRegistry
from .rsi_bridge import (
    AMBRSISession,
    AMBRSISessionReport,
    build_open_ended_frontier_suite,
    run_amb_consolidation_cycle,
)
from .waveguide_inventor import (
    AMBWaveguidePassRegistry,
    AMBWaveguideRSISession,
    AMBWaveguideRunner,
    AMBWaveguideSessionReport,
    WaveguideEvaluationTelemetry,
    WaveguideWorkloadQuery,
    build_waveguide_pcc_frontier_suite,
)

__all__ = [
    "AutopoieticUtilityReceipt",
    "ComputableGuardContract",
    "GenesisConjectureCapsule",
    "KernelVerificationReceipt",
    "SymbolicConjectureCapsule",
    "LeanKernelRanger",
    "AMBPromotionCourt",
    "SOLConjectureFoundry",
    "AMBAcceleratedInventor",
    "AMBRealizerRegistry",
    "EquationalRewriteSpec",
    "GateCloneBarrierSpec",
    "ContinuousPhysicsSpec",
    "WaveguidePhysicsSpec",
    "CompiledASTRewritePass",
    "CompiledBarrierPass",
    "CompiledContinuousPhysicsPass",
    "CompiledWaveguidePass",
    "compile_equational_rewrite",
    "compile_gate_clone_barrier",
    "compile_continuous_physics_spec",
    "compile_waveguide_physics_spec",
    "lakatos_check_equational_rewrite",
    "lakatos_check_gate_clone_barrier",
    "lakatos_check_continuous_physics",
    "lakatos_check_waveguide_physics",
    "LLMConjectureSynthesizer",
    "SynthesizedContinuousPhysicsResult",
    "SynthesizedWaveguideResult",
    "SolLLMBackend",
    "ScriptedReplayLLMBackend",
    "AMBRSISession",
    "AMBRSISessionReport",
    "build_open_ended_frontier_suite",
    "run_amb_consolidation_cycle",
    "ContinuousProtocolQuery",
    "ContinuousEvaluationTelemetry",
    "AMBContinuousPhysicsRegistry",
    "AMBContinuousPhysicsRunner",
    "AMBContinuousRSISession",
    "AMBContinuousSessionReport",
    "build_continuous_manifold_frontier_suite",
    "WaveguideWorkloadQuery",
    "WaveguideEvaluationTelemetry",
    "AMBWaveguidePassRegistry",
    "AMBWaveguideRunner",
    "AMBWaveguideRSISession",
    "AMBWaveguideSessionReport",
    "build_waveguide_pcc_frontier_suite",
    "AMBPersistentTheoremStore",
    "HydrationReport",
    "DEFAULT_THEOREM_LEDGER_PATH",
]
