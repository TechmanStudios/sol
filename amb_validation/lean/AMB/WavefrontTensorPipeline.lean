/-
  AMB/WavefrontTensorPipeline.lean
  ================================
  Machine-checked Lean 4.36.0 foundations for Sovereign Levels 21, 22, 23, and 24
  Vectorized Wavefront PML, Multi-Core Tensor Flow, 8-Stage Pipeline DAG &
  Causal Lock-Free Optimization over the Omega (ω) CSM Architecture:
    1. Level 21 — Graph-Laplacian Internal Spring Force Conservation (∑_i F_i = 0),
       Discrete Hamiltonian Non-Negativity & Parabolic PML Energy Contraction,
       and CFL Courant Step-Size Violation Energy Blowup Refutation,
    2. Level 22 — Contiguous Remainder-Balanced Multi-Core Tensor Sharding
       (`start(i) = i * (N / M) + min(i, N % M)`: 100% Element Coverage & ≤ 1-Element
       Core Imbalance), Multi-Core Map/Sum Homomorphism, and Naive Floor-Sharding
       Tail-Drop Refutation,
    3. Level 23 — 8-Stage Pipeline DAG Topological Acyclicity & Causal Finish-Before-Start
       Scheduling, plus Cross-Core Shadow Commit Consensus-Barrier Factorization,
    4. Level 24 — Causal Lock-Free Bypass Eligibility & Exclusive Lock-Boundary
       Irreducibility, plus Premature RAW Bypass Stale-Read Refutation Witness.

  Zero `sorry`s, zero custom axioms.
-/

import AMB.ShardedTransactionalGC

namespace AMB.SOL.WavefrontTensorPipeline

/-! ## 1. Level 21: Graph-Laplacian Force Conservation, PML Contraction & CFL Stability -/

/-- Directed spring-conductance edge in a CSR wavefront manifold lattice. -/
structure WavefrontEdge where
  src         : Nat
  dst         : Nat
  conductance : Int
  deriving Repr, DecidableEq

/-- Sum an integer nodal field across nodes `0, 1, ..., n - 1`. -/
def sumNodes : Nat → (Nat → Int) → Int
  | 0,     _ => 0
  | n + 1, f => sumNodes n f + f n

theorem sumNodes_add (n : Nat) (f g : Nat → Int) :
    sumNodes n (fun k => f k + g k) = sumNodes n f + sumNodes n g := by
  induction n with
  | zero =>
    simp [sumNodes]
  | succ m ih =>
    dsimp only [sumNodes]
    rw [ih]
    omega

theorem sumNodes_zero_of_ge (n idx : Nat) (val : Int) (h_ge : n ≤ idx) :
    sumNodes n (fun k => if k = idx then val else 0) = 0 := by
  induction n with
  | zero =>
    rfl
  | succ m ih =>
    have h_m_le : m ≤ idx := by omega
    have h_ne : m ≠ idx := by omega
    dsimp only [sumNodes]
    rw [ih h_m_le]
    simp [h_ne]

theorem sumNodes_delta (n idx : Nat) (val : Int) (h_lt : idx < n) :
    sumNodes n (fun k => if k = idx then val else 0) = val := by
  induction n with
  | zero =>
    omega
  | succ m ih =>
    dsimp only [sumNodes]
    by_cases h_eq : m = idx
    · subst h_eq
      rw [sumNodes_zero_of_ge m m val (Nat.le_refl m)]
      simp
    · have h_lt_m : idx < m := by omega
      rw [ih h_lt_m]
      simp [h_eq]

/-- Force contribution of a single edge `e` on `node`, matching `sol_wavefront_propagator.py`. -/
def edgeForceOnNode (u : Nat → Int) (e : WavefrontEdge) (node : Nat) : Int :=
  (if node = e.src then e.conductance * (u e.dst - u e.src) else 0) +
  (if node = e.dst then -(e.conductance * (u e.dst - u e.src)) else 0)

/-- Total accumulated internal Laplacian force on `node` over all manifold edges. -/
def nodalLaplacianForce (u : Nat → Int) : List WavefrontEdge → Nat → Int
  | [],      _    => 0
  | e :: es, node => edgeForceOnNode u e node + nodalLaplacianForce u es node

/-- Every edge has both endpoints strictly inside the `n`-node manifold `[0, n)`. -/
def EdgesBounded (n : Nat) : List WavefrontEdge → Prop
  | []      => True
  | e :: es => (e.src < n ∧ e.dst < n) ∧ EdgesBounded n es

