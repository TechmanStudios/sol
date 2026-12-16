/-
  AMB/RebalanceRelocationSync.lean
  ================================
  Machine-checked Lean 4.36.0 foundations for Sovereign Levels 25, 26, 27, and 28
  Distributed Shard Rebalancing, Token-Gated Sandbox Relocation, Multi-Manifold
  Synchronization & Transactional Geodesic Propagation over the Omega (ω) CSM Architecture:
    1. Level 25 — Overload-to-Underload Quadratic Congestion-Variance Reduction,
       Total Core-Domain Placement Invariance, and Cardinality-Only Cost Blindness Refutation,
    2. Level 26 — Court-Token Sandbox Scope & 4-Metric PDM Stability Gate Soundness,
       Exact Pre-Trial Snapshot Rollback Identity, and Unwritten Detached-Rollback
       Mutated-Plan Leak Refutation,
    3. Level 27 — Universal Coordination-Epoch Barrier Completeness, Cross-Manifold
       Lexicographic Lock-Rank Wait-For Cycle Deadlock Exclusion, 2-Manifold Single-Shard
       Intra-Order Blindness Witness, and Clamped Half-Skew Wavefront Phase Contraction,
    4. Level 28 — 2-Tier Multi-Manifold Consensus Quorum Intersection & Single-Abort
       Veto, Uniform State-Hash Wavefront Checkpoint Commit Soundness, and Completion-Only
       Divergent Checkpoint State-Hash Split-Commit Refutation.

  Zero `sorry`s, zero custom axioms.
-/

import AMB.WavefrontTensorPipeline

namespace AMB.SOL.RebalanceRelocationSync

open AMB.SOL.EntangledAtomic
open AMB.SOL.ShardedTxGC

/-! ## 1. Level 25: Congestion-Variance Rebalancing & Total Core-Domain Coverage -/

/-- Elementary squaring expansion used to linearize quadratic load energy differences for `omega`. -/
theorem sq_succ (k : Nat) : (k + 1) * (k + 1) = k * k + 2 * k + 1 := by
  rw [Nat.mul_add, Nat.add_mul, Nat.add_mul]
  omega

/-- Quadratic congestion energy across a source/target core pair `(L_src^2 + L_dst^2)`. -/
def quadraticPairLoad (lSrc lDst : Nat) : Nat :=
  lSrc * lSrc + lDst * lDst

/-- **Level 25 Theorem A (Overload-to-Underload Rebalance Strictly Reduces Congestion Variance):**
    Whenever a source core carries at least two more active tasks/shards than a destination core
    (`lDst + 2 ≤ lSrc`), migrating one reducible unit (`lSrc - 1`, `lDst + 1`):
      1. Conserves total scheduled work (`(lSrc - 1) + (lDst + 1) = lSrc + lDst`),
      2. Satisfies exact quadratic drop identity
         `E(lSrc - 1, lDst + 1) + 2 * (lSrc - lDst - 1) = E(lSrc, lDst)`,
      3. Strictly decreases quadratic load congestion by at least `2` (`E_after + 2 ≤ E_before`). -/
theorem sol_omega_rebalance_overload_to_underload_strictly_reduces_variance
    (lSrc lDst : Nat) (h_gap : lDst + 2 ≤ lSrc) :
    (lSrc - 1) + (lDst + 1) = lSrc + lDst ∧
    quadraticPairLoad (lSrc - 1) (lDst + 1) + 2 * (lSrc - lDst - 1) =
      quadraticPairLoad lSrc lDst ∧
    quadraticPairLoad (lSrc - 1) (lDst + 1) + 2 ≤ quadraticPairLoad lSrc lDst := by
  have h_conserve : (lSrc - 1) + (lDst + 1) = lSrc + lDst := by omega
  have h_src_split : lSrc = (lSrc - 1) + 1 := by omega
  have h_m_ge : lDst + 1 ≤ lSrc - 1 := by omega
  let m := lSrc - 1
  have h_lm : lSrc - 1 = m := rfl
  have h_src_m : lSrc = m + 1 := h_src_split
  have h_before : quadraticPairLoad lSrc lDst = (m * m + 2 * m + 1) + lDst * lDst := by
    dsimp only [quadraticPairLoad]
    rw [h_src_m, sq_succ m]
  have h_after : quadraticPairLoad (lSrc - 1) (lDst + 1) = m * m + (lDst * lDst + 2 * lDst + 1) := by
    dsimp only [quadraticPairLoad]
    rw [h_lm, sq_succ lDst]
  have h_gap_m : lSrc - lDst - 1 = m - lDst := by omega
  have h_le_m : lDst + 1 ≤ m := h_m_ge
  refine ⟨h_conserve, ?_, ?_⟩
  · rw [h_after, h_before, h_gap_m]
    omega
  · rw [h_after, h_before]
    omega

