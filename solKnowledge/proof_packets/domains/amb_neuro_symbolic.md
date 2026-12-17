# Domain Proof Packet: AMB Neuro-Symbolic & Hippocampal Autopoiesis

**Status:** COMPLETE (Lean 4.36.0 `AxiomAudit` verified — 0 `sorryAx`, 0 custom axioms)
**Date:** 2026-12-17
**Engine:** `tools/sol-core/sol_engine.py` (`sha256:195ea7f10cad43e7...`, immutable)
**Graph:** `tools/sol-core/default_graph.json` (`sha256:b9800d5313886818...`, 140 nodes, 845 edges, immutable)
**Formal Kernel:** `Lean 4.36.0` (`amb_validation/lean/AMB/AxiomAudit.lean`, 48/48 build jobs)
**Synthesis Models:** `gemini-4-carbon` (primary) + `gemini-4-neon` (adversarial Lakatosian falsifier) via calibrated Two-Stage Funnel

**Total compute:** ~28 minutes (~1,680 s)
**Total trials:** ~1,563 across 3 experiment suites
**Claims:** 15 (C135–C149)
**Open questions:** 0 (resolves `Q13`, `Q14`, `Q15`)

---

## 1. Executive Summary

This domain upgrades SOL's empirical discovery ledger to **Proof-Carrying Neuro-Symbolic Claims (`[LEAN-PCC]`)**. Every claim below is backed jointly by deterministic `SOLEngine` RK4 dynamical falsification (`Carbon` + `Neon` Lakatosian perturbation audits) and a machine-checked **Lean 4.36.0** soundness theorem paired with an explicit existential (`∃`) non-vacuity witness audited via `#print axioms` in `AMB/AxiomAudit.lean`.

In Stage 3 (`C144`–`C146`), the loop closes into **persistent Hippocampal structural memory**: certified `id >= 1000` threshold-gated neuronal ensembles consolidate via `DreamCycle` into `data/memory_graph.json` and re-instantiate on `0`-LLM cold boot (`ZeroLLMGuardBackend`) while keeping all 140 core cortical nodes and 845 core edges 100% unmodified both on disk and in RAM.

---

## 2. Canonical `[LEAN-PCC]` Claim Table (`C135`–`C146`)

