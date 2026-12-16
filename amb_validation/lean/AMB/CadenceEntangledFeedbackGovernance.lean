/-
  AMB/CadenceEntangledFeedbackGovernance.lean
  ===========================================
  Machine-checked Lean 4.36.0 foundations for Sovereign Levels 33, 34, 35, and 36
  Multi-Manifold Temporal Cadence, Entangled Wavefront & Synchronized Sequencer Commits,
  Multi-Axis Entangled Feedback Contraction & Scheduled Sovereign Runtime Governance
  over the Omega (ω) CSM Architecture:
    1. Level 33 — Multi-Manifold Cadence Skew Diameter & Mean-Centering Collapse,
       Candidate Cadence-Table Non-Interference, Tick-Aligned TransactionCadenceEpoch
       Barrier Soundness, and Cross-Tick Checkpoint Skew Refutation (Seam 33),
    2. Level 34 — Multi-Hop Entangled Wavefront PML/Link Validity, Strict Unanimous
       `approve`-Only Synchronized Sequencer Barrier Soundness, Non-Approve (`hold`/`abstain`)
       Refutation (Seam 34), and Cryptographic State-Hash Checkpoint Epoch Soundness,
    3. Level 35 — 3-Axis Box-Clamped (`phase`, `cadence`, `carrier`) Entangled Feedback
       L1-Lyapunov Contraction, Bounded Passive PML Velocity Damping (`gammaMin ≤ gamma ≤ 1`),
       and Over-Unity Velocity-Inversion Refutation (Seam 35),
    4. Level 36 — Acyclic Topological `LevelUpSequence` DAG Precedence & Cycle Impossibility,
       Scoped Court-Authorized `RuntimeToken` Validation (`sandboxScope` Enforcement — Seam 36),
       and 16-Gate Non-Auto-Promoting Non-Production Runtime Governor Invariance.

  Zero `sorry`s, zero custom axioms.
-/

import AMB.CourtCalibrationSynthesisReshape

namespace AMB.SOL.CadenceEntangledFeedbackGovernance

/-! ## 1. Level 33: Multi-Manifold Temporal Cadence & Tick-Aligned Commit Barriers -/

/-- Functional candidate cadence profile store indexed by signed table slot `slotId : Int`
    (where active manifold cadence profiles occupy `0 ≤ slotId` and candidate tables
    occupy `slotId < 0`, corresponding to `CAND_CADENCE_TABLE_*`). -/
def updateCandidateCadenceStore
    (store : Int → Int) (candSlot : Int) (newOffset : Int) : Int → Int :=
  fun slot => if slot = candSlot then newOffset else store slot

/-- **Level 33 Theorem A (Multi-Manifold Cadence Skew Diameter, Centering Collapse & Table Isolation):**
    1. If two manifold phase offsets `phiI, phiJ : Int` lie within `[phiMin, phiMax]` and global
       group skew satisfies `phiMax - phiMin ≤ tauSkew`, then pairwise drift is bounded symmetrically:
       `phiI - phiJ ≤ tauSkew ∧ phiJ - phiI ≤ tauSkew`.
    2. Applying exact centering shift `targetCenter - phi` collapses candidate pairwise skew to `0`.
    3. Writing candidate offsets to `candSlot < 0` leaves every active cadence profile `0 ≤ activeSlot`
       identically preserved. -/
theorem sol_omega_cadence_skew_diameter_and_sync_collapse
    (phiI phiJ phiMin phiMax tauSkew targetCenter : Int)
    (h_i : phiMin ≤ phiI ∧ phiI ≤ phiMax)
    (h_j : phiMin ≤ phiJ ∧ phiJ ≤ phiMax)
    (h_skew : phiMax - phiMin ≤ tauSkew)
    (store : Int → Int) (candSlot activeSlot : Int)
    (h_cand : candSlot < 0) (h_act : 0 ≤ activeSlot) :
    (phiI - phiJ ≤ tauSkew ∧ phiJ - phiI ≤ tauSkew) ∧
    ((phiI + (targetCenter - phiI)) - (phiJ + (targetCenter - phiJ)) = 0) ∧
    (updateCandidateCadenceStore store candSlot targetCenter activeSlot = store activeSlot) := by
  have h_neq : activeSlot ≠ candSlot := by omega
  refine ⟨⟨by omega, by omega⟩, by omega, ?_⟩
  dsimp only [updateCandidateCadenceStore]
  simp [h_neq]