/-- **Level 21 Theorem A (Graph-Laplacian Internal Force Conservation):**
    Across any `n`-node CSR wavefront lattice, internal edge coupling forces
    `+C * (u_dst - u_src)` on `src` and `-C * (u_dst - u_src)` on `dst`
    conserve total momentum identically (`∑_{k=0}^{n-1} F_k(u) = 0`). -/
theorem sol_omega_laplacian_internal_force_sum_zero
    (n : Nat) (u : Nat → Int) (edges : List WavefrontEdge)
    (h_bnd : EdgesBounded n edges) :
    sumNodes n (nodalLaplacianForce u edges) = 0 := by
  induction edges with
  | nil =>
    have h_zero : ∀ m, sumNodes m (fun _ => (0 : Int)) = 0 := by
      intro m
      induction m with
      | zero => rfl
      | succ k ihk =>
        dsimp only [sumNodes]
        rw [ihk]
        omega
    exact h_zero n
  | cons e es ih =>
    rcases h_bnd with ⟨⟨h_src, h_dst⟩, h_rest⟩
    have h_split :
        sumNodes n (nodalLaplacianForce u (e :: es)) =
          sumNodes n (edgeForceOnNode u e) + sumNodes n (nodalLaplacianForce u es) := by
      exact sumNodes_add n (edgeForceOnNode u e) (nodalLaplacianForce u es)
    rw [h_split, ih h_rest]
    have h_edge_split :
        sumNodes n (edgeForceOnNode u e) =
          sumNodes n (fun k => if k = e.src then e.conductance * (u e.dst - u e.src) else 0) +
          sumNodes n (fun k => if k = e.dst then -(e.conductance * (u e.dst - u e.src)) else 0) := by
      exact sumNodes_add n
        (fun k => if k = e.src then e.conductance * (u e.dst - u e.src) else 0)
        (fun k => if k = e.dst then -(e.conductance * (u e.dst - u e.src)) else 0)
    rw [h_edge_split,
        sumNodes_delta n e.src (e.conductance * (u e.dst - u e.src)) h_src,
        sumNodes_delta n e.dst (-(e.conductance * (u e.dst - u e.src))) h_dst]
    omega

/-- Scaled discrete kinetic energy `∑_i m_i * ((scale - γ_i) * |v_i|)^2` under PML profile `γ`. -/
def pmlScaledKineticEnergy (scale : Nat) : List Nat → List Nat → List Int → Nat
  | m :: ms, g :: gs, v :: vs =>
      let dv := (scale - g) * v.natAbs
      m * (dv * dv) + pmlScaledKineticEnergy scale ms gs vs
  | _,       _,       _       => 0

/-- Undamped scaled discrete kinetic energy (`γ_i = 0` for all nodes). -/
def undampedScaledKineticEnergy (scale : Nat) : List Nat → List Int → Nat
  | m :: ms, v :: vs =>
      let sv := scale * v.natAbs
      m * (sv * sv) + undampedScaledKineticEnergy scale ms vs
  | _,       _       => 0

/-- Discrete potential spring energy `∑_e c_e * |u_dst - u_src|^2` (with `c_e ≥ 0`). -/
def potentialSpringEnergy (u : Nat → Int) : List (Nat × Nat × Nat) → Nat
  | []                    => 0
  | (src, dst, c) :: rest =>
      let du := (u dst - u src).natAbs
      c * (du * du) + potentialSpringEnergy u rest

/-- **Level 21 Theorem B (Parabolic PML Wavefront Energy Contraction):**
    For any non-negative nodal masses, non-negative spring conductances, fixed-point scale `S`,
    and parabolic PML damping profile `γ_i` (`0 ≤ γ_i ≤ S` via truncated `S - γ_i ≤ S`),
    total PML-damped wavefront Hamiltonian energy (`Kinetic_PML + Potential`) is non-negative
    and never exceeds the undamped wavefront Hamiltonian (`E_PML ≤ E_undamped`). -/
