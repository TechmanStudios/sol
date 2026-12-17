# 07 — SOL-AMB Frontier Discovery Lab: Live `Carbon` vs. `Neon` Lakatosian Duels, Falsified `LEDGER.md` Claims, Open Questions `Q13`–`Q15` & 4-Variable Confluent Supercompilation

**Date:** 2026-12-16  
**Author / Decision Owner:** Bryan  
**Live Models:** `gemini-4-carbon` (Proposer / Formal Prover) vs. `gemini-4-neon` (Lakatosian Red-Team Falsifier) via `SolLLM` (`Ultra` tier, `\$25.00`/day safety cap)  
**Formal Verification Kernel (`K_0`):** Lean `4.36.0` (`LeanKernelRanger` + 5-Layer `FreeFormLeanVerifier` Non-Vacuity Witness Enforcement, `lake build AMB.AxiomAudit` — `45/45` jobs, `0` `sorry`, `0` custom axioms, `0` `Classical.choice`)  
**Discovery Artifacts:** `data/rsi/amb_frontier_discoveries.json`, `amb_validation/lean/AMB/SOLFrontierDiscoveries.lean`

---

## 1. Executive Summary

Following the `v0.51.0-live-gemini4-amb-hydrated` milestone (which proved and hydrated 24 architectural theorems across the `Level 10 -> 50` Sovereign Ladder), the **SOL-AMB Frontier Discovery Lab** (`tools/sol-amb/sol_amb/frontier_discovery_lab.py`) removed all pre-supplied `law_family` templates and Lean proof hints. Instead, `gemini-4-carbon` received only raw `SOLEngine` telemetry and equation-of-motion excerpts, while `gemini-4-neon` acted as an active Lakatosian Monster-Barring Red-Team Falsifier generating adversarial `SOLEngine` parameter probes and nested AST fuzz expressions.

Every free-form Lean 4.36.0 conjecture had to clear a **5-layer `K_0` anti-trivialization and non-vacuity gate**:
1. Zero `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `@[extern]`, or `@[implemented_by]`.
2. Mandatory domain `def` modeling the physical or algebraic mechanism and referenced in the theorem signature.
3. Non-trivial universal theorem conclusion (forbidding `True` or syntactic reflexivity `X = X`).
4. Mandatory **existential non-vacuity witness theorem** (`theorem <name>_witness : ∃ ..., ...`) machine-checked in Lean 4.36.0 so vacuous hypotheses (`False → P`) are mathematically impossible.
5. `lake env lean` typechecking and `#print axioms` verification (`axioms ⊆ {propext, Classical.choice, Quot.sound}`).

### Run Headline Metrics

| Metric | Value |
| :--- | :--- |
| **Frontier Challenges Solved** | **`5 / 5` (`100%`)** |
| **New Lean 4.36.0 Theorems Archived** | **`12`** (`4` physics laws + `4` existential non-vacuity witnesses + `4` supercompiler laws) |
| **Custom Axioms / `sorryAx` / `Classical.choice`** | **`0` / `0` / `0`** (`8/12` pure zero-axiom; `4/12` `[propext, Quot.sound]` only) |
| **`lake build AMB.AxiomAudit` Build Jobs** | **`45 / 45` passed (`0` warnings, `0` errors)** |
| **Live Gemini 4 API Calls** | **`24`** (`12` `gemini-4-carbon` + `12` `gemini-4-neon`) |
| **Token Volume** | `39,935` input + `21,220` output = `61,155` tokens |
| **Total Live API Cost** | **`\$0.1072`** (`0.43%` of `\$25.00` daily cap) |
| **Sacred File Hashes (`sol_engine.py`, `default_graph.json`, `SOL_WAVEGUIDE_*.json`)** | **`100%` intact pre- and post-run** |

---

## 2. Arena A — Anomaly Hunting & Falsifying Historical `LEDGER.md` Claims

### 2.1 Challenge A1: Falsification & Exact Replacement of Claim `C105` (Three-Regime Epsilon-Jeans Phase Wall)

- **Historical Claim Falsified (`LEDGER.md` / `jeans_telekinetic.md` `C105`):** Claimed $J(\rho) = \frac{\rho}{c_{\text{press}}\ln(1 + \rho/m) + 10^{-6}}$ *"converges to $1/c_{\text{press}} = 10$ for any nonzero $\rho$"*.
- **Empirical Falsification on Live `SOLEngine` (`m = 1.0, c_press = 0.1, Jcrit = 18.0`):**
  - At micro-density $\rho = 10^{-8}$: $\epsilon = 10^{-6}$ dominates the denominator, collapsing $J(10^{-8}) = 0.00999 \to 0$ (not $10$!).
  - At intermediate density $\rho \in [10^{-3}, 0.1]$: $J(\rho)$ visits a transient quasi-linear plateau near $m / c_{\text{press}} = 10$.
  - At high density $\rho = 5000$: logarithmic concavity $\ln(1 + \rho/m) \ll \rho/m$ drives $J(5000) = 5870.334 \to +\infty$, crossing $J_{\text{crit}} = 18.0$ and igniting `isStellar = True`.