/-- Per-manifold consensus checkpoint carrying an explicit `tickIndex` (Level 33). -/
structure CadenceCheckpointSpec where
  manifoldId : Nat
  tickIndex  : Nat
  verified   : Bool
  deriving Repr, DecidableEq

/-- Approved temporal cadence window `[startTick, endTick]`. -/
structure CadenceWindowSpec where
  startTick : Nat
  endTick   : Nat
  active    : Bool
  deriving Repr, DecidableEq

/-- Checks whether manifold `m` has at least one verified checkpoint at `targetTick`. -/
def hasVerifiedCheckpointAtTick
    (checkpoints : List CadenceCheckpointSpec) (m targetTick : Nat) : Bool :=
  checkpoints.any (fun cp =>
    decide (cp.manifoldId = m) && decide (cp.tickIndex = targetTick) && cp.verified)

/-- Hardened `evaluate_cadence_commit_barrier` predicate (Seam 33 fix):
    requires no split-brain, an active cadence window containing `targetTick`,
    and verified checkpoints for every participating manifold at the SAME `targetTick`. -/
def evaluateTickAlignedCadenceBarrier
    (participants : List Nat)
    (checkpoints : List CadenceCheckpointSpec)
    (win : CadenceWindowSpec)
    (targetTick : Nat)
    (splitBrain : Bool) : Bool :=
  (!splitBrain) &&
  win.active &&
  decide (win.startTick ≤ targetTick) &&
  decide (targetTick ≤ win.endTick) &&
  participants.all (fun m => hasVerifiedCheckpointAtTick checkpoints m targetTick)

/-- **Level 33 Theorem B (Tick-Aligned `TransactionCadenceEpoch` Commit Barrier Soundness):**
    `evaluateTickAlignedCadenceBarrier` evaluates to `true` iff `splitBrain = false`,
    `win.active = true`, `targetTick ∈ [win.startTick, win.endTick]`, and every participating
    manifold `m ∈ participants` registered a `verified = true` checkpoint at `targetTick`. -/
theorem sol_omega_cadence_commit_barrier_tick_alignment_soundness
    (participants : List Nat)
    (checkpoints : List CadenceCheckpointSpec)
    (win : CadenceWindowSpec)
    (targetTick : Nat)
    (splitBrain : Bool) :
    evaluateTickAlignedCadenceBarrier participants checkpoints win targetTick splitBrain = true ↔
      (splitBrain = false ∧
       win.active = true ∧
       win.startTick ≤ targetTick ∧
       targetTick ≤ win.endTick ∧
       ∀ m ∈ participants,
         ∃ cp ∈ checkpoints, cp.manifoldId = m ∧ cp.tickIndex = targetTick ∧ cp.verified = true) := by
  dsimp only [evaluateTickAlignedCadenceBarrier, hasVerifiedCheckpointAtTick]
  simp only [Bool.and_eq_true, Bool.not_eq_true', decide_eq_true_eq, List.all_eq_true,
    List.any_eq_true, and_assoc]

/-- **Level 33 Lakatosian Refutation Witness (Cross-Tick Checkpoint Skew Blocked — Seam 33):**
    When manifold `0` checkpoints at `tickIndex = 1` and manifold `1` checkpoints at
    `tickIndex = 47`, the hardened barrier rejects both `targetTick = 1` and `targetTick = 47`
    (`false`), whereas synchronized checkpoints at `tickIndex = 4` inside `[0, 8]` pass (`true`). -/
theorem sol_omega_cross_tick_cadence_skew_rejected_witness :
    let win : CadenceWindowSpec := { startTick := 0, endTick := 50, active := true }
    let skewed : List CadenceCheckpointSpec :=
      [ { manifoldId := 0, tickIndex := 1, verified := true }
      , { manifoldId := 1, tickIndex := 47, verified := true } ]
    let synced : List CadenceCheckpointSpec :=
      [ { manifoldId := 0, tickIndex := 4, verified := true }
      , { manifoldId := 1, tickIndex := 4, verified := true } ]
    evaluateTickAlignedCadenceBarrier [0, 1] skewed win 1 false = false ∧
    evaluateTickAlignedCadenceBarrier [0, 1] skewed win 47 false = false ∧
    evaluateTickAlignedCadenceBarrier [0, 1] synced win 4 false = true := by
  decide

/-! ## 2. Level 34: Entangled Wavefront Propagation & Synchronized Sequencer Commits -/

