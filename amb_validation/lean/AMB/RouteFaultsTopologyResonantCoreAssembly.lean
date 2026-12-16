import AMB.ArithmeticAtomicRelocationFaultRebalance

namespace AMB.SOL.RouteFaultsTopologyResonantCoreAssembly

/-!
# Sovereign Levels 42–45: Route/Optimization Fault Matrices, Multi-Manifold Topology Relocation, Entangled Resonant Cadence Autonomy & 2/4/8-Core Sovereign Multi-Core Assembly

This module mechanizes the ten core theorems and Lakatosian refutation witnesses governing
Levels 42–45 of the Omega ($\omega$) Continuum Waveguide Sovereign Ladder:

1. **Level 42 (`RouteFaultRanger` — Seam 42):** Non-empty `33`-fault + `9`-regression matrix
   soundness, mandatory `costAuditOk ∧ waveguideAuditOk ∧ oracleReportOk` conjunction, and
   `7`-component `RouteRebalanceSnapshot7` exact rollback restoration.
2. **Level 43 (`TopologyRelocationRanger` — Seam 43):** Lossless node-AND-edge `TopologyShapeGuard`
   conservation (refuting `16 -> 0` edge-severing), abort-monotonic 4-stage
   `TopologyMigrationProtocol` commit soundness, and concurrent multi-manifold 2D coordinate
   reshape bijection roundtrip.
