"""
SOL Continuous Semantic Manifold (`csm`) Package
================================================
Unifies SOL's three physical/computational substrates (`discrete_wave_rk4`,
`riemannian_sheaf_kernel`, `wideword_waveguide_shadow`) and machine-checked
`Omega_CSM` mathematical law (`Theorems 1-3`) into a single canonical package.
"""
from __future__ import annotations

from .backends import (
    CSMBackendResult,
    DiscreteWaveRK4Backend,
    NeuroSymbolicLeanPCCBackend,
    RiemannianSheafKernelBackend,
    UnifiedCSMBackendRegistry,
    WideWordWaveguideShadowBackend,
    verify_sacred_core_integrity,
)
from .omega_law import (
    TheoremProofCertificate,
    build_sacred_core_scalar_sheaf_operators,
    prove_all_omega_csm_theorems,
    verify_theorem1_sheaf_fluid_isomorphism,
    verify_theorem2_orthogonal_epistemic_reciprocity,
    verify_theorem3_csm_lyapunov_contraction,
)

__all__ = [
    "CSMBackendResult",
    "DiscreteWaveRK4Backend",
    "NeuroSymbolicLeanPCCBackend",
    "RiemannianSheafKernelBackend",
    "TheoremProofCertificate",
    "UnifiedCSMBackendRegistry",
    "WideWordWaveguideShadowBackend",
    "build_sacred_core_scalar_sheaf_operators",
    "prove_all_omega_csm_theorems",
    "verify_sacred_core_integrity",
    "verify_theorem1_sheaf_fluid_isomorphism",
    "verify_theorem2_orthogonal_epistemic_reciprocity",
    "verify_theorem3_csm_lyapunov_contraction",
]
