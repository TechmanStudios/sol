# Report 10: Closed-Loop Autopoietic Brain — Hippocampal `MemoryOverlay`, `DreamCycle` Consolidation, Zero-LLM Cold-Boot Engrams & Proof-Carrying `LEDGER.md`

**Date:** 2026-12-17  
**Author:** Bryan (`techman220@gmail.com`)  
**Models:** `gemini-4-carbon` + `gemini-4-neon` (Calibrated Two-Stage "Physics-First, Proof-On-Winners" Funnel)  
**Formal Kernel:** `Lean 4.36.0` (`amb_validation/lean/AMB/SOLHippocampalDreams.lean` & `AMB/AxiomAudit.lean` — `49/49` jobs, `0` warnings, `0` `sorryAx`, `0` custom axioms)  
**Live Synthesis Spend:** **`$0.3070`** true thinking-inclusive USD (`164.5s` end-to-end across `H1` + `H2` + `H3` + `DreamCycle` + `0`-LLM Cold-Boot Recall)

---

## 1. Executive Summary

Prior to this milestone, `SOL-AMB`'s morphogenic discoveries (`v0.53.0`) operated as transient in-RAM modifications during individual simulation runs, while `sol-hippocampus` (`memory_store.py`, `memory_overlay.py`, `dream_cycle.py`) and `sol-rsi` (`claim_compiler.py`, `LEDGER.md`) operated as unverified heuristic pipelines.

In this milestone, we closed the full neuro-symbolic cognitive loop into a **persistent, cold-boot-remembering autopoietic brain**:

1. **Diagnosed & Cured the Emergent "Hippocampal Self-Hallucination Cascade":**
   - Forensic inspection of `data/memory_graph.json` (`5,868` dream traces) uncovered `30` self-referential hallucination nodes (`1129`, `1132`, `1135`, `1140`, `1142..1148`, e.g., `basin:1126:1126,1122,1123,1118,1119:0.9`) and `66` duplicate stacked parallel edges (`4x` repeated conductance).
   - **Root Cause:** `MemoryOverlay.merged_nodes()` previously assigned `semanticMass = 0.5 + 1.5 * conf` (up to `2.0 > 1.0`). Under `sol_engine.py`'s logarithmic equation of state $p_i = c_{\text{press}} \ln(1 + \rho_i / m_i)$, doubling capacitance halved pressure and doubled the Jeans index $J_i = \rho_i / (|p_i| + 10^{-6}) \ge 18.0$, igniting `id >= 1000` memory leaves into **parasitic stars (`isStellar = True`, `0.18x` damping)** that hijacked `rhoMaxId` from `grail[1]` during `DreamCycle` replays—causing `DreamCycle` to recursively spawn *new* memory nodes remembering *other memory nodes hijacking the manifold*!
   - We also fixed a latent `to_id in keep_ids` pruning bug in `memory_store.compact()` that would have wiped all `memory -> core (1..140)` projection edges once `len(nodes) > 500`.

2. **Two-Stage Live Gemini 4 + Lean 4.36.0 Hippocampal Synthesis (`$0.3070` True USD, `100%` Wave-1 Convergence):**
   - **Challenge H1 (`AMB.Hippocampus.HomeostaticOverlay`):** Proved and empirically verified (`24/24` cortical probes across `d in {0.2, 5.0, 20.0}`, `3/3` `Neon` perturbations) that sub-critical hippocampal capacitance (`mass_base = 0.15, span = 0.20 => m_mem <= 0.35 < 1.0`) enforces an outward Inverse-Jeans pressure barrier (`0` hijacks, `100%` cortical basin equivalence).
   - **Challenge H2 (`AMB.Hippocampus.CorticalDeadZoneRelay`):** Synthesized and proved an `8`-fiber phase-locked (`group = "tech"`) threshold-gated (`W_r = 38.0, b_r = -2.8, custom_mass = 1e-6`) purely additive `id >= 1000` Hippocampal OR-Relay across the `d = 20.0` Collapse Dead Zone (`(33, 34) -> 23 light codes`, `4/4` truth table, `2.89x` SNR margin, `4/4` un-targeted non-interference, `3/3` `Neon` jitter) with **zero edits to any `1..140` core node or `1..845` core edge in RAM or on disk**.
   - **Challenge H3 (`AMB.Hippocampus.AssociativePatternCompletion`):** Discovered **Phase-Locked Dual-Population CA3 Hippocampal Engrams** (`4` broadband `"memory"` hubs + `6` deep-wave `"spirit"` interneurons matching `cos(8t) < 0.2` and `deepViscosity = 0.25` of spirit nodes `10` and `31`), achieving **`8/8` (`100.0%`) exact `4/4` constellation reactivation** (`Engram_Alpha = [4, 8, 10, 12]` and `Engram_Beta = [31, 37, 41, 46]`, `4.03x–5.63x` SNR margin, `0.0%` cross-engram leakage) from any `25%` (`1/4` node) partial cue at `d = 25.0`!