/-- Single inter-manifold entangled propagation hop with link presence and PML parameters. -/
structure EntangledHopSpec where
  linkPresent    : Bool
  pmlCells       : Nat
  pmlGammaScaled : Nat
  deriving Repr, DecidableEq

def allEntangledHopsValid (hops : List EntangledHopSpec) : Bool :=
  hops.all (fun h => h.linkPresent && decide (0 < h.pmlCells) && decide (0 < h.pmlGammaScaled))

/-- Sequencer vote algebra exposing non-approve states (`hold`, `abstain`) audited in Seam 34. -/
inductive SequencerVoteKind where
  | approve
  | reject
  | hold
  | abstain
  | rejectGlobal
  deriving Repr, DecidableEq

/-- Hardened `evaluate_synchronized_commit_barrier` predicate (Seam 34 fix):
    requires all participants registered, active cadence window, global quorum,
    and strict unanimity `v == .approve` across every sequencer vote. -/
def evaluateSequencerCommitBarrier
    (votes : List SequencerVoteKind)
    (allRegistered windowValid globalQuorum : Bool) : Bool :=
  allRegistered &&
  windowValid &&
  globalQuorum &&
  votes.all (fun v => decide (v = .approve))

/-- **Level 34 Theorem A (Entangled Propagation Path & Unanimous Sequencer Barrier Soundness):**
    1. `allEntangledHopsValid hops = true` iff every hop has an active entanglement link,
       `0 < pmlCells`, and `0 < pmlGammaScaled`.
    2. `evaluateSequencerCommitBarrier` passes iff all sequencers are registered, the cadence
       window and global quorum hold, and EVERY sequencer vote is explicitly `.approve`. -/
theorem sol_omega_entangled_propagation_and_unanimous_sequencer_barrier_soundness
    (hops : List EntangledHopSpec)
    (votes : List SequencerVoteKind)
    (allRegistered windowValid globalQuorum : Bool) :
    (allEntangledHopsValid hops = true ↔
      ∀ h ∈ hops, h.linkPresent = true ∧ 0 < h.pmlCells ∧ 0 < h.pmlGammaScaled) ∧
    (evaluateSequencerCommitBarrier votes allRegistered windowValid globalQuorum = true ↔
      (allRegistered = true ∧
       windowValid = true ∧
       globalQuorum = true ∧
       ∀ v ∈ votes, v = .approve)) := by
  constructor
  · dsimp only [allEntangledHopsValid]
    simp only [List.all_eq_true, Bool.and_eq_true, decide_eq_true_eq, and_assoc]
  · dsimp only [evaluateSequencerCommitBarrier]
    simp only [Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq, and_assoc]

/-- **Level 34 Lakatosian Refutation Witness (`hold` / `abstain` Votes Blocked — Seam 34):**
    Non-approve votes (`hold`, `abstain`) strictly fail `evaluateSequencerCommitBarrier` (`false`),
    preventing silent approval treatment, whereas unanimous `.approve` votes pass (`true`). -/
theorem sol_omega_non_approve_hold_vote_rejected_witness :
    evaluateSequencerCommitBarrier [.approve, .hold] true true true = false ∧
    evaluateSequencerCommitBarrier [.approve, .abstain] true true true = false ∧
    evaluateSequencerCommitBarrier [.approve, .approve] true true true = true := by
  decide

/-- Entangled commit checkpoint carrying an explicit post-propagation `stateHash` (Seam 34 fix). -/
structure EntangledHashCheckpoint where
  manifoldId : Nat
  verified   : Bool
  stateHash  : Nat
  deriving Repr, DecidableEq

/-- Hardened `commit_shadow_entangled_epoch` predicate requiring every participating manifold
    to present a verified checkpoint agreeing on `expectedHash`, plus rollback & deadlock safety. -/
def evaluateEntangledHashEpoch
    (participants : List Nat)
    (checkpoints : List EntangledHashCheckpoint)
    (expectedHash : Nat)
    (rollbackReady noDeadlock noSplitBrain : Bool) : Bool :=
  rollbackReady &&
  noDeadlock &&
  noSplitBrain &&
  participants.all (fun m =>
    checkpoints.any (fun cp =>
      decide (cp.manifoldId = m) && cp.verified && decide (cp.stateHash = expectedHash))) &&
  checkpoints.all (fun cp => cp.verified && decide (cp.stateHash = expectedHash))