theorem sol_omega_wavefront_pml_energy_contraction
    (scale : Nat) (masses gammas : List Nat) (velocities : List Int)
    (u : Nat → Int) (springs : List (Nat × Nat × Nat))
    (h_len : gammas.length = masses.length) :
    pmlScaledKineticEnergy scale masses gammas velocities + potentialSpringEnergy u springs ≤
      undampedScaledKineticEnergy scale masses velocities + potentialSpringEnergy u springs := by
  have h_kin :
      pmlScaledKineticEnergy scale masses gammas velocities ≤
        undampedScaledKineticEnergy scale masses velocities := by
    induction masses generalizing gammas velocities with
    | nil =>
      cases gammas <;> cases velocities <;> simp [pmlScaledKineticEnergy, undampedScaledKineticEnergy]
    | cons m ms ih =>
      cases gammas with
      | nil =>
        simp at h_len
      | cons g gs =>
        cases velocities with
        | nil =>
          simp [pmlScaledKineticEnergy, undampedScaledKineticEnergy]
        | cons v vs =>
          simp only [List.length_cons, Nat.add_right_cancel_iff] at h_len
          dsimp only [pmlScaledKineticEnergy, undampedScaledKineticEnergy]
          have h_sub : scale - g ≤ scale := Nat.sub_le scale g
          have h_dv : (scale - g) * v.natAbs ≤ scale * v.natAbs :=
            Nat.mul_le_mul_right v.natAbs h_sub
          have h_sq :
              ((scale - g) * v.natAbs) * ((scale - g) * v.natAbs) ≤
                (scale * v.natAbs) * (scale * v.natAbs) :=
            Nat.mul_le_mul h_dv h_dv
          have h_term :
              m * (((scale - g) * v.natAbs) * ((scale - g) * v.natAbs)) ≤
                m * ((scale * v.natAbs) * (scale * v.natAbs)) :=
            Nat.mul_le_mul_left m h_sq
          have h_tail := ih gs vs h_len
          omega
  omega

/-- Semi-implicit Euler 2-node coupled spring step (`m = 1, C = 1, c = 1, γ = 0`) with step `dt`. -/
def twoNodeWaveStep (dt : Int) (st : Int × Int × Int × Int) : Int × Int × Int × Int :=
  let (u0, u1, v0, v1) := st
  let acc0 := u1 - u0
  let acc1 := -(u1 - u0)
  let v0'  := v0 + acc0 * dt
  let v1'  := v1 + acc1 * dt
  let u0'  := u0 + v0' * dt
  let u1'  := u1 + v1' * dt
  (u0', u1', v0', v1')

/-- Twice mechanical energy `2 * E = v0^2 + v1^2 + (u1 - u0)^2` of the 2-node spring. -/
def twoNodeDoubleEnergy (st : Int × Int × Int × Int) : Int :=
  let (u0, u1, v0, v1) := st
  v0 * v0 + v1 * v1 + (u1 - u0) * (u1 - u0)

/-- **Level 21 Lakatosian Refutation (CFL Courant Violation Energy Blowup):**
    On the 2-node unit spring (`ω_max = √2`, CFL bound `dt ≤ √2`), CFL-safe `dt = 1`
    returns exactly to initial energy `2E = 1` after 2 steps, whereas CFL-violating
    `dt = 2 > √2` explodes mechanical energy `1 → 57 → 1969`! -/
theorem sol_omega_cfl_courant_violation_energy_blowup_witness :
    let init : Int × Int × Int × Int := (0, 1, 0, 0)
    twoNodeDoubleEnergy init = 1 ∧
    twoNodeDoubleEnergy (twoNodeWaveStep 1 (twoNodeWaveStep 1 init)) = 1 ∧
    twoNodeDoubleEnergy (twoNodeWaveStep 2 init) = 57 ∧
    twoNodeDoubleEnergy (twoNodeWaveStep 2 (twoNodeWaveStep 2 init)) = 1969 := by
  decide

/-! ## 2. Level 22: Remainder-Balanced Tensor Sharding & Map/Reduce Homomorphism -/

/-- Exact contiguous shard start offset from `sol_tensor_flow.py:plan_tensor_layout`:
    `start(i) = i * (n / m) + min(i, n % m)`. -/
def shardStart (i n m : Nat) : Nat :=
  i * (n / m) + Nat.min i (n % m)

/-- Element count assigned to core `i` out of `m` cores for flat tensor size `n`. -/
def shardLen (i n m : Nat) : Nat :=
  shardStart (i + 1) n m - shardStart i n m

