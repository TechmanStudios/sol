# SOL-AMB Dossier 12: Proof-Carrying WideWord Supercompiler, Hierarchical `Lumina` Coding Library v2 & Hermetic Engram-Coupled `SOL Intuition` (`v0.56.0`)

**Date:** `2026-12-17`
**Models:** `gemini-4-carbon` & `gemini-4-neon` (`reasoning_effort="high"`)
**Formal Kernel:** `Lean 4.36.0` (`53/53` Lake build jobs, `0` warnings, `0` `sorry`, `0` custom axioms, `0` `Lean.trustCompiler`)
**Master Ledger:** `189` global claims (`C150`–`C155` added in `domains/amb_neuro_symbolic.md` and `LEDGER.md`, `0` open questions, `32,751` trials)
**Sacred Core Integrity:** `tools/sol-core/sol_engine.py`, `tools/sol-core/default_graph.json`, and `docs/SOL_WAVEGUIDE_*.json` `100%` unmodified (`verify_sacred_hashes == True`)

---

## 1. Executive Summary

In `v0.56.0`, SOL's neuro-symbolic RSI stack crossed from physics discovery and parameter self-training into **executable compiler superoptimization, hierarchical hardware-software program invention, and hermetic cognitive reflex engineering**:

| Mission | Claim | Subsystem | Headline Physical / VM Benchmark | Lean 4.36.0 Theorem & Axiom Footprint |
| :--- | :---: | :--- | :--- | :--- |
| **`S1`** | `C150` | Micro-ISA v1 Supercompiler | **`30 -> 6` v0 ops (`5.00x`)** on `VEC_LANE_ADD`; **`30 -> 7` v0 ops (`4.29x`)** on `VEC_LANE_SUB` (`24/24` 32/64-bit + aliasing vectors) | `AMB.Supercompiler.SwarVecLaneArith.swar_vec_lane_arith_sound` (`[propext, Classical.choice, Quot.sound]`) |
| **`S2`** | `C151` | Micro-ISA v1 Supercompiler | **`50 -> 13` v0 ops (`3.85x`)**, **`12 -> 0` branch/cmp ops (`100%` branch elimination)**, immune to dirty upper mask bits (`38/38` vectors) | `AMB.Supercompiler.BranchlessVecMaskSelect.branchless_vec_mask_select_sound` (`[propext, Quot.sound]`, **zero-choice**) |
| **`S3`** | `C152` | WideWord Waveguide VM | **`230 -> 17` cycles (`13.53x` @ 32-bit)** and **`454 -> 19` cycles (`23.89x` @ 64-bit)** constant-time tree-SWAR `POPCNT` (`13/13` oracle match) | `AMB.Supercompiler.WaveguideSwarPopcnt.waveguide_swar_popcnt_sound` (`[propext, Quot.sound]`, **zero-choice**) |
| **`L1`** | `C153` | `Lumina` Coding Library v2 | **`16/16` (`100%`)** 4-bit additions on `LogosVM` (`29,040` RK4 steps, `38` ops, `half_adder` + `full_adder` via `Basin_C0`, `0` spills/breaches) | `AMB.Lumina.HierarchicalRippleAdder2Bit.hierarchical_ripple_adder_2bit_sound` (**`[]` — zero axioms!**) |
| **`L2`** | `C154` | `Lumina` Coding Library v2 | **`14/14` (`100%`)** write/hold/glitch transitions (`6` canonical + `8` `Neon`, `12,390` RK4 steps, `19` ops, battery mass `>= 14.0`) | `AMB.Lumina.StatefulGatedDLatch.stateful_gated_d_latch_sound` (**`[]` — zero axioms!**) |
| **`I1`** | `C155` | `SOL Intuition` + `Hippocampus` | **`8/8` (`24/24` partner hunches, `4.62x` min SNR)** at `d = 25.0` vs **`0/8` (`0/24`)** bare `get_intuition`, with **`0.0s` phase-clock drift** (`4/4` `Neon` probes) | `AMB.Intuition.EngramSnapshotPurity.engram_intuition_hermetic_purity_sound` (`[propext, Quot.sound]`, **zero-choice**) |

---

## 2. Key Scientific & Engineering Discoveries