/-- Functional placement map update `P[movedManifold ↦ targetCore]`. -/
def applyPlacementMove (pm : Nat → Nat) (movedManifold targetCore : Nat) : Nat → Nat :=
  fun m => if m = movedManifold then targetCore else pm m

/-- **Level 25 Theorem B (Placement Move Preserves Total Valid Core-Domain Coverage):**
    Reassigning `movedManifold` to `targetCore` preserves valid core membership across all
    manifolds whenever `targetCore ∈ validCores` (blocking orphan target-core moves). -/
theorem sol_omega_placement_move_preserves_valid_core_domain
    (pm : Nat → Nat) (validCores : List Nat) (movedManifold targetCore : Nat)
    (h_pm : ∀ m, pm m ∈ validCores) (h_tgt : targetCore ∈ validCores) :
    ∀ m, applyPlacementMove pm movedManifold targetCore m ∈ validCores := by
  intro m
  dsimp only [applyPlacementMove]
  by_cases h_eq : m = movedManifold
  · simp [h_eq, h_tgt]
  · simp [h_eq, h_pm m]

/-- Cardinality-only placement cost (`15 * |manifolds| + 25 * |shards|`), scaled ×100 from
    `estimate_placement_cost` in `sol_manifold_placement.py`. -/
def cardinalityOnlyCost (numManifolds numShards : Nat) : Nat :=
  15 * numManifolds + 25 * numShards

/-- **Level 25 Lakatosian Refutation Witness (Cardinality-Only Cost Blindness):**
    Cardinality-only cost estimation assigns `ΔC = 0` to a counter-productive move from an
    underloaded core (`L = 2`) onto an overloaded core (`L = 5`), even though quadratic
    congestion strictly worsens from `2^2 + 5^2 = 29` to `1^2 + 6^2 = 37`. -/
theorem sol_omega_cardinality_only_cost_blind_to_overload_witness :
    cardinalityOnlyCost 4 4 = cardinalityOnlyCost 4 4 ∧
    quadraticPairLoad 2 5 = 29 ∧
    quadraticPairLoad 1 6 = 37 ∧
    quadraticPairLoad 2 5 < quadraticPairLoad 1 6 := by
  decide

/-! ## 2. Level 26: Token-Gated Sandbox Relocation & PDM Abort Rollback Exactness -/

/-- Court-issued live relocation token modeled from `sol_live_relocation.py`. -/
structure RelocationToken where
  active             : Bool
  sandboxScope       : Bool
  rollbackRequired   : Bool
  notExpired         : Bool
  hasAuthAndObserver : Bool
  maxSteps           : Nat
  isProductionTarget : Bool
  deriving Repr, DecidableEq

/-- Sandbox relocation authorization gate enforcing sandbox-only scope and production immutability. -/
def authorizeSandboxRelocation (tok : RelocationToken) (stepsRequested : Nat) : Bool :=
  tok.active &&
  tok.sandboxScope &&
  tok.rollbackRequired &&
  tok.notExpired &&
  tok.hasAuthAndObserver &&
  !tok.isProductionTarget &&
  decide (0 < stepsRequested) &&
  decide (stepsRequested ≤ tok.maxSteps)