/-- **Level 22 Theorem A (Contiguous Remainder-Balanced Multi-Core Tensor Sharding):**
    For every flat tensor element count `n` and core count `m > 0`:
    1. Core `0` starts at index `0`,
    2. Core `m - 1` ends at `shardStart m n m = n` (100% tensor coverage, zero dropped elements),
    3. Every shard boundary `i < m` is monotonically contiguous (`shardStart i ≤ shardStart (i+1)`),
    4. Every core shard length lies in `[n / m, n / m + 1]` (≤ 1-element imbalance across cores). -/
theorem sol_omega_tensor_shard_contiguous_complete_and_balanced
    (n m : Nat) (h_m : 0 < m) :
    shardStart 0 n m = 0 ∧
    shardStart m n m = n ∧
    (∀ i, i < m →
      shardStart i n m ≤ shardStart (i + 1) n m ∧
      n / m ≤ shardLen i n m ∧
      shardLen i n m ≤ n / m + 1) := by
  refine ⟨?_, ?_, ?_⟩
  · simp [shardStart]
  · dsimp only [shardStart]
    have h_mod_lt : n % m < m := Nat.mod_lt n h_m
    have h_min : Nat.min m (n % m) = n % m :=
      Nat.min_eq_right (Nat.le_of_lt h_mod_lt)
    rw [h_min]
    exact Nat.div_add_mod n m
  · intro i _h_i
    dsimp only [shardLen, shardStart]
    have h_mul : (i + 1) * (n / m) = i * (n / m) + n / m := Nat.succ_mul i (n / m)
    rw [h_mul]
    generalize n / m = q
    generalize n % m = r
    by_cases h_lt : i < r
    · have h_min1 : Nat.min i r = i := Nat.min_eq_left (Nat.le_of_lt h_lt)
      have h_min2 : Nat.min (i + 1) r = i + 1 := Nat.min_eq_left h_lt
      rw [h_min1, h_min2]
      omega
    · have h_r_le_i : r ≤ i := Nat.le_of_not_lt h_lt
      have h_min1 : Nat.min i r = r := Nat.min_eq_right h_r_le_i
      have h_min2 : Nat.min (i + 1) r = r := Nat.min_eq_right (Nat.le_succ_of_le h_r_le_i)
      rw [h_min1, h_min2]
      omega

/-- Naive floor-division shard start `i * (n / m)` without remainder distribution. -/
def naiveFloorShardStart (i n m : Nat) : Nat :=
  i * (n / m)

/-- **Level 22 Lakatosian Refutation (Naive Floor Sharding Drops Tail Elements):**
    For a 10-element tensor across 4 sequencer cores (`n = 10, m = 4`), naive floor sharding
    terminates at index `8 < 10` (silently dropping 2 tail elements), whereas remainder-balanced
    sharding covers `[0, 3), [3, 6), [6, 8), [8, 10)` completely (`shardStart 4 10 4 = 10`). -/
theorem sol_omega_naive_floor_sharding_drops_tail_witness :
    naiveFloorShardStart 4 10 4 = 8 ∧
    naiveFloorShardStart 4 10 4 < 10 ∧
    shardStart 4 10 4 = 10 := by
  decide

/-- Flatten a multi-core list of tensor chunks into a flat 1D buffer. -/
def flattenShards {α : Type} : List (List α) → List α
  | []        => []
  | s :: rest => s ++ flattenShards rest

/-- Sum an integer tensor slice (`TENSOR_REDUCE_SUM`). -/
def tensorSum : List Int → Int
  | []      => 0
  | x :: xs => x + tensorSum xs

theorem tensorSum_append (xs ys : List Int) :
    tensorSum (xs ++ ys) = tensorSum xs + tensorSum ys := by
  induction xs with
  | nil =>
    simp [tensorSum]
  | cons x rest ih =>
    dsimp only [List.cons_append, tensorSum]
    rw [ih]
    omega

/-- Pointwise binary tensor op (`TENSOR_ADD` / `TENSOR_XOR`). -/
def zipTensorOp {α : Type} (op : α → α → α) : List α → List α → List α
  | x :: xs, y :: ys => op x y :: zipTensorOp op xs ys
  | _,       _       => []

/-- Per-core sharded binary tensor execution followed by output shard collection. -/
def zipShardsOp {α : Type} (op : α → α → α) : List (List α) → List (List α) → List (List α)
  | sa :: sas, sb :: sbs => zipTensorOp op sa sb :: zipShardsOp op sas sbs
  | _,         _         => []