/-- **Level 34 Theorem B (State-Hash-Verified `EntangledCommitEpoch` Soundness & Divergence Rejection):**
    `evaluateEntangledHashEpoch` passes iff rollback snapshots exist, no deadlock or split-brain
    is present, every participant has a verified checkpoint matching `expectedHash`, and no
    checkpoint diverges from `expectedHash` (with concrete refutation for `101 ≠ 202`). -/
theorem sol_omega_entangled_epoch_state_hash_agreement_soundness
    (participants : List Nat)
    (checkpoints : List EntangledHashCheckpoint)
    (expectedHash : Nat)
    (rollbackReady noDeadlock noSplitBrain : Bool) :
    (evaluateEntangledHashEpoch participants checkpoints expectedHash
        rollbackReady noDeadlock noSplitBrain = true ↔
      (rollbackReady = true ∧
       noDeadlock = true ∧
       noSplitBrain = true ∧
       (∀ m ∈ participants,
         ∃ cp ∈ checkpoints, cp.manifoldId = m ∧ cp.verified = true ∧ cp.stateHash = expectedHash) ∧
       (∀ cp ∈ checkpoints, cp.verified = true ∧ cp.stateHash = expectedHash))) ∧
    evaluateEntangledHashEpoch [0, 1]
      [ { manifoldId := 0, verified := true, stateHash := 101 }
      , { manifoldId := 1, verified := true, stateHash := 202 } ]
      101 true true true = false := by
  refine ⟨?_, by decide⟩
  dsimp only [evaluateEntangledHashEpoch]
  simp only [Bool.and_eq_true, List.all_eq_true, List.any_eq_true, decide_eq_true_eq, and_assoc]

/-! ## 3. Level 35: Multi-Axis Entangled Feedback Contraction & Passive PML Damping Bounds -/

/-- Single-axis box-clamped half-gain step `d' = d - min(d / 2, c)`. -/
def axisClampedStep (err clampMax : Nat) : Nat :=
  err - Nat.min (err / 2) clampMax

/-- 3-axis (`phase`, `cadence`, `carrier`) L1 Lyapunov error potential. -/
def feedbackL1Potential (ePhase eCadence eCarrier : Nat) : Nat :=
  ePhase + eCadence + eCarrier

theorem axisClampedStep_bounds (err clampMax : Nat) (h_pos : 0 < clampMax) :
    axisClampedStep err clampMax ≤ err ∧
    err - axisClampedStep err clampMax ≤ clampMax ∧
    (2 ≤ err → axisClampedStep err clampMax < err) := by
  dsimp only [axisClampedStep]
  refine ⟨by omega, ?_, ?_⟩
  · by_cases h : err / 2 ≤ clampMax
    · have h_min : Nat.min (err / 2) clampMax = err / 2 := Nat.min_eq_left h
      rw [h_min]; omega
    · have h' : clampMax ≤ err / 2 := by omega
      have h_min : Nat.min (err / 2) clampMax = clampMax := Nat.min_eq_right h'
      rw [h_min]; omega
  · intro h_ge2
    by_cases h : err / 2 ≤ clampMax
    · have h_min : Nat.min (err / 2) clampMax = err / 2 := Nat.min_eq_left h
      rw [h_min]; omega
    · have h' : clampMax ≤ err / 2 := by omega
      have h_min : Nat.min (err / 2) clampMax = clampMax := Nat.min_eq_right h'
      rw [h_min]; omega

/-- **Level 35 Theorem A (3-Axis Box-Clamped Entangled Feedback L1-Lyapunov Contraction — Seam 35):**
    Under simultaneous box-clamped feedback across `phase_drift`, `cadence_drift`, and
    `carrier_error` with positive clamps `cPhase, cCadence, cCarrier > 0`:
      1. The 3-axis L1 Lyapunov potential never expands (`V' ≤ V`),
      2. Each axis step respects its policy adjustment bound (`e_k - e'_k ≤ c_k`),
      3. Whenever any axis has residual error `≥ 2` (including `cadence_drift ≥ 2`),
         the total L1 Lyapunov potential strictly contracts (`V' < V`). -/