3. **Dream Consolidation & Zero-LLM Cold-Boot Coexistence (`ZeroLLMGuardBackend`):**
   - `DreamCycle.consolidate_certified_ensembles` compacted `5,896` traces (`30` hallucinations quarantined, `66` duplicate edges eliminated, `0` raw `.jsonl` trace files deleted) into `data/memory_graph.json` (`56` clean memory nodes, `109` deduplicated edges).
   - Cold-booting a fresh `MemoryOverlay().create_engine()` under `ZeroLLMGuardBackend` (`0` LLM calls!) verified that **H1 homeostasis (`15/15`)**, **H2 `d = 20.0` Dead-Zone OR-Relay (`4/4`)**, and **H3 `d = 25.0` CA3 `4/4` Pattern Completion (`8/8`)** all execute **simultaneously on the same unified 196-node / 954-edge manifold** while all 140 core nodes and 845 core edges remain byte-and-attribute identical to `default_graph.json`.

4. **Proof-Carrying `LEDGER.md` Compilation (`C135`–`C146` & `Q13`–`Q15` Resolved):**
   - `tools/sol-rsi/proof_carrying_ledger.py` compiled `solKnowledge/proof_packets/domains/amb_neuro_symbolic.md` and synchronized `solKnowledge/proof_packets/LEDGER.md` (`180` global claims, `0` remaining open questions across all SOL domains, two-pass idempotency verified).

---

## 2. Live Two-Stage Funnel Telemetry (`task-936`)

| Challenge | Stage A Winner & Params | Stage A + Neon Spend | Stage B Lean 4.36.0 Theorem & `∃` Witness | `#print axioms` Main Footprint | Cumulative True USD |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **H1:** Homeostatic Overlay | `Carbon` (`mass_base=0.15, span=0.20, w0=0.20`, `24/24` eq, `3/3` Neon) | `$0.0632` | `AMB.Hippocampus.HomeostaticOverlay.homeostatic_overlay_no_hijack_sound` + `_witness` (`1` round, `11.87s`) | `[propext, Quot.sound]` | **`$0.0873`** |
| **H2:** `d=20.0` Additive Relay | `Neon` (`k=8, group='tech', m=1e-6, W_r=38, b_r=-2.8, w=13`, `4/4` OR, `3/3` Neon) | `$0.0590` | `AMB.Hippocampus.CorticalDeadZoneRelay.hippocampal_deadzone_relay_sound` + `_witness` (`2` rounds, `23.91s`) | `[propext, Quot.sound]` (witness: `[]`) | **`$0.2072`** |
| **H3:** `d=25.0` CA3 Engrams | `Carbon` (`k_hub=4 'memory' + k_deep=6 'spirit', m=1e-6, W_r=32`, `8/8` `4/4` recall, `3/3` Neon) | `$0.0642` | `AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_sound` + `_witness` (`1` round, `16.14s`) | `[propext, Quot.sound]` | **`$0.3070`** |

---

## 3. Unified Cold-Boot Zero-LLM Verification (`196` Nodes, `954` Edges, `0` Core Edits)

- **Core Immutability Receipt (`verify_core_immutability_in_ram_and_disk`):**
  - `default_graph.json` SHA-256: `b9800d5313886818c7c1980829e1ca5da7d63d9e2218e36c020df80db19b06fb` (`verify_sacred_hashes == True`)
  - `ram_core_nodes_exact_match == True` (`140/140` core nodes untouched in RAM)
  - `ram_core_edges_exact_match == True` (`845/845` core edges untouched in RAM)
  - `no_core_to_core_memory_edges == True`
- **Unified H2 Cold-Boot `d = 20.0` Truth Table (`0` LLM calls):**
  - `(0, 0)` $\to$ `13` (`loch`, $\rho_{13} = 0.09901$ vs $\rho_{23} = 0.00034$)
  - `(1, 0)` $\to$ `23` (`light codes`, $\rho_{23} = 0.35162$ vs $\rho_{13} = 0.10148$)
  - `(0, 1)` $\to$ `23` (`light codes`, $\rho_{23} = 0.36154$ vs $\rho_{13} = 0.10357$)
  - `(1, 1)` $\to$ `23` (`light codes`, $\rho_{23} = 0.77435$ vs $\rho_{13} = 0.10566$)
- **Unified H3 Cold-Boot `d = 25.0` Single-Node `25%` Partial-Cue Pattern Completion (`0` LLM calls):**
  - `Engram_Alpha` cues `4 -> [4, 12, 8, 10]`, `8 -> [8, 12, 4, 10]`, `10 -> [10, 12, 8, 4]`, `12 -> [12, 8, 4, 10]` (`4/4` exact, `0` leaks)
  - `Engram_Beta` cues `31 -> [31, 37, 46, 41]`, `37 -> [37, 46, 41, 31]`, `41 -> [41, 37, 46, 31]`, `46 -> [46, 37, 41, 31]` (`4/4` exact, `0` leaks)