/-- Pairwise equal shard lengths across two multi-core sharded tensors. -/
def AlignedShards {α : Type} : List (List α) → List (List α) → Prop
  | [],        []        => True
  | sa :: sas, sb :: sbs => sa.length = sb.length ∧ AlignedShards sas sbs
  | _,         _         => False

theorem zipTensorOp_append {α : Type} (op : α → α → α)
    (a1 a2 b1 b2 : List α) (h_len : a1.length = b1.length) :
    zipTensorOp op (a1 ++ a2) (b1 ++ b2) =
      zipTensorOp op a1 b1 ++ zipTensorOp op a2 b2 := by
  induction a1 generalizing b1 with
  | nil =>
    cases b1 with
    | nil => rfl
    | cons _ _ => simp at h_len
  | cons x xs ih =>
    cases b1 with
    | nil => simp at h_len
    | cons y ys =>
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h_len
      dsimp only [List.cons_append, zipTensorOp]
      rw [ih ys h_len]

/-- **Level 22 Theorem B (Multi-Core Sharded Tensor Map & Geodesic Sum Homomorphism):**
    1. Executing any pointwise binary tensor operator (`TENSOR_ADD`, `TENSOR_XOR`, etc.)
       independently across aligned core shards and concatenating matches flat execution,
    2. Summing per-core `TENSOR_REDUCE_SUM` partials matches flat full-tensor reduction. -/
theorem sol_omega_tensor_chunked_map_and_sum_homomorphism
    (op : Int → Int → Int) (shardsA shardsB : List (List Int))
    (h_align : AlignedShards shardsA shardsB) :
    flattenShards (zipShardsOp op shardsA shardsB) =
      zipTensorOp op (flattenShards shardsA) (flattenShards shardsB) ∧
    tensorSum (shardsA.map tensorSum) = tensorSum (flattenShards shardsA) := by
  refine ⟨?_, ?_⟩
  · induction shardsA generalizing shardsB with
    | nil =>
      cases shardsB with
      | nil => rfl
      | cons _ _ => simp [AlignedShards] at h_align
    | cons sa sas ih =>
      cases shardsB with
      | nil => simp [AlignedShards] at h_align
      | cons sb sbs =>
        rcases h_align with ⟨h_head, h_tail⟩
        dsimp only [zipShardsOp, flattenShards]
        rw [ih sbs h_tail, zipTensorOp_append op sa (flattenShards sas) sb (flattenShards sbs) h_head]
  · clear h_align shardsB
    induction shardsA with
    | nil =>
      rfl
    | cons sa sas ih =>
      dsimp only [List.map, tensorSum, flattenShards]
      rw [tensorSum_append sa (flattenShards sas), ih]

/-! ## 3. Level 23: 8-Stage Pipeline DAG Topological Causality & Cross-Core Commit Consensus -/

/-- Non-empty directed dependency chain `u → ... → w` in a pipeline schedule. -/
inductive ValidDepChain (deps : List (Nat × Nat)) : Nat → List Nat → Nat → Prop where
  | single (u w : Nat) (h_mem : (u, w) ∈ deps) :
      ValidDepChain deps u [] w
  | step (u v w : Nat) (mid : List Nat)
      (h_head : (u, v) ∈ deps) (h_tail : ValidDepChain deps v mid w) :
      ValidDepChain deps u (v :: mid) w

/-- Every dependency `(u, v) ∈ deps` respects strict topological rank and causal finish-before-start. -/
def ScheduleRespectsDAG
    (deps : List (Nat × Nat)) (rank startTime finishTime : Nat → Nat) : Prop :=
  (∀ t, startTime t ≤ finishTime t) ∧
  (∀ u v, (u, v) ∈ deps → rank u < rank v ∧ finishTime u ≤ startTime v)

theorem dep_chain_rank_and_time_order
    (deps : List (Nat × Nat)) (rank startTime finishTime : Nat → Nat)
    (h_sched : ScheduleRespectsDAG deps rank startTime finishTime)
    {u w : Nat} {mid : List Nat}
    (h_chain : ValidDepChain deps u mid w) :
    rank u < rank w ∧ finishTime u ≤ startTime w := by
  rcases h_sched with ⟨h_dur, h_edge⟩
  induction h_chain with
  | single a b h_mem =>
    exact h_edge a b h_mem
  | step a b c rest h_ab _h_bc ih =>
    have ⟨h_r1, h_t1⟩ := h_edge a b h_ab
    have ⟨h_r2, h_t2⟩ := ih
    have h_b_dur := h_dur b
    refine ⟨?_, ?_⟩ <;> omega