/-- Closed-loop PDM relocation telemetry frame (integer-scaled ×1000). -/
structure PDMTelemetrySample where
  phaseDrift  : Nat
  crosstalk   : Nat
  reflection  : Nat
  activeMass  : Nat
  oracleMatch : Bool
  deriving Repr, DecidableEq

/-- Safety envelope thresholds for closed-loop PDM relocation monitoring. -/
structure PDMThresholds where
  maxDrift      : Nat
  maxCrosstalk  : Nat
  maxReflection : Nat
  minMass       : Nat
  deriving Repr, DecidableEq

/-- Decidable stability gate matching `evaluate_pdm_relocation_stability` + Stage 7 oracle hash check. -/
def pdmSampleStable (s : PDMTelemetrySample) (th : PDMThresholds) : Bool :=
  decide (s.phaseDrift ≤ th.maxDrift) &&
  decide (s.crosstalk ≤ th.maxCrosstalk) &&
  decide (s.reflection ≤ th.maxReflection) &&
  decide (th.minMass ≤ s.activeMass) &&
  s.oracleMatch

/-- **Level 26 Theorem A (Token-Scoped Sandbox & 4-Metric PDM Gate Soundness):**
    Passing `authorizeSandboxRelocation` and `pdmSampleStable` guarantees active court-authorized
    sandbox scope, mandatory rollback capability, strict exclusion of production placement maps,
    step-count bounds, all four physical PDM thresholds, and oracle state-hash agreement. -/
