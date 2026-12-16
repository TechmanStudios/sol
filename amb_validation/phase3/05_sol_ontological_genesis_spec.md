# Stage 5.2: `SOL` Ontological Genesis & `sol-hippocampus` Integration Specification

**Target Modules Inspected:**
- [tools/sol-hippocampus/dream_cycle.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/dream_cycle.py) (`DreamCycle.run`, `_replay`, `_basin_signature`, `_consolidate_basins`)
- [tools/sol-hippocampus/meta_learner.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/meta_learner.py) (`MetaLearner`, `compute_insight_score`, `template_scores`)
- [solMath_v2.tex](file:///g:/docs/TechmanStudios/sol/solMath_v2.tex) (Incidence matrix $B$, graph Laplacian $L = B^\top W_e B$, cycle curl $C j^{(r)}$)
- [tools/sol-rsi/claim_compiler.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/claim_compiler.py), [tools/sol-rsi/agentic_inventor.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/agentic_inventor.py), and [tools/sol-core/sol_waveguide_compiler_pass_admission.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_compiler_pass_admission.py)

---

## 1. End-to-End `sol-hippocampus` Morphogenesis Architecture

In `SOL` today, `DreamCycle.run()` ([dream_cycle.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/dream_cycle.py#L252-L348)) replays compressed cortex protocols through `SOLEngine`, records `basin_signatures.json`, and reinforces or decays nodes in `memory_graph.json`, while `MetaLearner` ([meta_learner.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/meta_learner.py#L111-L218)) tracks EMA insight scores (`+1.0` when `proof_packet_promoted`, decaying toward `0.1` on `expected_redundant`).

Phase 3 turns the nightly `sol-hippocampus` dream cycle into the **Morphogenesis Engine** ($\Phi_{\text{invent}}$):

```mermaid
flowchart TD
    D1["DreamCycle.run() Replays Cortex Sessions (dream_cycle.py:290)"] --> D2["Collect Basin Signatures & MetaLearner EMA (meta_learner.py:176)"]
    D2 --> T["OntologicalTensionSensor.evaluate()"]
    T -- "Xi_t <= Xi_crit" --> N1["Normal Consolidation & Fixed-L_t Claim Compilation"]
    T -- "Xi_t > Xi_crit (Promotion Stall + High Friction)" --> M["SOLMorphogenesisDispatcher"]
    M --> F1["G_inv: Koopman Nullspace over SOLEngine Node/Edge Traces"]
    M --> F2["G_dual o G_adj: Complex/Spectral Carrier Extension for Level 8/11 Waveguides"]
    M --> F3["G_obs: Cycle-Curl 1-Cohomology H_1(Cj^(r)) on Routing Deadlocks"]
    F1 & F2 & F3 --> K["LeanKernelRanger (lake env lean AMB.Genesis Verification)"]
    K --> V["GenesisUtilityGate V(G) >= tau_genesis"]
    V --> P1["Admit ProofCarryingPassDescriptor -> sol_waveguide_compiler_pass_admission.py"]
    V --> P2["Install O(1) Pre-SETTLE Barrier / Quotient -> agentic_inventor.py"]
```

---

## 2. Live Ontological Tension Sensor in `sol-hippocampus`

Attach `OntologicalTensionSensor` at Step 5 of `DreamCycle.run()` ([dream_cycle.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/dream_cycle.py#L317-L347)), reading `MetaLearner` logs (`data/meta_learning_log.jsonl`) and active `agentic_inventor` / `claim_compiler` statistics:

```python
from dataclasses import dataclass
from typing import Dict, List, Literal

FunctorKind = Literal["G_quot", "G_adj_dual", "G_inv", "G_obs"]

@dataclass(frozen=True)
class SOLFrictionResidual:
    residual_id: str
    functor_hint: FunctorKind
    friction_mass: float                    # Weight in ||R_t||
    unexplained_claim_ids: List[str]        # Unresolved `[AUTO-Cnn]` claims in `claim_compiler.py`
    timed_out_tasks: List[str]              # `agentic_inventor.py` tasks exceeding `SETTLE` step budget
    trace_bundle_path: str                  # Path to `dream_sessions/DS-.../basin_signatures.json`

@dataclass(frozen=True)
class DreamTensionReport:
    dream_session_id: str
    residual_norm: float                    # ||R_t|| = fraction of timed-out / fragmented replay protocols
    max_fixed_ontology_utility: float       # EMA of recent fixed-L_t deductive utility gains U^+
    eps_floor: float                        # Default `0.05`
    xi_t: float                             # ||R_t|| / max(eps_floor, max_fixed_ontology_utility)
    xi_crit: float                          # Default `2.0`
    morphogenesis_triggered: bool
    dispatched_residuals: List[SOLFrictionResidual]
```

### Exact Trigger Mapping from `SOL` Telemetry
1. **$\|\mathcal{R}_t\|$ Computation:** Sum of (a) fraction of `agentic_inventor` synthesis trials failing mass/insulation/timeout budgets (`rho_reg < 14.0` or `SETTLE` exhaustion), plus (b) fraction of `DreamCycle._replay` runs exhibiting unstable/flickering `entropy_band` across `knob_values` (`is_stable == False` at [dream_cycle.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/dream_cycle.py#L407)), plus (c) fragmented `[AUTO-Cnn]` empirical claims (`DEAD_ZONE_LOCK` split across disjoint damping intervals in [claim_compiler.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/claim_compiler.py#L26)).
2. **$\sup \mathcal{U}^+(\mathcal{L}_t)$ Computation:** Maximum `AutopoieticUtilityReceipt.total_utility` promoted over the trailing $W_{\text{dream}} = 3$ dream cycles (cross-checked against `MetaLearner.template_scores()` decay toward `expected_redundant = 0.1`).

---

## 3. Domain-Specific Morphogenesis Solvers Over `SOL` Physics

### 3.1 $\mathcal{G}_{\text{inv}}$: Koopman & Nonlinear Conservation Discovery on `SOLEngine`
- **Target Friction:** Multi-register `agentic_inventor.py` synthesis timeouts (`full_adder`, `sr_latch`, Level 7–11 crossbars) exploring doomed `NUDGE` / `SETTLE` schedules.
- **Data Input:** Node-field snapshots $(\rho(t), \phi(t), \psi(t))$ from `engine.get_node_states()` ([dream_cycle.py](file:///g:/docs/TechmanStudios/sol/tools/sol-hippocampus/dream_cycle.py#L77)) and edge fluxes $j(t)$ governed by $\dot{\rho} + B^\top j = s_\rho$ ([solMath_v2.tex](file:///g:/docs/TechmanStudios/sol/solMath_v2.tex#L187)).
- **Algebraic Synthesis:** Constructs degree-$\le 2$ graph-invariant basis $\Psi(\rho, j) = [\sum_{v \in \mathcal{B}_k} \rho_v,\; \sum_v \rho_v^2,\; \rho^\top L \rho,\; \|C j\|_2^2]$ across basin partitions $\mathcal{B}_k$, computes exact rational RREF nullspace $\ker(\Delta_{M_t}\mathbf{\Psi})$ (or monotone Lyapunov cone $\Delta V \le 0$ under damping $\alpha > 0$), certifies step invariance in Lean 4 (`AMB.theorem5_ideal_barrier_transfer`), and compiles $O(1)$ pre-`SETTLE` pruning guards into `agentic_inventor.py`.

### 3.2 $\mathcal{G}_{\text{dual}} \circ \mathcal{G}_{\text{adj}}$: Complex Phasor & Spectral Graph Adjunction for Level 8 FDM / Level 11 PDM
- **Target Friction:** Level 8 (Frequency-Division Multiplexing) and Level 11 (Phase-Division Multiplexing, [README.md](file:///g:/docs/TechmanStudios/sol/README.md#L182-L185)) multi-carrier wave simulations requiring thousands of fine-$dt$ oscillatory `SETTLE` steps to track coupled $(\rho, j)$ phase evolution.
- **Algebraic Synthesis:** Applies Krylov minimal-polynomial discovery ($\mathcal{G}_{\text{adj}}$) to coupled oscillatory waveguide blocks $\begin{pmatrix} -\alpha I & -B^\top \\ W_e B c_{\text{press}} & -\alpha I \end{pmatrix}$, adjoining complex/phasor carrier ring $\mathbb{Q}[\xi]/\langle \xi^2 + 1 \rangle$ (or cyclotomic phase roots $\xi^m - 1 = 0$) and spectral Laplacian eigenmodes $L = B^\top W_e B$ ($\mathcal{G}_{\text{dual}}$).
- **Lean 4 Certification & Compilation:** Verified directly via `AMB.theorem5_conservative_ideal_transfer` and `AMB.gaussian_genesis_fast_forward_sound` (using Channel Ib interval enclosures for damped fixed-point decay), admitting a `ProofCarryingPassDescriptor` into [sol_waveguide_compiler_pass_admission.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_compiler_pass_admission.py) that jumps $N$-step carrier `SETTLE` intervals in $O(\log N)$ phasor multiplications.

### 3.3 $\mathcal{G}_{\text{obs}}$: Cycle-Curl 1-Cohomology ($C j^{(r)}$) for Multi-Lane Routing Deadlocks
- **Target Friction:** Multi-bus handshake and zero-bleed routing deadlocks (Levels 3–4 & 10–11) where every local 2-node gate constraint is satisfied while global phase-locking / potential assignment $j^{(c)} = -W_e B \phi$ fails.
- **Algebraic Synthesis:** Directly operationalizes Equation (22) of [solMath_v2.tex](file:///g:/docs/TechmanStudios/sol/solMath_v2.tex#L212-L215) ($\text{curl}_G(j) \equiv C j$ where $C$ is the fundamental spanning-tree cycle-edge incidence matrix spanning $\ker(B^\top)$!). Reifies non-zero cycle holonomy $H_1(G, \Delta\phi_{\text{target}}) = C \, \Delta\phi_{\text{target}} \neq 0$ as a first-class cohomological obstruction in $\Delta\mathcal{L}$, installing an $O(\lvert V \rvert + \lvert E \rvert)$ Channel IV reflective topology checker before waveguide layout compilation.

---

## 4. Concrete `SOLGenesisCapsulePayload` Schema (Ready for Phase 2 Implementation)

```python
from dataclasses import dataclass
from typing import Dict, List, Tuple

@dataclass(frozen=True)
class SOLGenesisCapsulePayload:
    """Serialized to `solKnowledge/proof_packets/genesis/GC-<timestamp>-<functor>.json`."""
    capsule_id: str
    dream_session_id: str
    functor: FunctorKind
    xi_before: float
    lean_module_path: str                   # e.g., "SOL/Genesis/PhasorPDM.lean"
    lean_type_decl_name: str                # e.g., "SOL.PhasorExt"
    lean_inhabitation_thm: str              # Verified `pi_inhabit`
    lean_retraction_or_congruence_thm: str  # Verified `FaithfulRetraction` or `quotient_congruence_iter_sound`
    lean_bridge_theorems: Tuple[str, ...]   # Verified `Theta_bridge`
    kernel_axioms_footprint: Tuple[str, ...]  # Audited subset of `("propext", "Classical.choice", "Quot.sound")`
    definitional_bits: int                  # `l_def(Delta_L) > 0`
    genesis_utility_v: float                # Must satisfy `V >= tau_genesis > 0`
    compiled_pass_entrypoints: Dict[str, str]  # Maps target (`waveguide_pass` | `inventor_guard`) -> Python symbol
```