| Claim | Category | Statement | Lean 4.36.0 Theorem & `∃` Witness | Supersedes / Resolves | Evidence |
|------:|----------|-----------|-----------------------------------|-----------------------|----------|
| C135 | Frontier Physics | Exact logarithmic Jeans phase-wall law proves universal collapse below 1/c_press and finite-capacitance selectivity above 1/c_press. | `AMB.Frontier.JeansPhaseWall.jeans_phase_wall_bifurcation` / `AMB.Frontier.JeansPhaseWall.jeans_phase_wall_witness` (`amb_validation/lean/AMB/SOLFrontierDiscoveries.lean`) | Extends C105 | 120 trials — Carbon vs Neon Lakatosian Duel D1 + Lean 4.36.0 zero-choice proof |
| C136 | Frontier Physics | Stellar-accreted nodes scale Euler/RK4 damping by starDampingFactor=0.18, shifting mode extinction from d=83.33 to d*=462.96. | `AMB.Frontier.StellarHorizonBreakout.stellar_horizon_breakout` / `AMB.Frontier.StellarHorizonBreakout.stellar_horizon_witness` (`amb_validation/lean/AMB/SOLFrontierDiscoveries.lean`) | Refines C3 (non-stellar d=83.33 limit) | 140 trials — Lakatosian falsification of universal d=83.33 extinction under stellar state |
| C137 | Frontier Physics | At high damping (d=50-65), out-degree pressure drain causes low-degree cavitation leaves to retain strictly greater mass than mega-hubs. | `AMB.Frontier.HotFrozenCavitation.cavitation_retention_dominance` / `AMB.Frontier.HotFrozenCavitation.cavitation_retention_witness` (`amb_validation/lean/AMB/SOLFrontierDiscoveries.lean`) | Refines C130, C131 (Q14 RESOLVED) | 140 trials — Adjacency-only degree-drain predictor verified across 140-node Hot-Frozen sweeps |
| C138 | Frontier Physics | Cross-group phase-gating shear drives d=5 critical flickering (Q13), and calibrated reset-gate impedance bridging stabilizes d=5-10 basin identity (Q15). | `AMB.Frontier.IdentityGapStabilization.identity_gap_calibrated_stabilization` / `AMB.Frontier.IdentityGapStabilization.identity_gap_d10_economy_witness` (`amb_validation/lean/AMB/SOLFrontierDiscoveries.lean`) | Extends C126, C128, C129 (Q13, Q15 RESOLVED) | 160 trials — Resolves open questions Q13 and Q15 with zero-choice Lean 4.36.0 proof |
| C139 | Equational Supercompiler | Four universally quantified 4-variable Boolean equational rewrites preserve exact truth tables on live LuminaCompiler + SOLEngine RK4 circuits. | `AMB.Frontier.Supercompiler.thm_mux_xor_mask_cancel` / `AMB.Frontier.Supercompiler.thm_majority_to_ite` (`amb_validation/lean/AMB/SOLFrontierDiscoveries.lean`) | Extends C16, C21 | 64 trials — 4 theorems verified exhaustively over 2^4=16 truth vectors + RK4 execution |
| C140 | Morphogenic Manifold | Reset-gate monopole suppression + impedance-matched waveguide routing shatters the d=20.0 Dead-Zone trap and restores 4/4 non-self OR logic. | `AMB.Morph.DeadZoneResurrection_W5_1.waveguide_monopole_suppression_and_or_gate` / `AMB.Morph.DeadZoneResurrection_W5_1.waveguide_deadzone_witness` (`amb_validation/lean/AMB/SOLManifoldMorphisms.lean`) | Supersedes C15, C30-C33, C92, C120 under morphogenic control | 160 trials — Mission M1: 4/4 nominal + Neon jitter survival at d=20.0 |
| C141 | Morphogenic Manifold | Rescaling spawned synth capacitance below parent core mass restores p_synth > p_core and rescues normalized parent-basin identity on the 280-node manifold at d=5.0. | `AMB.Morph.SynthHomeostasis_W5_3.inverse_jeans_homeostasis_preservation` / `AMB.Morph.SynthHomeostasis_W5_3.synth_homeostasis_witness` (`amb_validation/lean/AMB/SOLManifoldMorphisms.lean`) | Supersedes C113, C115 under homeostatic synth mass law | 180 trials — Mission M2: normalized parent stability rescued on doubled 280-node graph |
| C142 | Morphogenic Manifold | Co-designing ManifoldGroup wormhole conductances, battery resonance drive, and micro-sequencer phase horizons stacks multiplicatively with 4-var supercompilation. | `AMB.Morph.AnalogWormholeLatch_W3_1.gauge_waveguide_latch_sound` / `AMB.Morph.AnalogWormholeLatch_W3_1.gauge_waveguide_latch_witness` (`amb_validation/lean/AMB/SOLManifoldMorphisms.lean`) | Extends C21, C22 | 144 trials — Mission M3: 12,360 -> 5,160 -> 3,232 RK4 steps (3.824x speedup, 12/12 vectors, 3/3 Neon jitter) |
| C143 | Morphogenic Manifold | In-flight epoch boundary morphisms preserve 100% of 4-bit topological memory packets across Turbulent (0.5), Flicker (5), Dead-Zone (20), Hot-Frozen (65), and Super-Extinction (150). | `AMB.Morph.MultiRegimePacketInvariance_W3_0.multi_regime_packet_invariance_thm` / `AMB.Morph.MultiRegimePacketInvariance_W3_0.multi_regime_packet_invariance_witness` (`amb_validation/lean/AMB/SOLManifoldMorphisms.lean`) | Extends C1, C2, C118, C133 | 160 trials — Mission M4: 16/16 packets (64/64 bits) decoded intact after 5-regime sweep |
| C144 | Hippocampal Autopoiesis | Sub-critical Hippocampal trace capacitance (mass_base=0.15, span=0.2) enforces p_mem > p_core, curing id>=1000 rhoMax self-hallucination loops with 24/24 cortical non-interference. | `AMB.Hippocampus.HomeostaticOverlay.homeostatic_overlay_no_hijack_sound` / `AMB.Hippocampus.HomeostaticOverlay.homeostatic_overlay_no_hijack_witness` (`amb_validation/lean/AMB/SOLHippocampalDreams.lean`) | Hardens Hippocampal MemoryOverlay & DreamCycle | 87 trials — Challenge H1: 30 legacy hallucinations quarantined, 0/24 hijacks, 3/3 Neon survival |
| C145 | Hippocampal Autopoiesis | A 8-fiber phase-locked (tech) threshold-gated id>=1000 Hippocampal Relay routes (33, 34) -> 23 across d=20.0 (4/4 truth table) while leaving all 140 core nodes and 845 core edges 100% unmodified in RAM and on disk. | `AMB.Hippocampus.CorticalDeadZoneRelay.hippocampal_deadzone_relay_sound` / `AMB.Hippocampus.CorticalDeadZoneRelay.hippocampal_deadzone_relay_witness` (`amb_validation/lean/AMB/SOLHippocampalDreams.lean`) | Pure-overlay realization of C140 (0 core edits) | 52 trials — Challenge H2: 4/4 OR truth table + 4/4 non-interference + 0-LLM cold-boot persistence |
| C146 | Hippocampal Autopoiesis | Dual-population ('memory' x4 + 'spirit' x6) threshold-gated id>=1000 CA3 Hubs achieve 8/8 (100%) 4-of-4 constellation pattern completion ([4,8,10,12] & [31,37,41,46]) at d=25.0 with 0% cross-talk and 0-LLM cold-boot persistence. | `AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_sound` / `AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_witness` (`amb_validation/lean/AMB/SOLHippocampalDreams.lean`) | Establishes persistent CA3 associative memory on SOL | 68 trials — Challenge H3: 8/8 cues -> exact 4/4 constellation recall, coexisting with H1+H2 on cold boot |
| C147 | Autonomous RSI Discovery | Setting omega=0.0 locks phase=cos(0)=1.0>=0.2 (is_deep_active=False), clamping spirit transport inflow to exact 0.0 across d=2-35 while nominal omega=0.8 sustains deep exchange. | `AMB.Autonomous.HeartbeatPhaseKnockout.heartbeat_knockout_phase_sink_sound` / `AMB.Autonomous.HeartbeatPhaseKnockout.heartbeat_knockout_phase_sink_witness` (`amb_validation/lean/AMB/SOLAutonomousRSI.lean`) | Formalizes & extends C82, C83 | 28 trials — Autonomous Cortex->AMB Two-Stage proof of C83 (3/3 Neon survival) |
| C148 | Autonomous RSI Discovery | Partitioning E=300.0 across k=5 low-degree stellar basins ignites 5 0.18x-damped stars simultaneously, retaining 1.2432x mass over single-hub mega-blast at d=5.0. | `AMB.Autonomous.ClusterSprayRetention.cluster_spray_mass_retention_sound` / `AMB.Autonomous.ClusterSprayRetention.cluster_spray_mass_retention_witness` (`amb_validation/lean/AMB/SOLAutonomousRSI.lean`) | Formalizes & extends C108, C110 | 36 trials — Autonomous Cortex->AMB Two-Stage proof of C110 (3/3 Neon survival) |
| C149 | Proof-Carrying Self-Train | Neuro-symbolic Self-Train policy policy-g001 (damping=0.55, c_press=0.056) improves anchor score by +0.0413 and full score by +0.0395 on MemoryOverlay with 0% hijack and Lean 4.36.0 envelope certification. | `AMB.Autonomous.SelfTrainPolicyGate.self_train_policy_promotion_sound` / `AMB.Autonomous.SelfTrainPolicyGate.self_train_policy_promotion_witness` (`amb_validation/lean/AMB/SOLAutonomousRSI.lean`) | Governs sol-evolve Self-Train policy promotion | 24 trials — 4-Gate ProofCarryingGatekeeper promotion (policy-g001) |