- **Lakatosian Duel & Lean 4.36.0 Self-Repair (`2` Rounds):**
  - `gemini-4-neon` attacked `gemini-4-carbon`'s closed-form ignition law across 8 adversarial hairline probes (float64 cancellation at $\rho/m \ll 1$, $\rho = 0$ singularity, sub-unit $m = 0.5$ at $\rho = 5 \times 10^4$, and exact $\ln(2)$ threshold hairlines). `Carbon`'s formula achieved **`16/16` (`100%`)** exact matches on Round 1.
  - On Round 1, Lean 4.36.0 flagged deprecated `Nat.div_eq` / `if_pos` names in `Carbon`'s custom Euclidean division lemmas; on Round 2, `Carbon` repaired both lemmas using `Nat.div_eq_ite` + `split`, verifying `AMB.Frontier.JeansPhaseWall.jeans_phase_wall_bifurcation` and `jeans_phase_wall_witness` in **`0.43s`**.

### 2.2 Challenge A2: Breaking the `d ≈ 83.33` Universal Extinction Wall (`C2` / `C3` / `C130`)

- **Historical Claim Transcended (`LEDGER.md` `C2`, `C3`, `C130`):** Claimed $d \approx 83.33$ ($1 / 0.012$) is a universal single-tick extinction wall above which no node can survive.
- **Two Exact Undiscovered Laws Uncovered on Unmodified `sol_engine.py`:**
  1. **Unconditional GRMN Bias Shift (`d_cold = 83.337117`):** Even when `gated_recurrent_cfg["enabled"] == False`, `sol_engine.py` lines 765–773 evaluate $z_0 = \frac{1}{1 + e^{-\text{clamp}(b_z, -20, 20)}}$ with $b_z = 10.0$ ($z_0 \approx 0.9999546$), shifting the exact cold single-tick extinction threshold to:
     $$d_{\text{crit}}^{(0)} = \frac{1 + e^{-\text{clamp}(b_z, -20, 20)}}{0.1 \cdot \Delta t} \approx 83.337117$$
     Inside the hairline gap $d = 83.3352 \in (83.3333, 83.3371)$, a cold node **survives** on `SOLEngine` where naive $10 / \Delta t = 83.3333$ predicts instant death!
  2. **The $\frac{50}{9}$ (`5.555556x`) Stellar Horizon Extension & Operator-Ordering Bifurcation (`d_star = 462.983981`):** Because `sol_engine.py` applies multiplicative damping (`line 849`) *before* `jeans_collapse_and_accrete` (`line 856`), an un-ignited node injected at $d \in [83.3371, 462.984)$ is clamped to $\rho = 0$ before Jeans collapse can run. However, a 1-tick pre-ignited stellar node (`starDampingFactor = 0.18 = 9/50`) shifts its extinction wall by $\frac{50}{9}$ to **$d_{\text{crit}}^{\star} \approx 462.983981$**, sustaining active energy for $10+$ ticks at $d = 250.0$!
- **Duel Result (`1` Round One-Shot):** `17/17` (`100%`) hairline matches against `gemini-4-neon`'s traps + `AMB.Frontier.StellarHorizonBreakout.stellar_horizon_breakout` & `stellar_horizon_witness` (`d = 250`) verified in **`0.43s`**.

---

## 3. Arena B — Solving `LEDGER.md` Open Questions `Q14`, `Q13` & `Q15` on `default_graph.json`

### 3.1 Challenge B1 (`Q14` & Falsification of `C131`): Discovery of Universal Inductive Flux Cavitation