3. **Level 44 (`ResonantCadenceRanger` — Seam 44):** Multi-step closed-loop resonant feedback
   Lyapunov contraction with all-observation trajectory abort enforcement, and `Option Bool`
   `None`-safe status extraction (refuting Python's `False or True == True` failure-masking bug)
   under `CadenceAutonomyGuard`.
4. **Level 45 (`CoreAssemblyRanger` — Seam 45):** `2/4/8`-core `2`-core-cluster partition &
   `8`-stage pipeline completeness, injective disjoint core-to-waveguide lane binding
   (refuting modulo co-lane aliasing when `numLanes < numCores`), and threshold-gated
   `CoreAssemblyRanger` promotion readiness.
-/

/-! ## 1. Level 42: Non-Empty Route/Optimization Fault Matrices & 7-Component Rollback -/

/-- Hardened `RouteFaultRanger` promotion-readiness predicate (Seam 42 fix):
    requires non-empty fault (`0 < faultTotal`) and optimization-regression (`0 < regTotal`)
    matrices, zero failures across both, verified rollback, protected active tables,
    oracle agreement, and explicit `costAuditOk`, `waveguideAuditOk`, and `oracleReportOk`. -/
def evaluateHardenedRouteFaultRanger
    (faultTotal faultFailed regTotal regFailed : Nat)
    (rbSuccess tablesProtected oracleAgreed costAuditOk waveguideAuditOk oracleReportOk : Bool) : Bool :=
  decide (0 < faultTotal) &&
  decide (faultFailed = 0) &&
  decide (0 < regTotal) &&
  decide (regFailed = 0) &&
  rbSuccess &&
  tablesProtected &&
  oracleAgreed &&
  costAuditOk &&
  waveguideAuditOk &&
  oracleReportOk

/-- **Level 42 Theorem A (Non-Empty Route-Fault & Regression Matrix Conjunction Soundness — Seam 42):**
    1. `evaluateHardenedRouteFaultRanger` approves promotion iff both matrices are strictly
       non-empty (`0 < faultTotal ∧ 0 < regTotal`), zero cases fail, and every rollback,
       table-protection, cost-fault, waveguide-fault, and oracle check succeeds.
    2. Concrete refutation witnesses confirm that vacuous `0`-case fault matrices and failed
       waveguide-fault audits are strictly rejected (`false`), whereas the full `33 + 9`
       clean audit passes (`true`). -/
theorem sol_omega_nonempty_route_fault_and_regression_matrix_soundness
    (faultTotal faultFailed regTotal regFailed : Nat)
    (rbSuccess tablesProtected oracleAgreed costAuditOk waveguideAuditOk oracleReportOk : Bool) :
    (evaluateHardenedRouteFaultRanger faultTotal faultFailed regTotal regFailed
        rbSuccess tablesProtected oracleAgreed costAuditOk waveguideAuditOk oracleReportOk = true ↔
      (0 < faultTotal ∧
       faultFailed = 0 ∧
       0 < regTotal ∧
       regFailed = 0 ∧
       rbSuccess = true ∧
       tablesProtected = true ∧
       oracleAgreed = true ∧
       costAuditOk = true ∧
       waveguideAuditOk = true ∧
       oracleReportOk = true)) ∧
    (evaluateHardenedRouteFaultRanger 0 0 9 0 true true true true true true = false ∧
     evaluateHardenedRouteFaultRanger 33 0 9 0 true true true true false true = false ∧
     evaluateHardenedRouteFaultRanger 33 0 9 0 true true true false true true = false ∧
     evaluateHardenedRouteFaultRanger 33 0 9 0 true true true true true true = true) := by
  constructor
  · dsimp only [evaluateHardenedRouteFaultRanger]
    simp only [Bool.and_eq_true, decide_eq_true_eq, and_assoc]
  · decide

/-- 7-component `RouteRebalanceRollbackSnapshot` state model paired with active-table protection
    and quarantine-evidence flags (Seam 42 baseline-parametric rollback model). -/
structure RouteRebalanceSnapshot7 (α : Type) where
  routePlan : α
  rebalancePlan : α
  carrierAssignments : α
  laneLoads : α
  routeCosts : α
  cadenceTables : α
  phaseTables : α
  activeTablesOverwritten : Bool
  quarantineFlagsRecorded : Bool
  deriving DecidableEq, Repr

/-- Adversarial shadow fault injection corrupting all 7 candidate maps simultaneously. -/
def injectRouteRebalanceFault7 (s : RouteRebalanceSnapshot7 α) (corrupt : α) :
    RouteRebalanceSnapshot7 α :=
  { s with
    routePlan := corrupt
    rebalancePlan := corrupt
    carrierAssignments := corrupt
    laneLoads := corrupt
    routeCosts := corrupt
    cadenceTables := corrupt
    phaseTables := corrupt }

/-- Baseline-anchored transactional rollback restoring all 7 components from `baseline`
    while guaranteeing `activeTablesOverwritten = false` and `quarantineFlagsRecorded = true`. -/
def rollbackToBaseline7 (baseline _corrupted : RouteRebalanceSnapshot7 α) :
    RouteRebalanceSnapshot7 α :=
  { baseline with
    activeTablesOverwritten := false
    quarantineFlagsRecorded := true }

/-- Full fault-injection followed by baseline rollback transition. -/
def faultThenRollback7 (baseline : RouteRebalanceSnapshot7 α) (corrupt : α) :
    RouteRebalanceSnapshot7 α :=
  rollbackToBaseline7 baseline (injectRouteRebalanceFault7 baseline corrupt)

/-- **Level 42 Theorem B (7-Component Route-Rebalance Rollback Exact Restoration — Seam 42):**
    For any arbitrary baseline state `baseline` (without hardcoded mock dictionary assumptions!)
    and any injected corruption payload `corrupt`, `faultThenRollback7` restores all 7 snapshot
    components identically to `baseline`, enforces `activeTablesOverwritten = false`, and records
    quarantine audit flags (`quarantineFlagsRecorded = true`). -/
theorem sol_omega_route_rebalance_7_component_rollback_exact_restoration
    {α : Type} (baseline : RouteRebalanceSnapshot7 α) (corrupt : α) :
    let after := faultThenRollback7 baseline corrupt
    after.routePlan = baseline.routePlan ∧
    after.rebalancePlan = baseline.rebalancePlan ∧
    after.carrierAssignments = baseline.carrierAssignments ∧
    after.laneLoads = baseline.laneLoads ∧
    after.routeCosts = baseline.routeCosts ∧
    after.cadenceTables = baseline.cadenceTables ∧
    after.phaseTables = baseline.phaseTables ∧
    after.activeTablesOverwritten = false ∧
    after.quarantineFlagsRecorded = true := by
  dsimp only [faultThenRollback7, rollbackToBaseline7]
  exact ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-! ## 2. Level 43: Lossless Node+Edge TopologyShapeGuard, Abort-Monotonic Migration & 2D Reshape Bijection -/

/-- Hardened `TopologyShapeGuard` predicate (Seam 43 fix):
    enforces non-empty participant topology (`0 < participantsBefore`), participant count
    conservation, node count conservation, **AND** edge count conservation (`edgesBefore = edgesAfter`)
    alongside shard, carrier, lane, PML, and entanglement invariants. -/
def validateLosslessTopologyShape
    (participantsBefore participantsAfter nodesBefore nodesAfter edgesBefore edgesAfter : Nat)
    (shardsPreserved carriersPreserved lanesPreserved pmlPreserved entanglementPreserved : Bool) : Bool :=
  decide (0 < participantsBefore) &&
  decide (participantsBefore = participantsAfter) &&
  decide (nodesBefore = nodesAfter) &&
  decide (edgesBefore = edgesAfter) &&
  shardsPreserved &&
  carriersPreserved &&
  lanesPreserved &&
  pmlPreserved &&
  entanglementPreserved

/-- **Level 43 Theorem A (Lossless Node-AND-Edge `TopologyShapeGuard` Conservation — Seam 43):**
    `validateLosslessTopologyShape` passes iff participant count is positive and preserved,
    both `nodesBefore = nodesAfter` and `edgesBefore = edgesAfter` hold, and all physical
    waveguide invariants hold. Severing all 28 edges (`28 -> 0`) while keeping 64 nodes intact,
    or passing a `0`-participant topology, is strictly rejected (`false`). -/
theorem sol_omega_lossless_topology_shape_node_and_edge_conservation
    (participantsBefore participantsAfter nodesBefore nodesAfter edgesBefore edgesAfter : Nat)
    (shardsPreserved carriersPreserved lanesPreserved pmlPreserved entanglementPreserved : Bool) :
    (validateLosslessTopologyShape participantsBefore participantsAfter
        nodesBefore nodesAfter edgesBefore edgesAfter
        shardsPreserved carriersPreserved lanesPreserved pmlPreserved entanglementPreserved = true ↔
      (0 < participantsBefore ∧
       participantsBefore = participantsAfter ∧
       nodesBefore = nodesAfter ∧
       edgesBefore = edgesAfter ∧
       shardsPreserved = true ∧
       carriersPreserved = true ∧
       lanesPreserved = true ∧
       pmlPreserved = true ∧
       entanglementPreserved = true)) ∧
    (validateLosslessTopologyShape 4 4 64 64 28 0 true true true true true = false ∧
     validateLosslessTopologyShape 0 0 64 64 28 28 true true true true true = false ∧
     validateLosslessTopologyShape 4 4 64 64 28 28 true true true true true = true) := by
  constructor
  · dsimp only [validateLosslessTopologyShape]
    simp only [Bool.and_eq_true, decide_eq_true_eq, and_assoc]
  · decide

/-- 4-stage `TopologyMigrationProtocol` state record (`Prepare -> Transfer -> Verify -> Commit/Abort`). -/
structure TopologyMigrationProtocolState where
  prepared : Bool
  snapshotCaptured : Bool
  transferred : Bool
  verified : Bool
  shapeGuardPassed : Bool
  aborted : Bool
  activeTablesUntouched : Bool
  sourceDigest : Nat
  targetDigest : Nat
  deriving DecidableEq, Repr

/-- Transition to explicit aborted state (`abort_topology_migration`). -/
def abortTopologyMigration (st : TopologyMigrationProtocolState) : TopologyMigrationProtocolState :=
  { st with aborted := true }

/-- Hardened `commit_topology_migration_shadow` predicate (Seam 43 fix):
    blocks post-abort commits (`st.aborted = false`) and requires all 4 stages + digest parity. -/
def commitHardenedTopologyMigration (st : TopologyMigrationProtocolState) : Bool :=
  decide (st.aborted = false) &&
  st.prepared &&
  st.snapshotCaptured &&
  st.transferred &&
  st.verified &&
  st.shapeGuardPassed &&
  st.activeTablesUntouched &&
  decide (st.sourceDigest = st.targetDigest)

/-- **Level 43 Theorem B (Abort-Monotonic 4-Stage Topology Migration Commit Soundness — Seam 43):**
    1. **Abort Monotonicity:** Once `abortTopologyMigration` runs, `commitHardenedTopologyMigration`
       is identically `false` regardless of earlier `prepared` / `transferred` / `verified` flags.
    2. **Unprepared Blocking:** `st.prepared = false → commitHardenedTopologyMigration st = false`.
    3. **Exact Commit Characterization:** Commit succeeds iff `aborted = false`, all 4 stages and
       `shapeGuardPassed` hold, `activeTablesUntouched = true`, and `sourceDigest = targetDigest`. -/
theorem sol_omega_abort_monotonic_4_stage_topology_migration_soundness
    (st : TopologyMigrationProtocolState) :
    commitHardenedTopologyMigration (abortTopologyMigration st) = false ∧
    (st.prepared = false → commitHardenedTopologyMigration st = false) ∧
    (commitHardenedTopologyMigration st = true ↔
      (st.aborted = false ∧
       st.prepared = true ∧
       st.snapshotCaptured = true ∧
       st.transferred = true ∧
       st.verified = true ∧
       st.shapeGuardPassed = true ∧
       st.activeTablesUntouched = true ∧
       st.sourceDigest = st.targetDigest)) := by
  refine ⟨?_, ?_, ?_⟩
  · dsimp only [commitHardenedTopologyMigration, abortTopologyMigration]
    simp
  · intro hPrep
    dsimp only [commitHardenedTopologyMigration]
    rw [hPrep]
    simp
  · dsimp only [commitHardenedTopologyMigration]
    simp only [Bool.and_eq_true, decide_eq_true_eq, and_assoc]

/-- Forward row-major 2D manifold coordinate reshape `(r, c)` from width `c1` to width `c2`. -/
def reshape2DForward (c1 c2 r c : Nat) : Nat × Nat :=
  let lin := r * c1 + c
  (lin / c2, lin % c2)

/-- Inverse row-major 2D manifold coordinate reshape `(r2, c2Idx)` from width `c2` back to `c1`. -/
def reshape2DInverse (c1 c2 r2 c2Idx : Nat) : Nat × Nat :=
  let lin := r2 * c2 + c2Idx
  (lin / c1, lin % c1)

/-- **Level 43 Theorem C (Concurrent Multi-Manifold 2D Coordinate Reshape Bijection):**
    Whenever source shape `(r1, c1)` and target shape `(r2, c2)` conserve basin capacity
    (`r1 * c1 = r2 * c2`, `0 < c1`, `0 < c2`), every valid coordinate `(r, c)` (`r < r1`, `c < c1`)
    maps into valid target coordinates `(< r2, < c2)` and round-trips losslessly under
    `reshape2DInverse`. -/
theorem sol_omega_multimanifold_coordinate_reshape_bijection_composition
    (r1 c1 r2 c2 r c : Nat)
    (hC1 : 0 < c1)
    (hC2 : 0 < c2)
    (hEq : r1 * c1 = r2 * c2)
    (hr : r < r1)
    (hc : c < c1) :
    let tgt := reshape2DForward c1 c2 r c
    tgt.1 < r2 ∧
    tgt.2 < c2 ∧
    reshape2DInverse c1 c2 tgt.1 tgt.2 = (r, c) := by
  dsimp only [reshape2DForward, reshape2DInverse]
  have hStep : (r + 1) * c1 ≤ r1 * c1 := Nat.mul_le_mul_right c1 hr
  have hExpand : (r + 1) * c1 = r * c1 + c1 := by
    rw [Nat.add_mul, Nat.one_mul]
  have hLinLt : r * c1 + c < r2 * c2 := by
    omega
  have hDivMod2 : c2 * ((r * c1 + c) / c2) + (r * c1 + c) % c2 = r * c1 + c :=
    Nat.div_add_mod (r * c1 + c) c2
  have hMulCommR2 : r2 * c2 = c2 * r2 := Nat.mul_comm r2 c2
  have hRow2Lt : (r * c1 + c) / c2 < r2 := by
    apply Nat.lt_of_not_le
    intro hGe
    have hMulGe : c2 * r2 ≤ c2 * ((r * c1 + c) / c2) := Nat.mul_le_mul_left c2 hGe
    omega
  have hCol2Lt : (r * c1 + c) % c2 < c2 := Nat.mod_lt (r * c1 + c) hC2
  have hReconstruct : ((r * c1 + c) / c2) * c2 + (r * c1 + c) % c2 = r * c1 + c := by
    rw [Nat.mul_comm ((r * c1 + c) / c2) c2]
    exact hDivMod2
  have hDivMod1 : c1 * ((r * c1 + c) / c1) + (r * c1 + c) % c1 = r * c1 + c :=
    Nat.div_add_mod (r * c1 + c) c1
  have hMod1Lt : (r * c1 + c) % c1 < c1 := Nat.mod_lt (r * c1 + c) hC1
  have hMulCommR : r * c1 = c1 * r := Nat.mul_comm r c1
  have hNotGt : ¬ (r < (r * c1 + c) / c1) := by
    intro hGt
    have hMul : c1 * (r + 1) ≤ c1 * ((r * c1 + c) / c1) := Nat.mul_le_mul_left c1 hGt
    have hDist : c1 * (r + 1) = c1 * r + c1 := by
      rw [Nat.mul_add, Nat.mul_one]
    omega
  have hNotLt : ¬ ((r * c1 + c) / c1 < r) := by
    intro hLt
    have hMul : c1 * (((r * c1 + c) / c1) + 1) ≤ c1 * r := Nat.mul_le_mul_left c1 hLt
    have hDist : c1 * (((r * c1 + c) / c1) + 1) = c1 * ((r * c1 + c) / c1) + c1 := by
      rw [Nat.mul_add, Nat.mul_one]
    omega
  have hQuotEq : (r * c1 + c) / c1 = r :=
    Nat.le_antisymm (Nat.le_of_not_lt hNotGt) (Nat.le_of_not_lt hNotLt)
  have hDivMod1Eq : c1 * r + (r * c1 + c) % c1 = r * c1 + c := by
    have hTmp := hDivMod1
    rw [hQuotEq] at hTmp
    exact hTmp
  have hRemEq : (r * c1 + c) % c1 = c := by omega
  refine ⟨hRow2Lt, hCol2Lt, ?_⟩
  rw [hReconstruct, hQuotEq, hRemEq]

/-! ## 3. Level 44: Closed-Loop Resonant Feedback Contraction & `None`-Safe Cadence Autonomy -/

/-- Scaled discrete closed-loop resonant feedback step:
    $d_{t+1} = \lfloor d_t \cdot (\text{scale} - \text{gain}) / \text{scale} \rfloor$. -/
def resonantFeedbackStepScaled (scale gain drift : Nat) : Nat :=
  (drift * (scale - gain)) / scale

/-- All-observation multi-step resonant feedback trajectory safety gate (Seam 44 fix):
    requires a non-empty observation trace and enforces `drift <= maxDrift`,
    `minCoherence <= coherence`, and `crosstalk <= maxCrosstalk` at **every** step. -/
def evaluateResonantFeedbackTrajectory
    (maxDrift minCoherence maxCrosstalk : Nat)
    (obs : List (Nat × Nat × Nat)) : Bool :=
  decide (obs ≠ []) &&
  obs.all (fun o =>
    decide (o.1 ≤ maxDrift) &&
    decide (minCoherence ≤ o.2.1) &&
    decide (o.2.2 ≤ maxCrosstalk))

/-- **Level 44 Theorem A (Closed-Loop Resonant Contraction & All-Step Abort Soundness — Seam 44):**
    1. For any positive fixed-point `scale`, feedback gain `0 < gain ≤ scale / 2`, and positive
       phase drift `0 < drift`, a single closed-loop resonant feedback step strictly contracts
       drift (`resonantFeedbackStepScaled scale gain drift < drift`).
    2. `evaluateResonantFeedbackTrajectory` passes iff `obs ≠ []` and **every** observation in
       the trajectory satisfies all three phase/coherence/crosstalk safety bounds—refuting
       mid-trajectory decoherence spikes (`step 1` coherence `40 < 95` returns `false`). -/
theorem sol_omega_closed_loop_resonant_feedback_contraction_and_all_step_abort
    (scale gain drift maxDrift minCoherence maxCrosstalk : Nat)
    (obs : List (Nat × Nat × Nat)) :
    ((0 < scale ∧ 0 < gain ∧ gain ≤ scale / 2 ∧ 0 < drift) →
      resonantFeedbackStepScaled scale gain drift < drift) ∧
    (evaluateResonantFeedbackTrajectory maxDrift minCoherence maxCrosstalk obs = true ↔
      (obs ≠ [] ∧
       ∀ o ∈ obs, o.1 ≤ maxDrift ∧ minCoherence ≤ o.2.1 ∧ o.2.2 ≤ maxCrosstalk)) ∧
    (evaluateResonantFeedbackTrajectory 10 95 5 [(2, 97, 1), (2, 40, 1)] = false ∧
     evaluateResonantFeedbackTrajectory 10 95 5 [(4, 96, 1), (2, 98, 1)] = true) := by
  refine ⟨?_, ?_, ?_⟩
  · rintro ⟨hScale, hGainPos, hGainHalf, hDriftPos⟩
    dsimp only [resonantFeedbackStepScaled]
    have hGainLtScale : gain < scale := by omega
    have hSub : drift * (scale - gain) = drift * scale - drift * gain :=
      Nat.mul_sub_left_distrib drift scale gain
    have hProdPos : 0 < drift * gain := Nat.mul_pos hDriftPos hGainPos
    have hProdLe : drift * gain ≤ drift * scale :=
      Nat.mul_le_mul_left drift (Nat.le_of_lt hGainLtScale)
    have hNumLt : drift * (scale - gain) < scale * drift := by
      have hComm : drift * scale = scale * drift := Nat.mul_comm drift scale
      omega
    have hDivMod :
        scale * ((drift * (scale - gain)) / scale) + (drift * (scale - gain)) % scale =
          drift * (scale - gain) :=
      Nat.div_add_mod (drift * (scale - gain)) scale
    apply Nat.lt_of_not_le
    intro hGe
    have hMulGe : scale * drift ≤ scale * ((drift * (scale - gain)) / scale) :=
      Nat.mul_le_mul_left scale hGe
    omega
  · dsimp only [evaluateResonantFeedbackTrajectory]
    simp only [Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, and_assoc]
  · decide

/-- Legacy buggy Python `or`-chained boolean extraction (`result.success or getattr(report, "success", True)`),
    which evaluates `false || true = true` whenever an `AutonomousCadenceSyncReport` fails! -/
def extractBoolBuggyOr (inner outer : Option Bool) : Bool :=
  (inner.getD true) || (outer.getD true)

/-- Hardened `None`-safe boolean extraction (Seam 44 fix): preserves `some false` without falling
    through to `outer` or `fallback`. -/
def extractBoolNoneSafe (inner outer : Option Bool) (fallback : Bool) : Bool :=
  match inner with
  | some b => b
  | none =>
    match outer with
    | some b => b
    | none => fallback

/-- Hardened `ResonantCadenceRanger` readiness predicate combining `None`-safe report extraction
    with `CadenceAutonomyGuard` bounded-iteration and zero-overwrite invariants. -/
def evaluateHardenedResonantCadenceReady
    (fbOpt syncInner syncOuter ctrlOpt guardOpt : Option Bool)
    (iterations maxIterations : Nat)
    (activeTablesOverwritten : Bool) : Bool :=
  extractBoolNoneSafe fbOpt none false &&
  extractBoolNoneSafe syncInner syncOuter false &&
  extractBoolNoneSafe ctrlOpt none false &&
  extractBoolNoneSafe guardOpt none false &&
  decide (iterations ≤ maxIterations) &&
  decide (activeTablesOverwritten = false)

/-- **Level 44 Theorem B (`None`-Safe Cadence Sync Extraction & Autonomy Guard Soundness — Seam 44):**
    1. **Seam 44 Refutation & Patch Witness:** On a failed `AutonomousCadenceSyncReport`
       (`syncInner = some false`, `syncOuter = none`), legacy `extractBoolBuggyOr` falsely returns
       `true`, whereas `extractBoolNoneSafe` and `evaluateHardenedResonantCadenceReady` return `false`.
    2. **General Soundness:** When all four report verdicts are present (`some ...`), readiness holds
       iff every subsystem succeeded, `iterations ≤ maxIterations`, and `activeTablesOverwritten = false`. -/
theorem sol_omega_none_safe_cadence_sync_and_autonomy_guard_soundness
    (fb syncOk ctrlOk guardOk : Bool)
    (syncOuter : Option Bool)
    (iterations maxIterations : Nat)
    (activeTablesOverwritten : Bool) :
    (extractBoolBuggyOr (some false) none = true ∧
     extractBoolNoneSafe (some false) none true = false ∧
     evaluateHardenedResonantCadenceReady
       (some true) (some false) none (some true) (some true) 2 5 false = false) ∧
    (evaluateHardenedResonantCadenceReady
        (some fb) (some syncOk) syncOuter (some ctrlOk) (some guardOk)
        iterations maxIterations activeTablesOverwritten = true ↔
      (fb = true ∧
       syncOk = true ∧
       ctrlOk = true ∧
       guardOk = true ∧
       iterations ≤ maxIterations ∧
       activeTablesOverwritten = false)) := by
  constructor
  · decide
  · dsimp only [evaluateHardenedResonantCadenceReady, extractBoolNoneSafe]
    simp only [Bool.and_eq_true, decide_eq_true_eq, and_assoc]

/-! ## 4. Level 45: 2/4/8-Core Cluster Assembly, Disjoint Waveguide Lane Binding & Threshold Readiness -/

/-- Sovereign multi-core topology admissibility predicate (`2`, `4`, or `8` cores). -/
def isValidSovereignCoreCount (c : Nat) : Bool :=
  decide (c = 2 ∨ c = 4 ∨ c = 8)

/-- Number of 2-core sovereign clusters (`c / 2`). -/
def clusterCountForCores (c : Nat) : Nat := c / 2

/-- Total core-stage bindings across the canonical 8-stage sovereign multi-core pipeline (`8 * c`). -/
def pipelineBindingCount8Stage (c : Nat) : Nat := 8 * c

/-- **Level 45 Theorem A (`2/4/8`-Core 2-Core-Cluster Partition & 8-Stage Pipeline Completeness):**
    Every admissible sovereign core count `c ∈ {2, 4, 8}` partitions into `c / 2 > 0` exact
    2-core clusters with zero remainder (`2 * (c / 2) = c`, `c % 2 = 0`) and yields between `16`
    and `64` complete 8-stage pipeline bindings, while invalid non-power-of-two counts (`c = 5`)
    are strictly rejected (`false`). -/
theorem sol_omega_2_4_8_core_cluster_partition_and_8_stage_pipeline_completeness
    (c : Nat) :
    (isValidSovereignCoreCount c = true →
      (0 < clusterCountForCores c ∧
       2 * clusterCountForCores c = c ∧
       c % 2 = 0 ∧
       16 ≤ pipelineBindingCount8Stage c ∧
       pipelineBindingCount8Stage c ≤ 64)) ∧
    isValidSovereignCoreCount 5 = false := by
  constructor
  · intro h
    simp only [isValidSovereignCoreCount, decide_eq_true_eq] at h
    rcases h with rfl | rfl | rfl <;> decide
  · decide

/-- Modulo lane assignment `coreIdx % numLanes` used by `build_core_waveguide_binding_plan`. -/
def assignedLane (numLanes coreIdx : Nat) : Nat :=
  coreIdx % numLanes

/-- Disjoint core-to-waveguide lane binding precondition (`0 < numCores ≤ numLanes`). -/
def hasDisjointCoreLaneBindings (numCores numLanes : Nat) : Bool :=
  decide (0 < numCores) && decide (numCores ≤ numLanes)

/-- **Level 45 Theorem B (Disjoint Core-Waveguide Lane Binding & Co-Lane Aliasing Refutation — Seam 45):**
    1. Whenever `hasDisjointCoreLaneBindings numCores numLanes = true` (e.g. `2/4/8` cores over
       `8` or `16` waveguide lanes), distinct cores `i ≠ j` (`i, j < numCores`) bind to strictly
       disjoint waveguide lanes (`assignedLane numLanes i ≠ assignedLane numLanes j`).
    2. **Pigeonhole Co-Lane Collision Witness:** Binding `8` cores onto only `4` waveguide lanes
       fails `hasDisjointCoreLaneBindings 8 4 = false` and aliases `core_0` and `core_4` onto the
       exact same lane (`assignedLane 4 0 = assignedLane 4 4`). -/
theorem sol_omega_disjoint_core_waveguide_lane_binding_soundness
    (numCores numLanes : Nat) :
    (hasDisjointCoreLaneBindings numCores numLanes = true →
      ∀ i j : Nat,
        i < numCores →
        j < numCores →
        i ≠ j →
        assignedLane numLanes i ≠ assignedLane numLanes j) ∧
    (hasDisjointCoreLaneBindings 8 4 = false ∧
     assignedLane 4 0 = assignedLane 4 4 ∧
     hasDisjointCoreLaneBindings 8 16 = true) := by
  constructor
  · intro hDisj i j hi hj hNe
    dsimp only [hasDisjointCoreLaneBindings] at hDisj
    simp only [Bool.and_eq_true, decide_eq_true_eq] at hDisj
    have hiLane : i < numLanes := Nat.lt_of_lt_of_le hi hDisj.2
    have hjLane : j < numLanes := Nat.lt_of_lt_of_le hj hDisj.2
    dsimp only [assignedLane]
    rw [Nat.mod_eq_of_lt hiLane, Nat.mod_eq_of_lt hjLane]
    exact hNe
  · decide

/-- `CoreAssemblyRanger` quarantine recommendation tag. -/
inductive QuarantineRec where
  | none
  | holdAssembly
  | quarantineCore
  | quarantineStage
  deriving DecidableEq, Repr

/-- Hardened `CoreAssemblyRanger` promotion-readiness predicate (Seam 45 fix):
    enforces admissible `2/4/8` core count, all 5 subsystem gates, oracle match, rollback
    readiness, `qRec = .none`, AND explicit `<= maxBudget` bounds across `stageLatency`,
    `backpressure`, `crossCoreStalls`, `cadenceSkew`, `wavefrontDrift`, and `carrierDrift`
    so `review_core_assembly_ranger_packet`'s Court safeguards are never short-circuited! -/
def evaluateHardenedCoreAssemblyReady
    (coreCount : Nat)
    (passedGates oracleMatch rollbackReady : Bool)
    (qRec : QuarantineRec)
    (stageLatency backpressure crossCoreStalls cadenceSkew wavefrontDrift carrierDrift maxBudget : Nat) :
    Bool :=
  isValidSovereignCoreCount coreCount &&
  passedGates &&
  oracleMatch &&
  rollbackReady &&
  decide (qRec = .none) &&
  decide (stageLatency ≤ maxBudget) &&
  decide (backpressure ≤ maxBudget) &&
  decide (crossCoreStalls ≤ maxBudget) &&
  decide (cadenceSkew ≤ maxBudget) &&
  decide (wavefrontDrift ≤ maxBudget) &&
  decide (carrierDrift ≤ maxBudget)

/-- **Level 45 Theorem C (Threshold-Gated `CoreAssemblyRanger` Promotion Soundness — Seam 45):**
    1. `evaluateHardenedCoreAssemblyReady` returns `true` iff `coreCount ∈ {2, 4, 8}`, all gate,
       oracle, and rollback preconditions hold, `qRec = .none`, and all 6 timing/stall/skew metrics
       lie within `maxBudget`.
    2. Concrete refutation witnesses confirm that `stageLatency = 28 > 10` or `qRec = .holdAssembly`
       strictly blocks promotion (`false`), whereas clean `8`-core assembly passes (`true`). -/
theorem sol_omega_threshold_gated_core_assembly_promotion_soundness
    (coreCount : Nat)
    (passedGates oracleMatch rollbackReady : Bool)
    (qRec : QuarantineRec)
    (stageLatency backpressure crossCoreStalls cadenceSkew wavefrontDrift carrierDrift maxBudget : Nat) :
    (evaluateHardenedCoreAssemblyReady coreCount passedGates oracleMatch rollbackReady qRec
        stageLatency backpressure crossCoreStalls cadenceSkew wavefrontDrift carrierDrift maxBudget = true ↔
      ((coreCount = 2 ∨ coreCount = 4 ∨ coreCount = 8) ∧
       passedGates = true ∧
       oracleMatch = true ∧
       rollbackReady = true ∧
       qRec = .none ∧
       stageLatency ≤ maxBudget ∧
       backpressure ≤ maxBudget ∧
       crossCoreStalls ≤ maxBudget ∧
       cadenceSkew ≤ maxBudget ∧
       wavefrontDrift ≤ maxBudget ∧
       carrierDrift ≤ maxBudget)) ∧
    (evaluateHardenedCoreAssemblyReady 8 true true true .none 28 2 1 1 1 1 10 = false ∧
     evaluateHardenedCoreAssemblyReady 8 true true true .holdAssembly 2 2 1 1 1 1 10 = false ∧
     evaluateHardenedCoreAssemblyReady 8 true true true .none 3 2 1 2 1 1 10 = true) := by
  constructor
  · dsimp only [evaluateHardenedCoreAssemblyReady, isValidSovereignCoreCount]
    simp only [Bool.and_eq_true, decide_eq_true_eq, and_assoc]
  · decide

end AMB.SOL.RouteFaultsTopologyResonantCoreAssembly
