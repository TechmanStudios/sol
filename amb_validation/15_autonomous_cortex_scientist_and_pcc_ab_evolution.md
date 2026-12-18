# SOL-AMB Dossier 15: Closed-Loop `sol-cortex` + `sol-evolve` Autonomous Cross-Domain Scientist & Proof-Carrying A/B Evolution — Crossing the **200-Claim Landmark** (`v0.59.0`)

**Date:** `2026-12-17`
**Models:** `gemini-4-carbon` & `gemini-4-neon` (Hybrid `Stage-A="high"` / `Stage-B="low"`)
**Formal Kernel:** `Lean 4.36.0` (**`60/60` Lake build jobs**, `0` warnings, `0` `sorry`, `0` custom axioms)
**Master Ledger:** **`201` global claims** (`C164`–`C167` added in `domains/amb_neuro_symbolic.md` and `LEDGER.md`, **crossing the 200-Claim Landmark at `C166`**, `0` open questions, `32,971` trials)
**Sacred Core Integrity:** `tools/sol-core/sol_engine.py`, `tools/sol-core/default_graph.json`, `docs/SOL_WAVEGUIDE_*.json`, and `tests/regression/golden/*_golden.json` `100%` unmodified (`verify_sacred_hashes == True`)

---

## 1. Executive Summary

In `v0.59.0`, SOL crossed **two historic repository landmarks simultaneously**—**`201` verified global claims in `LEDGER.md`** and **`60/60` Lean 4.36.0 `AxiomAudit` Lake build jobs**—by upgrading `sol-cortex` and `sol-evolve` from pre-neuro-symbolic heuristic scaffolds into a unified, closed-loop Proof-Carrying Scientist & Pareto A/B Evolution engine:

1. **Hermetic Engram-Guided Cross-Domain `sol-cortex` Scientist (`C164`–`C165`):**
   - **Cured the `select_gap` Phase-Clock Leak (`C164`):** Discovered that `select_gap` in `tools/sol-cortex/run_loop.py` still called legacy `get_intuition`, leaking `0.60s` of `physics._t` heartbeat phase drift across every 5-gap ranking loop. Upgrading `select_gap` to hermetic `get_engram_intuition` (`C155`) reduced multi-gap phase-clock drift to **exact `0.0s`** while adding `scan_cross_domain_bridge_gaps()` to mine `phonon_faraday` $\leftrightarrow$ `jeans_telekinetic` unifications (`200x` Frozen-regime energy invariance across Hot-Frozen `d = 75.0` neighbor `132` and Dead-Frozen `d = 100.0` self-paralysis `1`, plus `> 2,600x` mass collapse relative to `d = 25.0`).
   - **Strict Multiplicative Protocol Budget Guardrails (`C165`):** Added `validate_protocol_strict_budget` & `enforce_guardrail_envelope` to `tools/sol-cortex/protocol_gen.py`, proving the multiplicative hyperboloid step bound `steps * conds * reps <= max_total_steps_per_session` (`13/13` out-of-envelope protocols rejected; live 4-phase Basin Inversion Sandwich executed on headless `SOLEngine`).