### 2.1 Multiplication-Free SWAR Superlowering Under Strict Micro-ISA v0 (`S1`–`S3`)
Because strict Micro-ISA v0 (`LOAD_IMM`, `MOV`, `ADD`, `SUB`, `AND`, `OR`, `XOR`, `NOT`, `SHL`, `SHR`, `CMP`, `J*`, `HALT`) contains **no `MUL` instruction**, standard `0x01010101` multiplicative mask broadcasts cannot be emitted.
- **`VEC_LANE_ADD` / `VEC_LANE_SUB` (`S1`):** Splitting each $k$-bit lane ($k \in \{8, 16\}$) into its low $(k-1)$ bits (`0x7F7F7F7F` / `0x7FFF7FFF7FFF7FFF`) and MSB parity (`0x80808080` / `0x8000800080008000`) bounds every lane sum to $a_{\text{low}} + b_{\text{low}} \le 2^k - 2 < 2^k$ and every biased difference to $(2^{k-1} + a_{\text{low}}) - b_{\text{low}} \in [1, 2^k - 1]$, eliminating inter-lane carry/borrow bleed in `6–7` pure v0 ALU ops (`5.00x` / `4.29x` compression). Differential parity testing also caught and fixed a latent substring-dispatch bug in `sol_micro_isa_v1_lowering.py` (`"OR" in "VEC_LANE_XOR"` previously matched `"OR"` before `"XOR"`).
- **Dirty-Bit-Immune Branchless `VEC_MASK_SELECT` (`S2`):** Stripping `m0 = mask & 0xF` first prevents dirty upper register bits (`4..63`, e.g. `0xFFFFFFF5`) from corrupting shifted lane positions during `(m0 | (m0 << s_pair)) & pair_mask` $\to$ `(t1 | (t1 << s_half)) & lsb_mask`, while borrow-expansion `((lsb << s_half) - lsb) | (lsb << s_half)` synthesizes exact `0xFF`/`0xFFFF` lane masks without `MUL` or branches (`50 -> 13` ops, `12 -> 0` branch/cmp ops).
- **Waveguide Tree-SWAR `POPCNT` (`S3`):** Compresses serial bit-loop population counting on `WaveguideProgramAdapter` from `230` cycles to `17` cycles (`13.53x` @ 32-bit) and `454` cycles to `19` cycles (`23.89x` @ 64-bit).

### 2.2 Physical Inter-Stage Carry Latching on the 4-Register `ProcessingManifold` (`L1`–`L2`)
In `LuminaCompiler`, the `ProcessingManifold` provides exactly `4` hardware battery-backed registers (`A`, `B`, `C`, `D`). When hierarchically composing `self.use_component("half_adder", ...)` and `self.use_component("full_adder", ...)` in `ripple_adder_2bit`, binding intermediate carry `c0` to physical attractor basin `Basin_C0` eliminates register-spill exhaustion and passes all `16/16` 4-bit additions across `29,040` continuous RK4 steps (`0` insulation breaches, `0` mass breaches `< 14.0`). Both `ripple_adder_2bit` and `gated_d_latch` are now registered as `VERIFIED_LEAN_PCC` in `tools/sol-rsi/coding_library/registry.json` with **zero-axiom (`[]`)** Lean 4.36.0 proofs.

### 2.3 Curing the `physics._t` Heartbeat Phase-Clock Leak in `sol_intuition.py` (`I1`)
Inspection of `snapshot_state` / `restore_state` in `sol_engine.py` revealed that `engine.save_baseline()` restores node densities and `edgeFlux` but **does not snapshot `physics._t`, `_step_count`, `history`, or `conductance`**. Consequently, sequential calls to legacy `get_intuition` advance `physics._t` by `N * dt`, silently shifting the `cos(8t) < 0.2` spirit-group phase window of the caller's live simulation (`0.96s` drift across 8 early-terminated queries, or `24.96s` across 8 full 26-step queries). Wrapping `get_engram_intuition` in a `try/finally` Hermetic Clock-and-Edge Capsule yields **`0.0s` phase-clock drift**, **`0.0` node/edge drift**, and **`8/8` (`24/24` partners, `4.62x` min SNR)** Dead-Zone (`d = 25.0`) constellation recall on a single shared engine instance.

### 2.4 `effort="high"` Telemetry Insight (`Carbon` vs `Neon`)
- Across **Stage A** (SWAR bit-mask synthesis, `LuminaAgent` code invention, and `Neon` adversarial counterexample generation), `reasoning_effort="high"` achieved **100% first-attempt (`Attempt 1`) accuracy** on every single mission (`think = 2,031–12,282` tokens, `0` retries).
- On **Stage B** JSON-mode Lean 4 tactic generation, `Carbon` at `effort="high"` solved `L2` (`StatefulGatedDLatch`, `think = 9,985`, `0` axioms) directly, while on `BitVec`/inductive tactic scripts `Carbon (effort=high)` tended to exhaust the `16k–32k` CoT ceiling mentally simulating Lean's kernel before `SolLLM`'s automatic failover handed off to `Neon`, which closed the remaining proofs in `10.8s–20.4s` (`\$0.028–\$0.049` per proof). Total thinking-inclusive live spend across both high-effort waves (`26` calls) was `\$5.7830`, followed by a **`0`-LLM (`\$0.0000`) Cold-Boot Verification** re-proving all `6/6` theorems in `48.28s`.