theorem sol_omega_multiaxis_entangled_feedback_lyapunov_contraction
    (ePhase cPhase eCadence cCadence eCarrier cCarrier : Nat)
    (hp : 0 < cPhase) (hc : 0 < cCadence) (hr : 0 < cCarrier) :
    let p' := axisClampedStep ePhase cPhase
    let q' := axisClampedStep eCadence cCadence
    let r' := axisClampedStep eCarrier cCarrier
    feedbackL1Potential p' q' r' ≤ feedbackL1Potential ePhase eCadence eCarrier ∧
    (ePhase - p' ≤ cPhase ∧ eCadence - q' ≤ cCadence ∧ eCarrier - r' ≤ cCarrier) ∧
    ((2 ≤ ePhase ∨ 2 ≤ eCadence ∨ 2 ≤ eCarrier) →
      feedbackL1Potential p' q' r' < feedbackL1Potential ePhase eCadence eCarrier) := by
  have bp := axisClampedStep_bounds ePhase cPhase hp
  have bc := axisClampedStep_bounds eCadence cCadence hc
  have br := axisClampedStep_bounds eCarrier cCarrier hr
  dsimp only [feedbackL1Potential]
  refine ⟨by omega, ⟨bp.2.1, bc.2.1, br.2.1⟩, ?_⟩
  intro h_any
  rcases h_any with h_p | h_c | h_r
  · have h_strict := bp.2.2 h_p; omega
  · have h_strict := bc.2.2 h_c; omega
  · have h_strict := br.2.2 h_r; omega

/-- Hardened `validate_pml_feedback_adjustment` predicate in integer-scaled thousandths:
    `gammaMin ≤ gammaNew ≤ unitScale` (preventing both under-absorption and over-unity
    velocity inversion in `v_damped = v * (1 - gammaNew)`). -/
def validPassivePMLGamma (gammaNew gammaMin unitScale : Nat) : Bool :=
  decide (gammaMin ≤ gammaNew) && decide (gammaNew ≤ unitScale)

/-- **Level 35 Theorem B (Passive PML Velocity Damping & Over-Unity Amplification Refutation — Seam 35):**
    1. Whenever `0 < gammaMin`, `validPassivePMLGamma gammaNew gammaMin unitScale = true`,
       and initial wave speed satisfies `0 < v`, the scaled damped speed magnitude
       `(unitScale - gammaNew) * v` is strictly smaller than `unitScale * v` (`0 ≤ v_damped < v`).
    2. Conversely, an over-unity feedback adjustment `gammaNew = 250 > 2 * 100` (`unitScale = 100`)
       is rejected by `validPassivePMLGamma` (`false`) because `|100 - 250| = 150 > 100`
       amplifies boundary speed instead of absorbing energy. -/
theorem sol_omega_pml_passive_energy_damping_bounds
    (gammaNew gammaMin unitScale v : Nat)
    (h_min_pos : 0 < gammaMin)
    (h_valid : validPassivePMLGamma gammaNew gammaMin unitScale = true)
    (h_v_pos : 0 < v) :
    (unitScale - gammaNew) * v < unitScale * v ∧
    validPassivePMLGamma 250 5 100 = false := by
  dsimp only [validPassivePMLGamma] at h_valid
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h_valid
  have h_lt_scale : unitScale - gammaNew < unitScale := by omega
  have h_mul_lt : (unitScale - gammaNew) * v < unitScale * v :=
    Nat.mul_lt_mul_of_pos_right h_lt_scale h_v_pos
  exact ⟨h_mul_lt, by decide⟩

/-! ## 4. Level 36: Acyclic Topological `LevelUpSequence` DAG & Scoped 16-Gate Runtime Governor -/

/-- **Level 36 Theorem A (Topological `LevelUpSequence` Acyclic Precedence & Cycle Impossibility):**
    For any level-up dependency relation `dep : Nat → Nat → Prop` (`dep prereq dependent`)
    admitting a strict topological index map `pos : Nat → Nat` (`∀ u v, dep u v → pos u < pos v`):
      1. Self-loops are impossible (`∀ u, ¬ dep u u`),
      2. Mutual 2-cycles are impossible (`∀ u v, ¬ (dep u v ∧ dep v u)`),
      3. Multi-hop prerequisite chains preserve strict execution order
         (`∀ u v w, dep u v → dep v w → pos u < pos w`). -/
theorem sol_omega_topological_levelup_dag_acyclic_precedence_and_cycle_impossibility
    (dep : Nat → Nat → Prop) (pos : Nat → Nat)
    (h_topo : ∀ u v, dep u v → pos u < pos v) :
    (∀ u, ¬ dep u u) ∧
    (∀ u v, ¬ (dep u v ∧ dep v u)) ∧
    (∀ u v w, dep u v → dep v w → pos u < pos w) := by
  refine ⟨?_, ?_, ?_⟩
  · intro u h_self
    have h_lt := h_topo u u h_self
    omega
  · intro u v ⟨h_uv, h_vu⟩
    have h1 := h_topo u v h_uv
    have h2 := h_topo v u h_vu
    omega
  · intro u v w h_uv h_vw
    have h1 := h_topo u v h_uv
    have h2 := h_topo v w h_vw
    omega

/-- Scoped capability token model for sandbox runtime execution (`sol_runtime_token_vault.py`). -/
structure ScopedRuntimeToken where
  active            : Bool
  hasCourtAuth      : Bool
  hasRangerObserver : Bool
  hasRollbackRef    : Bool
  allowProduction   : Bool
  allowedLevel      : Nat
  allowedOpId       : Nat
  sandboxScopeId    : Nat
  expiresAt         : Nat
  deriving Repr, DecidableEq

/-- Hardened `validate_sandbox_court_token` + 16-gate `RuntimeGovernor` predicate (Seam 36 fix):
    enforces exact `sandboxScopeId` match, court/ranger/rollback bindings, non-expiration,
    non-auto-promotion, and strict prohibition of production execution. -/
def authorizeGovernedSandboxStep
    (tok : ScopedRuntimeToken)
    (reqLevel reqOpId reqScopeId now : Nat)
    (all16GatesPass autoPromote productionMode : Bool) : Bool :=
  all16GatesPass &&
  (!autoPromote) &&
  (!productionMode) &&
  tok.active &&
  tok.hasCourtAuth &&
  tok.hasRangerObserver &&
  tok.hasRollbackRef &&
  (!tok.allowProduction) &&
  decide (reqLevel ≤ tok.allowedLevel) &&
  decide (tok.allowedOpId = reqOpId) &&
  decide (tok.sandboxScopeId = reqScopeId) &&
  decide (now < tok.expiresAt)

/-- **Level 36 Theorem B (Scoped `RuntimeToken` & 16-Gate Runtime Governor Invariance — Seam 36):**
    1. `authorizeGovernedSandboxStep` authorizes a sandbox step iff all 16 runtime gates pass,
       `autoPromote = false`, `productionMode = false`, the token is active and non-expired
       (`now < tok.expiresAt`), carries court authorization, ranger observer, and rollback
       references, forbids production (`tok.allowProduction = false`), covers `reqLevel`,
       and matches both `reqOpId` and `reqScopeId`.
    2. Concrete Seam 36 refutation witness: a token scoped to `sandboxScopeId = 1` (`"shadow_only"`)
       is strictly rejected (`false`) when `reqScopeId = 2` (`"sandbox_core"`), and enabling
       `autoPromote = true` is strictly rejected (`false`). -/
theorem sol_omega_scoped_runtime_token_and_16_gate_governor_invariance
    (tok : ScopedRuntimeToken)
    (reqLevel reqOpId reqScopeId now : Nat)
    (all16GatesPass autoPromote productionMode : Bool) :
    (authorizeGovernedSandboxStep tok reqLevel reqOpId reqScopeId now
        all16GatesPass autoPromote productionMode = true ↔
      (all16GatesPass = true ∧
       autoPromote = false ∧
       productionMode = false ∧
       tok.active = true ∧
       tok.hasCourtAuth = true ∧
       tok.hasRangerObserver = true ∧
       tok.hasRollbackRef = true ∧
       tok.allowProduction = false ∧
       reqLevel ≤ tok.allowedLevel ∧
       tok.allowedOpId = reqOpId ∧
       tok.sandboxScopeId = reqScopeId ∧
       now < tok.expiresAt)) ∧
    (let validTok : ScopedRuntimeToken :=
      { active := true
      , hasCourtAuth := true
      , hasRangerObserver := true
      , hasRollbackRef := true
      , allowProduction := false
      , allowedLevel := 36
      , allowedOpId := 10
      , sandboxScopeId := 1
      , expiresAt := 500 }
     authorizeGovernedSandboxStep validTok 36 10 2 100 true false false = false ∧
     authorizeGovernedSandboxStep validTok 36 10 1 100 true true false = false ∧
     authorizeGovernedSandboxStep validTok 36 10 1 100 true false false = true) := by
  refine ⟨?_, by decide⟩
  dsimp only [authorizeGovernedSandboxStep]
  simp only [Bool.and_eq_true, Bool.not_eq_true', decide_eq_true_eq, and_assoc]

end AMB.SOL.CadenceEntangledFeedbackGovernance