2. **Proof-Carrying `sol-evolve` Pareto A/B Evolution (**Claim #200!**) & Waveguide Autotuner PCC (`C166`–`C167`):**
   - **Lexicographic Pareto A/B Promotion Gate (`C166` — Global Claim #200!):** Added `evaluate_pcc_ab_promotion` to `tools/sol-evolve/ab_test.py` and `emit_promoted_ab_regression_contract` / `verify_promoted_ab_regression_contract` to `tools/sol-evolve/regression_builder.py`. On live `SOLEngine` physics, the gate **caught and rejected a deceptive `MIXED` MHD candidate (`22` raw metric improvements that silently triggered `5` mass-conservation violations!)** while promoting `pcc_psi_basin_gamma_1_08` (`conductance_gamma = 1.08`, **`11` improvements, `0` regressions, `0` mass violations** across all `3` canonical golden protocols) and persisting a deterministic cold-boot regression contract (`data/rsi/promoted_ab_regressions.json`).
   - **Waveguide Cost-Model Autotuner Safety & Real Null-Dereference Bugfix (`C167` — Claim #201):** Live PCC auditing of `sol_waveguide_autotuning_policy.py` uncovered and patched a real production crash in `sol_waveguide_control_memory_bridge.py` (`scheduler_report.serial_cycle_estimate = cycles` dereferenced `None` whenever autotuning selected `STRICT_ONLY` / `raw_strict` fallback!), then proved universal admissibility preservation, cycle dominance (`<= raw_strict.cycles`), and `raw_strict` fallback completeness over arbitrary candidate lists `List ExecForm` in Lean 4.36.0 (`10.87s`, Attempt 1).

| Mission | Claim | Subsystem | Headline Physical / Compiler Benchmark | Lean 4.36.0 Theorem & Axiom Footprint |
| :--- | :---: | :--- | :--- | :--- |
| **`X1`** | `C164` (`#198`) | `sol-cortex` GapDetector | **`3` cross-domain bridges mined**, **`0.0s` `select_gap` clock drift** (curing `0.60s` leak), **`200x` (`5..1000` rho) Frozen attractor invariance** (`d=75 -> 132`, `d=100 -> 1`) | `AMB.Cortex.CrossDomainBridgeSelection.cross_domain_frozen_invariance_and_hermetic_rank_sound` (`[propext, Classical.choice, Quot.sound]`, `[]` witness) |
| **`X2`** | `C165` (`#199`) | `sol-cortex` ProtocolGen | **`4`-phase Basin Inversion Sandwich (`120` steps/cond)** executed; **`13/13` out-of-envelope protocols rejected** | `AMB.Cortex.GuardrailedProtocolSynthesis.guardrailed_protocol_admission_sound` (**`[propext]`**, `[]` witness) |
| **`E1`** | **`C166` (`#200!`)** | `sol-evolve` Pareto A/B Gate | **`pcc_psi_basin_gamma_1_08` (`11` improvements, `0` regressions)** promoted; **deceptive `22`-improvement / `5`-mass-violation `MIXED` candidate rejected** + auto-regression emitted | `AMB.Evolve.ProofCarryingABGate.pcc_ab_pareto_promotion_sound` (`[propext, Classical.choice, Quot.sound]`) |
| **`E2`** | `C167` (`#201`) | Waveguide Autotuner | **`6/6` policies + `5/5` poisoned forms rejected + `raw_strict` fallback verified**; caught & fixed real `scheduler_report is None` crash in `sol_waveguide_control_memory_bridge.py` | `AMB.Evolve.WaveguideAutotunerDominance.waveguide_autotuner_safety_and_dominance_sound` (**`[propext, Quot.sound]`**, zero-choice, `[]` witness) |

---

## 2. Apex Hybrid `Stage-A=high / Stage-B=low` Telemetry (`\$0.2773` Total Across All 4 Missions!)

Every single Stage-A synthesis (`4/4`) and every single Stage-B Lean 4.36.0 proof (`4/4`) in the winning pass succeeded on **Attempt 1 (`0` retries, `0` length truncations)** for **`\$0.2773` (`27.7 cents` total — `\$0.069/mission`!)**:

| Mission | Stage-A Calls / Think Tokens / Cost | Stage-B Calls / Latency / Cost | Total Winning-Pass Cost |
| :--- | :---: | :---: | :---: |
| **`X1` (`C164` — Hermetic Cross-Domain Cortex)** | `2` calls / `2,104` think / `\$0.0444` | `1` call (`Carbon low`) / **`9.40s`** / `\$0.0211` | **`\$0.0656`** |
| **`X2` (`C165` — Guardrailed ProtocolGen)** | `2` calls / `2,906` think / `\$0.0603` | `1` call (`Carbon low`) / **`11.27s`** / `\$0.0206` | **`\$0.0809`** |
| **`E1` (`C166` — Claim #200 Pareto A/B Gate)** | `2` calls / `1,293` think / `\$0.0311` | `1` call (`Carbon low`) / **`28.43s`** / `\$0.0249` | **`\$0.0560`** |
| **`E2` (`C167` — Waveguide Autotuner PCC)** | `2` calls / `2,306` think / `\$0.0490` | `1` call (`Carbon low`) / **`10.87s`** / `\$0.0259` | **`\$0.0749`** |
| **Total (`v0.59.0` Winning Pass)** | **`8` calls / `8,609` think / `\$0.1848` (`0` truncations)** | **`4` calls / `59.97s` / `\$0.0926` (`0` truncations)** | **`\$0.2773`** |

- **`0`-LLM Cold-Boot Verification (`--cold-boot-verify`):** Re-proved all `4/4` Lean 4.36.0 theorems, re-verified `0.0s` `select_gap` clock drift, re-executed all `3/3` promoted A/B canonical protocols against `data/rsi/promoted_ab_regressions.json` (`100%` match within `1e-8`), and verified Waveguide autotuner safety in **`4.118 seconds` (`0` API calls, `\$0.0000`)**.
- **`60/60` Lean 4.36.0 `AxiomAudit` & `92/92` Regression Suite:** `lake build AMB AMB.SOLCortexEvolvePCC AMB.AxiomAudit` passed **`60/60` jobs** (`0` warnings, `0` `sorry`, `0` custom axioms), `proof_carrying_ledger.py --verify-idempotent` passed with **`201` global claims (`0` diffs on Pass 2)**, and **`92/92` `pytest` tests** passed alongside `verify_sacred_hashes == True`.