/-- **Level 23 Theorem A (Pipeline DAG Acyclicity & Causal Finish-Before-Start):**
    Whenever a multi-core pipeline schedule assigns strict topological rank `rank u < rank v`
    and `finishTime u ≤ startTime v` across every dependency edge `(u, v)`, every transitive
    dependency chain preserves `finishTime u ≤ startTime w` and no dependency cycle can exist. -/
theorem sol_omega_pipeline_dag_topological_no_cycle
    (deps : List (Nat × Nat)) (rank startTime finishTime : Nat → Nat)
    (h_sched : ScheduleRespectsDAG deps rank startTime finishTime) :
    (∀ u mid w, ValidDepChain deps u mid w → finishTime u ≤ startTime w) ∧
    (∀ u mid, ¬ ValidDepChain deps u mid u) := by
  refine ⟨?_, ?_⟩
  · intro u mid w h_chain
    exact (dep_chain_rank_and_time_order deps rank startTime finishTime h_sched h_chain).2
  · intro u mid h_cycle
    have h_lt := (dep_chain_rank_and_time_order deps rank startTime finishTime h_sched h_cycle).1
    omega

/-- Summary of an execution feeder path reaching `commit_shadow`:
    `(execCoreId, factoredThroughConsensus)`. -/
structure CommitFeederPath where
  execCoreId               : Nat
  factoredThroughConsensus : Bool
  deriving Repr, DecidableEq

/-- True iff the list of feeder paths originates from at least two distinct execution cores. -/
def spansMultipleCores : List CommitFeederPath → Bool
  | []      => false
  | p :: ps => ps.any (fun q => decide (q.execCoreId ≠ p.execCoreId)) || spansMultipleCores ps

/-- Cross-core `commit_shadow` safety gate closing the stubbed check in `sol_multicore_pipeline.py`:
    whenever feeder tasks span ≥ 2 distinct cores, every feeder path into `commit_shadow`
    must factor through a `consensus` stage barrier. -/
def verifyCrossCoreCommitConsensus (feeders : List CommitFeederPath) : Bool :=
  !spansMultipleCores feeders || feeders.all CommitFeederPath.factoredThroughConsensus

/-- **Level 23 Theorem B & Refutation (Cross-Core Commit Consensus Factorization):**
    1. A multi-core pipeline whose 4-core execution branches factor through `consensus`
       passes `verifyCrossCoreCommitConsensus = true`,
    2. A 2-core pipeline wiring `core_0` and `core_1` directly into `commit_shadow` without
       a `consensus` barrier spans multiple cores yet is rejected (`false`). -/
theorem sol_omega_cross_core_commit_requires_consensus_witness :
    let valid4Core : List CommitFeederPath :=
      [⟨0, true⟩, ⟨1, true⟩, ⟨2, true⟩, ⟨3, true⟩]
    let unguarded2Core : List CommitFeederPath :=
      [⟨0, false⟩, ⟨1, false⟩]
    spansMultipleCores valid4Core = true ∧
    verifyCrossCoreCommitConsensus valid4Core = true ∧
    spansMultipleCores unguarded2Core = true ∧
    verifyCrossCoreCommitConsensus unguarded2Core = false := by
  decide

/-! ## 4. Level 24: Causal Lock-Free Bypass Safety & Exclusive Lock-Boundary Preservation -/

/-- Cross-core shard lock boundary mode from `sol_shard_lock_scheduler.py`. -/
inductive LockBoundaryMode where
  | shared
  | exclusive
  deriving Repr, DecidableEq

/-- Only `shared` read-only cross-core lock boundaries are reducible; `exclusive` boundaries are not. -/
def isLockBoundaryReducible : LockBoundaryMode → Bool
  | .shared    => true
  | .exclusive => false

/-- Candidate dependency `(u → v)` evaluated for Level 24 lock-free bypass & lock reduction. -/
structure CausalBypassCandidate where
  isConsensusStage    : Bool
  hasWAWHazard        : Bool
  hasUnresolvedTxLock : Bool
  hasRAWOverlap       : Bool
  producerFinish      : Nat
  consumerStart       : Nat
  lockBoundary        : Option LockBoundaryMode
  deriving Repr, DecidableEq