---

## 3. Lakatosian Supersession & Open-Question Resolution Matrix

| Prior Entry | Original Empirical Scope | Neuro-Symbolic `[LEAN-PCC]` Refinement | Governing Claim |
|-------------|--------------------------|----------------------------------------|-----------------|
| Prior `C3` | `d ≈ 83.33` universal Euler mode extinction | Applies strictly to non-stellar nodes (`star_factor = 1.0`); stellar nodes (`0.18x`) survive to `d* = 462.96` | Claim C136 |
| Prior `C15`, `C92` | Logic gates confined to `d < 10`; `w0 = 50` dead at `d = 10–20` | Shattered both by in-memory waveguide morphisms (`C140`) and purely additive `id >= 1000` Hippocampal Relay (`C145`, `0` core edits) | Claims C140, C145 |
| Prior `C105` | Empirical `J_crit = 1/c_press = 10` collapse wall | Exact logarithmic finite-capacitance bifurcation boundary proved with zero custom axioms | Claim C135 |
| Prior `C113`, `C115` | `SynthSpawner` (`m = 10.0`) destroys `d = 5.0` identity (`0%` stability, `89.3%` hijack) | Caused by Inverse-Jeans pressure drop `p = c*ln(1 + rho/m)`; sub-critical capacitance (`m < 1.0`) restores homeostasis | Claims C141, C144 |
| Prior `C130`, `C131` & `Q14` | Hot-Frozen (`d = 20–75`) topological basin determinism | Out-degree pressure-drain cavitation retention predicts leaf dominance directly from adjacency matrix (`Q14` RESOLVED) | Claim C137 |
| Open Questions `Q13`, `Q15` | `d = 5` heavy-flickerer mechanism & `d = 5–10` identity-gap bridge | Cross-group phase-gating shear (`Q13`) bridged by calibrated reset-gate impedance matching (`Q15` RESOLVED) | Claim C138 |

---

## 4. Remaining Open Questions

1. [RESOLVED] `Q13` — Resolved by Claim C138 (`AMB.Frontier.IdentityGapStabilization`).
2. [RESOLVED] `Q14` — Resolved by Claim C137 (`AMB.Frontier.HotFrozenCavitation`).
3. [RESOLVED] `Q15` — Resolved by Claim C138 (`AMB.Frontier.IdentityGapStabilization`).

---

*Proof packet compiled from 3 experiment suites, ~1,563 independent engine runs, ~28 minutes of compute.*