- **Major Physical Discovery on the 140-Node Mesh (`d = 50.0, dt = 0.12, c_press = 0.1, inject = 50.0`):**
  - Historical `LEDGER.md` Claim `C131` hypothesized that `0%` self-attraction at $d = 50$ happens because energy moves to 1 neighbor on tick 1 and immediately freezes.
  - **Live 140-node `SOLEngine` ground-truth falsified `C131` completely:** the tick-1 neighbor flux leader matches the final $t = 100$ basin on only **`4 / 140` (`2.86%`)** of nodes!
  - Instead, **`140 / 140` (`100%`)** of injected sources ignite `isStellar = True` on tick 1 (`starDampingFactor = 0.18`), hold `rhoMaxId` for ~35 ticks, and then **cavitate to exact `rho == 0.0` (`140 / 140` nodes!)** around tick 38–45. Why? Because edge flux `e["flux"] = e["flux"] * (1 - dt) + target_flux * dt` carries exponential inductive memory $(1 - \Delta t)^t = 0.88^t$ without a source-positivity diode (`d_rho[src] -= flow_amt`), sucking the source dry to `0.0` while continuing to pump mass into **`140 / 140` (`100%`) 1-hop neighbors**!
- **3-Round `Carbon` vs. `Neon` Refinement of the Zero-Step `O(|E|)` Basin Predictor:**
  - **Round 1 (`54.29%` Top-1, `122 / 140 = 87.14%` Top-3):** `Neon` exposed mispredictions on sleeping `spirit` nodes (`awake_t100_dst = 0.0`) and `tension = 0.8` edges.
  - **Round 2 (`91 / 140 = 65.00%` Top-1, `111 / 140 = 79.29%` Top-3):** `Carbon` incorporated quadratic resonance `tension ** 2`, post-cavitation phase-awake factors `(0.38 + 0.62 * awake_frac_dst) * (0.38 + 0.62 * awake_t100_dst)`, and superlinear outbound leakage `((1.0 + 0.3 * out_drain40_dst + 0.7 * out_drain100_dst + 0.25 * deg_dst) ** 1.55)` — achieving a **`22.7x` lift over `C131` (`2.86%`)** and **`2.02x` lift over naive `max(w0)` (`32.14%`)** in `< 1` ms (`0` simulation steps vs `14,000` `SOLEngine` steps!).
  - **Round 3:** `Carbon` repaired a nonlinear `Nat` multiplication induction step (`mul_lt_right_of_pos`) flagged by Lean 4.36.0 `omega`, verifying `AMB.Frontier.HotFrozenCavitation.cavitation_retention_dominance` and `cavitation_retention_witness` in **`0.44s`**.

### 3.2 Challenge B2 (`Q13` & `Q15`): Universal `d = 5.0` Flicker & Calibrated Identity-Gap Bridge