/-- Hardened Level 24 causal lock-free bypass predicate:
    forbids bypassing `consensus` barriers, `WAW` hazards, unresolved TX locks,
    `exclusive` lock boundaries, or `RAW` edges where `producerFinish > consumerStart`. -/
def validateCausalBypass (c : CausalBypassCandidate) : Bool :=
  !c.isConsensusStage &&
  !c.hasWAWHazard &&
  !c.hasUnresolvedTxLock &&
  (!c.hasRAWOverlap || decide (c.producerFinish ≤ c.consumerStart)) &&
  (match c.lockBoundary with
   | none   => true
   | some m => isLockBoundaryReducible m)

/-- **Level 24 Theorem (Causal Lock-Free Bypass & Exclusive Lock-Boundary Invariance):**
    Any candidate dependency accepted by `validateCausalBypass` is guaranteed:
    1. Not to bypass a `consensus` checkpoint,
    2. Not to reorder a `WAW` write hazard or unresolved transaction lock,
    3. To satisfy `producerFinish ≤ consumerStart` whenever `hasRAWOverlap = true`, and
    4. Never to weaken an `exclusive` cross-core lock boundary. -/
theorem sol_omega_lockfree_bypass_and_lock_boundary_safety
    (c : CausalBypassCandidate)
    (h_ok : validateCausalBypass c = true) :
    c.isConsensusStage = false ∧
    c.hasWAWHazard = false ∧
    c.hasUnresolvedTxLock = false ∧
    (c.hasRAWOverlap = true → c.producerFinish ≤ c.consumerStart) ∧
    c.lockBoundary ≠ some .exclusive := by
  dsimp only [validateCausalBypass] at h_ok
  cases h_con : c.isConsensusStage <;>
  cases h_waw : c.hasWAWHazard <;>
  cases h_tx  : c.hasUnresolvedTxLock <;>
  cases h_raw : c.hasRAWOverlap <;>
  cases h_lb  : c.lockBoundary with
  | none =>
    simp [h_con, h_waw, h_tx, h_raw, h_lb] at h_ok ⊢
    try exact h_ok
  | some mode =>
    cases mode <;>
    simp [h_con, h_waw, h_tx, h_raw, h_lb, isLockBoundaryReducible] at h_ok ⊢
    try exact h_ok

/-- Naive bypass check that omits the causal `producerFinish ≤ consumerStart` timing guard on RAW edges. -/
def naiveUncausalRAWBypass (c : CausalBypassCandidate) : Bool :=
  !c.isConsensusStage && !c.hasWAWHazard && !c.hasUnresolvedTxLock

/-- Value observed by consumer on `core_1` reading a register initialized to `initVal`
    and written with `producedVal` at `producerFinish` on `core_0`. -/
def observeRegisterAtConsumer
    (initVal producedVal : Int) (producerFinish consumerStart : Nat) : Int :=
  if producerFinish ≤ consumerStart then producedVal else initVal

/-- **Level 24 Lakatosian Refutation (Premature RAW Bypass Stale-Read Witness):**
    When producer on congested `core_0` finishes at `t = 3` (writing `42` over `0`) and
    consumer on idle `core_1` starts at `t = 0` once the `(prod → cons)` edge is deleted:
    - `naiveUncausalRAWBypass` erroneously approves the bypass (`true`), causing consumer
      to read stale `0 ≠ 42`,
    - `validateCausalBypass` rejects the premature bypass (`false`), preserving `consumerStart = 3`
      and delivering the exact value `42`. -/
theorem sol_omega_premature_raw_bypass_stale_read_witness :
    let premature : CausalBypassCandidate :=
      { isConsensusStage    := false
        hasWAWHazard        := false
        hasUnresolvedTxLock := false
        hasRAWOverlap       := true
        producerFinish      := 3
        consumerStart       := 0
        lockBoundary        := some .shared }
    let causalPreserved : CausalBypassCandidate :=
      { premature with consumerStart := 3 }
    naiveUncausalRAWBypass premature = true ∧
    observeRegisterAtConsumer 0 42 premature.producerFinish premature.consumerStart = 0 ∧
    validateCausalBypass premature = false ∧
    validateCausalBypass causalPreserved = true ∧
    observeRegisterAtConsumer 0 42 causalPreserved.producerFinish causalPreserved.consumerStart = 42 := by
  decide

end AMB.SOL.WavefrontTensorPipeline