theorem sol_omega_sandbox_token_and_pdm_gate_soundness
    (tok : RelocationToken) (steps : Nat)
    (sample : PDMTelemetrySample) (th : PDMThresholds)
    (h_auth : authorizeSandboxRelocation tok steps = true)
    (h_pdm : pdmSampleStable sample th = true) :
    tok.active = true ∧
    tok.sandboxScope = true ∧
    tok.rollbackRequired = true ∧
    tok.isProductionTarget = false ∧
    0 < steps ∧
    steps ≤ tok.maxSteps ∧
    sample.phaseDrift ≤ th.maxDrift ∧
    sample.crosstalk ≤ th.maxCrosstalk ∧
    sample.reflection ≤ th.maxReflection ∧
    th.minMass ≤ sample.activeMass ∧
    sample.oracleMatch = true := by
  dsimp only [authorizeSandboxRelocation] at h_auth
  dsimp only [pdmSampleStable] at h_pdm
  simp only [Bool.and_eq_true, Bool.not_eq_true', decide_eq_true_eq] at h_auth h_pdm
  rcases h_auth with ⟨⟨⟨⟨⟨⟨⟨h_act, h_sb⟩, h_rb⟩, _⟩, _⟩, h_prod⟩, h_pos⟩, h_max⟩
  rcases h_pdm with ⟨⟨⟨⟨h_dr, h_ct⟩, h_rf⟩, h_am⟩, h_om⟩
  exact ⟨h_act, h_sb, h_rb, h_prod, h_pos, h_max, h_dr, h_ct, h_rf, h_am, h_om⟩

/-- Apply a list of `(manifoldId, targetCore)` moves sequentially to a placement function. -/
def applyMoveSequence : (Nat → Nat) → List (Nat × Nat) → (Nat → Nat)
  | pm, []               => pm
  | pm, (m, tgt) :: rest => applyMoveSequence (applyPlacementMove pm m tgt) rest

/-- All telemetry samples in a closed-loop relocation trial satisfy `pdmSampleStable`. -/
def allSamplesStable (th : PDMThresholds) : List PDMTelemetrySample → Bool
  | []      => true
  | s :: ss => pdmSampleStable s th && allSamplesStable th ss

/-- Patched closed-loop sandbox trial: mutates working placement across `moves`, and if any
    telemetry sample breaches `th`, restores the live plan placement in-place back to `snapshot0`. -/
def executeTrialWithInPlaceRollback
    (snapshot0 : Nat → Nat)
    (moves : List (Nat × Nat))
    (samples : List PDMTelemetrySample)
    (th : PDMThresholds) : Bool × (Nat → Nat) :=
  let workingMap := applyMoveSequence snapshot0 moves
  if allSamplesStable th samples then
    (true, workingMap)
  else
    (false, snapshot0)

theorem allSamplesStable_false_of_mem_breach
    (th : PDMThresholds) (samples : List PDMTelemetrySample) (bad : PDMTelemetrySample)
    (h_mem : bad ∈ samples) (h_bad : pdmSampleStable bad th = false) :
    allSamplesStable th samples = false := by
  induction samples with
  | nil =>
    cases h_mem
  | cons s ss ih =>
    dsimp only [allSamplesStable]
    rw [List.mem_cons] at h_mem
    rcases h_mem with rfl | h_tail
    · simp [h_bad]
    · simp [ih h_tail]

/-- **Level 26 Theorem B (Exact Pre-Trial Snapshot Rollback Restoration on Any PDM Breach):**
    For any multi-step move sequence `moves`, if *any* sampled PDM telemetry frame breaches
    drift, crosstalk, reflection, mass, or oracle-hash thresholds, the patched trial aborts
    (`accepted = false`) and restores the placement map pointwise identically to `snapshot0`. -/
theorem sol_omega_relocation_abort_restores_exact_pre_snapshot
    (snapshot0 : Nat → Nat)
    (moves : List (Nat × Nat))
    (samples : List PDMTelemetrySample)
    (th : PDMThresholds)
    (bad : PDMTelemetrySample)
    (h_mem : bad ∈ samples)
    (h_bad : pdmSampleStable bad th = false) :
    (executeTrialWithInPlaceRollback snapshot0 moves samples th).1 = false ∧
    ∀ m, (executeTrialWithInPlaceRollback snapshot0 moves samples th).2 m = snapshot0 m := by
  have h_all_false : allSamplesStable th samples = false :=
    allSamplesStable_false_of_mem_breach th samples bad h_mem h_bad
  dsimp only [executeTrialWithInPlaceRollback]
  simp [h_all_false]

/-- Models the unpatched seam in `sol_live_relocation.py` where `execute_sandbox_relocation_step`
    mutated `plan.placement_map` in place while `rollback_sandbox_relocation` returned a detached
    `restored_map` without writing `snapshot0` back onto `plan.placement_map`. -/
def buggyPlanPlacementAfterAbort
    (snapshot0 : Nat → Nat) (moves : List (Nat × Nat)) : Nat → Nat :=
  applyMoveSequence snapshot0 moves

/-- **Level 26 Lakatosian Refutation Witness (Unwritten Detached Rollback Leaks Mutated Plan):**
    Moving `manifold 0` from `core 0 -> core 1` and aborting on phase drift `150 > 50` (`0.15 > 0.05`)
    leaves `buggyPlanPlacementAfterAbort` stranded on `core 1 ≠ core 0`, whereas
    `executeTrialWithInPlaceRollback` restores `core 0` identically. -/
theorem sol_omega_unwritten_rollback_mutated_plan_leak_witness :
    let snapshot0 : Nat → Nat := fun _ => 0
    let moves : List (Nat × Nat) := [(0, 1)]
    let th : PDMThresholds := { maxDrift := 50, maxCrosstalk := 50, maxReflection := 50, minMass := 14000 }
    let breach : PDMTelemetrySample :=
      { phaseDrift := 150, crosstalk := 20, reflection := 10, activeMass := 480000, oracleMatch := true }
    buggyPlanPlacementAfterAbort snapshot0 moves 0 = 1 ∧
    buggyPlanPlacementAfterAbort snapshot0 moves 0 ≠ snapshot0 0 ∧
    (executeTrialWithInPlaceRollback snapshot0 moves [breach] th).1 = false ∧
    (executeTrialWithInPlaceRollback snapshot0 moves [breach] th).2 0 = snapshot0 0 := by
  decide

/-! ## 3. Level 27: Epoch Barriers, Cross-Manifold Wait-For Deadlocks & Contractive Alignment -/

/-- Universal multi-manifold coordination epoch barrier (`sol_coordination_epoch.py`). -/
def epochBarrierSatisfied : List Nat → (Nat → Bool) → Bool
  | [],      _            => true
  | m :: ms, isRegistered => isRegistered m && epochBarrierSatisfied ms isRegistered

theorem epochBarrierSatisfied_iff_all (required : List Nat) (isRegistered : Nat → Bool) :
    epochBarrierSatisfied required isRegistered = true ↔
      ∀ m ∈ required, isRegistered m = true := by
  induction required with
  | nil =>
    simp [epochBarrierSatisfied]
  | cons r rs ih =>
    dsimp only [epochBarrierSatisfied]
    rw [Bool.and_eq_true, ih]
    constructor
    · intro ⟨hr, hrs⟩ m hm
      rw [List.mem_cons] at hm
      rcases hm with rfl | h_tail
      · exact hr
      · exact hrs m h_tail
    · intro hall
      exact ⟨hall r (List.mem_cons_self ..), fun m hm => hall m (List.mem_cons_of_mem r hm)⟩

/-- **Level 27 Theorem A (Epoch Barrier Blocks Split-Brain Unregistered Proceed):**
    If any required manifold `m ∈ required` has not registered in the active epoch
    (`isRegistered m = false`), `epochBarrierSatisfied` evaluates strictly to `false`. -/
theorem sol_omega_epoch_barrier_prevents_unregistered_proceed
    (required : List Nat) (isRegistered : Nat → Bool) (missing : Nat)
    (h_mem : missing ∈ required) (h_unreg : isRegistered missing = false) :
    epochBarrierSatisfied required isRegistered = false := by
  cases h_bar : epochBarrierSatisfied required isRegistered with
  | false => rfl
  | true =>
    have hall := (epochBarrierSatisfied_iff_all required isRegistered).mp h_bar
    have h_true := hall missing h_mem
    rw [h_unreg] at h_true
    cases h_true

/-- Lexicographic global resource rank `(manifoldId, shardId)` across `numShards` per manifold. -/
def globalLockRank (numShards : Nat) (res : Nat × Nat) : Nat :=
  res.1 * numShards + res.2

/-- Non-empty directed wait-for chain across global `(manifold, shard)` lock resources where every
    held-to-requested edge respects strict global lock-rank ordering. -/
inductive RankedWaitChain (numShards : Nat) : (Nat × Nat) → (Nat × Nat) → Prop where
  | single (u v : Nat × Nat) (h_lt : globalLockRank numShards u < globalLockRank numShards v) :
      RankedWaitChain numShards u v
  | step (u w v : Nat × Nat)
      (h_uw : globalLockRank numShards u < globalLockRank numShards w)
      (h_wv : RankedWaitChain numShards w v) :
      RankedWaitChain numShards u v

theorem rankedWaitChain_strict_lt (numShards : Nat) {u v : Nat × Nat}
    (h : RankedWaitChain numShards u v) :
    globalLockRank numShards u < globalLockRank numShards v := by
  induction h with
  | single _ _ h_lt => exact h_lt
  | step _ _ _ h_uw _ ih => omega

/-- **Level 27 Theorem B (Global Lexicographic Lock Rank Excludes Cross-Manifold Wait Cycles):**
    Enforcing strict global `(manifoldId, shardId)` lock ordering guarantees that no non-empty
    cross-manifold wait-for chain can close a cycle `RankedWaitChain numShards r r`. -/
theorem sol_omega_global_lock_rank_excludes_cross_manifold_wait_cycle
    (numShards : Nat) (r : Nat × Nat) :
    ¬ RankedWaitChain numShards r r := by
  intro h_cyc
  have h_lt := rankedWaitChain_strict_lt numShards h_cyc
  omega

/-- Per-manifold local shard-index decrease detector matching unpatched `sol_global_lock_boundary.py`. -/
def intraManifoldOrderViolated : List Nat → Bool
  | []            => false
  | [_]           => false
  | a :: b :: tl  => decide (a ≥ b) || intraManifoldOrderViolated (b :: tl)

/-- Explicit 2-actor wait-for cycle detector over `(holderActor, waiterActor)` edges. -/
def hasWaitForTwoCycle (edges : List (Nat × Nat)) (a b : Nat) : Bool :=
  decide (a ≠ b) && decide ((a, b) ∈ edges) && decide ((b, a) ∈ edges)

/-- **Level 27 Lakatosian Refutation Witness (Cross-Manifold Single-Shard Deadlock Blindness):**
    Actor 0 holds `(M0, S0)` while requesting `[(M1, S0)]` (singleton per-manifold shard list `[0]`),
    and Actor 1 holds `(M1, S0)` while requesting `[(M0, S0)]` (singleton per-manifold shard list `[0]`).
    Both per-manifold list-order checks report `false` (no violation!), yet the global Wait-For
    Graph contains a lethal 2-cycle `0 -> 1 -> 0` caught by `hasWaitForTwoCycle`. -/
theorem sol_omega_cross_manifold_single_shard_deadlock_witness :
    intraManifoldOrderViolated [0] = false ∧
    hasWaitForTwoCycle [(0, 1), (1, 0)] 0 1 = true := by
  decide

/-- Clamped half-skew wavefront phase adjustment (`skew' = skew - min(skew / 2, maxNudge)`),
    modeling `plan_wavefront_alignment_adjustment` + post-adjustment skew evaluation. -/
def postNudgeSkew (skew maxNudge : Nat) : Nat :=
  skew - Nat.min (skew / 2) maxNudge

/-- **Level 27 Theorem C (Clamped Half-Nudge Strictly Contracts Wavefront Phase Skew):**
    For any positive phase skew `2 ≤ skew` and positive nudge cap `1 ≤ maxNudge`, applying
    the clamped `-0.5 * skew` corrective nudge strictly reduces phase skew (`postNudgeSkew < skew`)
    while remaining strictly positive / non-overshooting (`0 < postNudgeSkew`). -/
theorem sol_omega_clamped_half_nudge_strictly_contracts_skew
    (skew maxNudge : Nat) (h_skew : 2 ≤ skew) (h_cap : 1 ≤ maxNudge) :
    0 < postNudgeSkew skew maxNudge ∧
    postNudgeSkew skew maxNudge < skew := by
  dsimp only [postNudgeSkew]
  by_cases h_le : skew / 2 ≤ maxNudge
  · have h_min : Nat.min (skew / 2) maxNudge = skew / 2 := Nat.min_eq_left h_le
    rw [h_min]
    omega
  · have h_gt : maxNudge ≤ skew / 2 := by omega
    have h_min : Nat.min (skew / 2) maxNudge = maxNudge := Nat.min_eq_right h_gt
    rw [h_min]
    omega

/-! ## 4. Level 28: 2-Tier Multi-Manifold Consensus & Uniform-Hash Wavefront Commits -/

/-- All participating manifolds locally approved (`state != abort` and local vote `== true`). -/
def allLocalParticipantsApproved : List Bool → Bool
  | []      => true
  | b :: bs => b && allLocalParticipantsApproved bs

/-- 2-tier multi-manifold transaction consensus predicate (`sol_multimanifold_transaction_consensus.py`):
    requires 100% local participant prepare unanimity AND strict global weighted majority (`2 * W > W_tot`,
    which any ≥ 2/3 supermajority satisfies a fortiori). -/
def twoTierTransactionAgreed
    (weights : List Nat) (localVotes globalVotes : List Bool) : Bool :=
  allLocalParticipantsApproved localVotes &&
  decide (2 * subsetWeight weights globalVotes > totalWeight weights)

theorem allLocalParticipantsApproved_false_of_mem_false
    (localVotes : List Bool) (h_false : false ∈ localVotes) :
    allLocalParticipantsApproved localVotes = false := by
  induction localVotes with
  | nil => cases h_false
  | cons b bs ih =>
    dsimp only [allLocalParticipantsApproved]
    rw [List.mem_cons] at h_false
    rcases h_false with rfl | h_tail
    · rfl
    · simp [ih h_tail]

/-- **Level 28 Theorem A (2-Tier Multi-Manifold Quorum Intersection & Single-Abort Veto):**
    1. Any single local manifold rejection (`false ∈ localVotes`) immediately vetoes commit;
    2. Whenever two global transaction epochs `g1, g2` over equal-length positive/non-negative
       manifold weights `weights` both achieve `twoTierTransactionAgreed`, they necessarily
       share at least one positive-weight approving manifold (`hasCommonPositiveMember = true`),
       preventing split-brain dual commits. -/
theorem sol_omega_two_tier_quorum_intersection_and_no_split_commit
    (weights : List Nat) (loc1 loc2 g1 g2 : List Bool) :
    (false ∈ loc1 → twoTierTransactionAgreed weights loc1 g1 = false) ∧
    (twoTierTransactionAgreed weights loc1 g1 = true →
     twoTierTransactionAgreed weights loc2 g2 = true →
     hasCommonPositiveMember weights g1 g2 = true) := by
  constructor
  · intro h_veto
    dsimp only [twoTierTransactionAgreed]
    rw [allLocalParticipantsApproved_false_of_mem_false loc1 h_veto]
    rfl
  · intro h1 h2
    dsimp only [twoTierTransactionAgreed] at h1 h2
    rw [Bool.and_eq_true] at h1 h2
    rcases h1 with ⟨_, h_maj1_dec⟩
    rcases h2 with ⟨_, h_maj2_dec⟩
    have h_maj1 : 2 * subsetWeight weights g1 > totalWeight weights := of_decide_eq_true h_maj1_dec
    have h_maj2 : 2 * subsetWeight weights g2 > totalWeight weights := of_decide_eq_true h_maj2_dec
    have h_inter : 0 < interWeight weights g1 g2 :=
      sol_omega_quorum_intersection_nonempty weights g1 g2 h_maj1 h_maj2
    exact hasCommonPositiveMember_of_interWeight_pos weights g1 g2 h_inter

/-- Wavefront propagation checkpoint recorded by a participating manifold. -/
structure WavefrontCheckpoint where
  manifoldId : Nat
  completed  : Bool
  stateHash  : Nat
  deriving Repr, DecidableEq

/-- Check whether ` cps ` contains a completed checkpoint for `m` matching `expectedHash`. -/
def hasCompletedMatchingCheckpoint (m expectedHash : Nat) : List WavefrontCheckpoint → Bool
  | []        => false
  | cp :: cps =>
      ((decide (cp.manifoldId = m) && cp.completed && decide (cp.stateHash = expectedHash)) ||
       hasCompletedMatchingCheckpoint m expectedHash cps)

/-- Hardened Level 28 commit barrier: every required manifold completed AND matches `expectedHash`. -/
def uniformHashWavefrontBarrier
    (required : List Nat) (expectedHash : Nat) (cps : List WavefrontCheckpoint) : Bool :=
  match required with
  | []     => false
  | _ :: _ =>
    let rec checkAll : List Nat → Bool
      | []      => true
      | m :: ms => hasCompletedMatchingCheckpoint m expectedHash cps && checkAll ms
    checkAll required

theorem exists_cp_of_hasCompletedMatchingCheckpoint
    (m expectedHash : Nat) (cps : List WavefrontCheckpoint)
    (h : hasCompletedMatchingCheckpoint m expectedHash cps = true) :
    ∃ cp ∈ cps, cp.manifoldId = m ∧ cp.completed = true ∧ cp.stateHash = expectedHash := by
  induction cps with
  | nil =>
    simp [hasCompletedMatchingCheckpoint] at h
  | cons cp rest ih =>
    dsimp only [hasCompletedMatchingCheckpoint] at h
    rw [Bool.or_eq_true] at h
    rcases h with h_head | h_tail
    · rw [Bool.and_eq_true, Bool.and_eq_true] at h_head
      rcases h_head with ⟨⟨h_id, h_comp⟩, h_hash⟩
      exact ⟨cp, List.mem_cons_self .., of_decide_eq_true h_id, h_comp, of_decide_eq_true h_hash⟩
    · rcases ih h_tail with ⟨cp', h_mem', h_props⟩
      exact ⟨cp', List.mem_cons_of_mem cp h_mem', h_props⟩

theorem checkAll_uniform_iff
    (ms : List Nat) (expectedHash : Nat) (cps : List WavefrontCheckpoint) :
    uniformHashWavefrontBarrier.checkAll expectedHash cps ms = true ↔
      ∀ m ∈ ms, hasCompletedMatchingCheckpoint m expectedHash cps = true := by
  induction ms with
  | nil =>
    simp [uniformHashWavefrontBarrier.checkAll]
  | cons r rs ih =>
    dsimp only [uniformHashWavefrontBarrier.checkAll]
    rw [Bool.and_eq_true, ih]
    constructor
    · intro ⟨hr, hrs⟩ m hm
      rw [List.mem_cons] at hm
      rcases hm with rfl | h_tail
      · exact hr
      · exact hrs m h_tail
    · intro hall
      exact ⟨hall r (List.mem_cons_self ..), fun m hm => hall m (List.mem_cons_of_mem r hm)⟩

/-- **Level 28 Theorem B (Uniform State-Hash Wavefront Checkpoint Commit Soundness):**
    Passing `uniformHashWavefrontBarrier` guarantees a non-empty participant set and that
    every required manifold `m ∈ required` registered a completed checkpoint carrying the
    exact agreed `expectedHash` (eliminating partial propagation and split-hash commits). -/
theorem sol_omega_wavefront_checkpoint_uniform_hash_commit_sound
    (required : List Nat) (expectedHash : Nat) (cps : List WavefrontCheckpoint)
    (h_ok : uniformHashWavefrontBarrier required expectedHash cps = true) :
    required ≠ [] ∧
    ∀ m ∈ required,
      ∃ cp ∈ cps, cp.manifoldId = m ∧ cp.completed = true ∧ cp.stateHash = expectedHash := by
  cases required with
  | nil =>
    simp [uniformHashWavefrontBarrier] at h_ok
  | cons r rs =>
    dsimp only [uniformHashWavefrontBarrier] at h_ok
    have hall := (checkAll_uniform_iff (r :: rs) expectedHash cps).mp h_ok
    refine ⟨by simp, ?_⟩
    intro m hm
    exact exists_cp_of_hasCompletedMatchingCheckpoint m expectedHash cps (hall m hm)

/-- Unpatched completion-only barrier (`sol_transaction_wavefront_epoch.py:79-86`), which checks
    `cp.completed == true` without verifying `cp.stateHash` consensus across manifolds. -/
def hasCompletedAnyHashCheckpoint (m : Nat) : List WavefrontCheckpoint → Bool
  | []        => false
  | cp :: cps =>
      ((decide (cp.manifoldId = m) && cp.completed) || hasCompletedAnyHashCheckpoint m cps)

def completionOnlyWavefrontBarrier (required : List Nat) (cps : List WavefrontCheckpoint) : Bool :=
  match required with
  | []     => false
  | _ :: _ =>
    let rec checkAll : List Nat → Bool
      | []      => true
      | m :: ms => hasCompletedAnyHashCheckpoint m cps && checkAll ms
    checkAll required

/-- **Level 28 Lakatosian Refutation Witness (Divergent Checkpoint State-Hash Split Commit):**
    Manifolds `0` and `1` both mark `completed = true` with divergent post-propagation state
    hashes `0xAAAA ≠ 0xBBBB`. `completionOnlyWavefrontBarrier` erroneously commits (`true`),
    whereas `uniformHashWavefrontBarrier` rejects the split-state epoch (`false`). -/
theorem sol_omega_divergent_checkpoint_hash_split_state_witness :
    let cps : List WavefrontCheckpoint :=
      [ { manifoldId := 0, completed := true, stateHash := 0xAAAA }
      , { manifoldId := 1, completed := true, stateHash := 0xBBBB } ]
    (0xAAAA : Nat) ≠ 0xBBBB ∧
    completionOnlyWavefrontBarrier [0, 1] cps = true ∧
    uniformHashWavefrontBarrier [0, 1] 0xAAAA cps = false ∧
    uniformHashWavefrontBarrier [0, 1] 0xBBBB cps = false := by
  decide

end AMB.SOL.RebalanceRelocationSync