- **Empirical & Formal Resolution:**
  - **`Q13`:** Confirmed **`0 / 140`** rock-solid (`0`-transition) nodes at the $d = 5.0$ critical flicker maximum (`100%` of nodes flicker along directed topological cycle highways).
  - **`Q15` (Bridging the `d = 5 -> 10` Identity Gap):** Unstabilized self-retention collapses to `65.0%` at $d = 8.0$ and `25.0%` at $d = 10.0$. `gemini-4-carbon` derived an analytical inverse-logarithmic conductance-calibrated mass law:
    $$m = 40 c_{\text{press}} + \frac{\rho_{\text{inj}}}{\exp\!\left(\frac{2.25 / \sqrt{d \cdot \Delta t}}{(0.85 w_{\deg} + 0.15 \deg) c_{\text{press}}}\right) - 1}$$
  - **Performance (`2` Rounds):** Lifted self-retention to **`42 / 42` (`100.0%`)** across both $d = 8.0$ and $d = 10.0$ (including `gemini-4-neon`'s ultra-high-degree hub attacks on `loch[13]`, `johannine grove[82]`, `mystery school[89]`, `par[79]`, and `christine hayes[90]`) at an economical **`mean_mass = 58.256 <= 80.0`**, with `AMB.Frontier.IdentityGapStabilization.identity_gap_calibrated_stabilization` and `identity_gap_d10_economy_witness` verified in **`0.41s`**.

---

## 4. Arena C — Zero-Hint 4-Variable (`{a, b, c, d}`) Confluent Equational Supercompiler

Given **zero rule names** and **zero Lean tactic hints**, `gemini-4-carbon` inspected four bloated `LuminaAgent` hardware circuits, invented four universal Knuth-Bendix polynomial-terminating rewrite laws (each one-shotted on **Attempt 1**!), survived **`128 / 128`** `gemini-4-neon` nested-AST fuzz tests (`0` failures), proved all four universal `∀ (a b c d : Bool)` theorems in Lean 4.36.0 with **zero axioms**, and supercompiled live `SOLEngine` RK4 circuit execution:

| Wave | Discovered Equational Law (`LHS => RHS`) | Vars | Gate Cost | Lean 4.36.0 Theorem (`0` Axioms) | Latency |
| :---: | :--- | :---: | :---: | :--- | :---: |
| **1** | `((a ^ d) if c else (b ^ d)) ^ d => a if c else b` | `{a,b,c,d}` | `9 → 3` (`3.00x`) | `AMB.Frontier.Supercompiler.thm_mux_xor_mask_cancel` | `0.40s` |
| **2** | `((a & b) \| (~a & c)) \| (b & c) => b if a else c` | `{a,b,c}` | `11 → 3` (`3.67x`) | `AMB.Frontier.Supercompiler.thm_consensus_mux_collapse` | `0.44s` |
| **3** | `((a & b) \| (a & c)) \| (b & c) => (a \| b) if c else (a & b)` | `{a,b,c}` | `10 → 7` (`1.43x`) | `AMB.Frontier.Supercompiler.thm_majority_to_ite` | `0.39s` |
| **4** | `~(~a \| ~b) => a & b` | `{a,b}` | `5 → 2` (`2.50x`) | `AMB.Frontier.Supercompiler.thm_demorgan_nor_not_to_and` | `0.38s` |

> **Notable Autonomous Invention (Waves 2 & 3):** Instead of merely stripping the redundant consensus term `(b & c)` (`11 → 7` gates), `gemini-4-carbon` recognized that `((a & b) | (~a & c)) | (b & c)` is algebraically isomorphic to a 2:1 hardware multiplexer and collapsed it directly into `b if a else c` (`11 → 3` gates, reducing `f01_hazard_consensus_mux` from `9,280` to `3,400` physical `SOLEngine` RK4 steps!). Similarly, on Wave 3 it synthesized the non-duplicating Shannon majority factorization `(a | b) if c else (a & b)` (`10 → 7` gates, beating standard `8`-gate XOR-carry factoring while preserving strict Knuth-Bendix variable non-duplication!).

### Physical `SOLEngine` RK4 Circuit Supercompilation Telemetry

| Circuit ID | Task | Raw RK4 Steps | `v0` Baseline RK4 | Post-Frontier RK4 | Verdict Parity |
| :--- | :--- | ---: | ---: | ---: | :---: |
| `f01_hazard_consensus_mux` | `multiplexer` | `9,280` | `9,280` | **`3,400`** (`2.73x`) | `PASS` (`100%`) |
| `f02_masked_4var_mux_full_adder` | `full_adder` | `20,080` | `10,040` | **`8,540`** (`2.35x` raw) | `PASS` (`100%`) |
| `f03_majority_carry_full_adder` | `full_adder` | `12,640` | `0` (orbit-quot) | **`0`** | `PASS` (`100%`) |
| `f04_demorgan_half_adder` | `half_adder` | `3,080` | `2,310` | **`1,320`** (`2.33x` raw) | `PASS` (`100%`) |
| **Total Suite** | **All 4 Circuits** | **`45,080`** | **`21,630`** | **`13,260`** (**`1.63x` vs `v0` / `3.40x` vs raw**) | **`100%` Exact** |

---

## 5. Mechanized Lean 4.36.0 Axiom Audit (`AMB.AxiomAudit`)

All 12 frontier theorems are compiled and audited in `amb_validation/lean/AMB/SOLFrontierDiscoveries.lean` via `lake build AMB.AxiomAudit` (`45/45` jobs):

- `AMB.Frontier.JeansPhaseWall.jeans_phase_wall_bifurcation` — `[propext, Quot.sound]`
- `AMB.Frontier.JeansPhaseWall.jeans_phase_wall_witness` — `does not depend on any axioms`
- `AMB.Frontier.StellarHorizonBreakout.stellar_horizon_breakout` — `[propext, Quot.sound]`
- `AMB.Frontier.StellarHorizonBreakout.stellar_horizon_witness` — `does not depend on any axioms`
- `AMB.Frontier.HotFrozenCavitation.cavitation_retention_dominance` — `[propext, Quot.sound]`
- `AMB.Frontier.HotFrozenCavitation.cavitation_retention_witness` — `does not depend on any axioms`
- `AMB.Frontier.IdentityGapStabilization.identity_gap_calibrated_stabilization` — `[propext, Quot.sound]`
- `AMB.Frontier.IdentityGapStabilization.identity_gap_d10_economy_witness` — `does not depend on any axioms`
- `AMB.Frontier.Supercompiler.thm_mux_xor_mask_cancel` — `does not depend on any axioms`
- `AMB.Frontier.Supercompiler.thm_consensus_mux_collapse` — `does not depend on any axioms`
- `AMB.Frontier.Supercompiler.thm_majority_to_ite` — `does not depend on any axioms`
- `AMB.Frontier.Supercompiler.thm_demorgan_nor_not_to_and` — `does not depend on any axioms`
