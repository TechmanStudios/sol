# Dossier 19: Zero-Loss Two-Track Repository Unification (`HEAD` `v0.62.0` $\cup$ `origin/main` `CSM` / `pure_wave` / `V3 Brain`) (`v0.63.0`)

**Date:** 2026-12-18  
**Release Checkpoint:** `v0.63.0-two-track-csm-amb-unification`  
**DAG Parents:**
- **Parent 1 (`HEAD` / `feature/amb-sovereign-v0.62.0`):** `29bbfffd1d19e9ab45007152bfd34819292acfbc` (`314` commits rooted at `2d9b1656`)
- **Parent 2 (`origin/main`):** `de87d9e65adbfbdc86f5925a5fa07d6f84a22d96` (`122` commits rooted at `54674007`)
**Global Claims Preserved:** **`213` Global Claims** in `solKnowledge/proof_packets/LEDGER.md` (`45` `[LEAN-PCC]` claims `C135`–`C179`, `0` open questions, `3/3` cross-domain bridges closed) **+** `CL-01`–`CL-26` (`Frontiers A–Z` / `Vectors 0–29`) in `docs/CLAIM_LEDGER.md` **+** `78` Cortex candidate proof packets (`PP-2026-06-22`..`PP-2026-12-14`)  
**Lean 4.36.0 Build:** `66/66` jobs (`AMB`, `AMB.AxiomAudit`), `0` warnings, `0` `sorryAx`, `0` custom axioms  
**LLM API Spend:** `$0.00` (deterministic offline two-track DAG unification & verification)

---

## 1. Executive Summary

Prior to `v0.63.0`, the SOL repository evolved along two disjointly rooted Git lineages (`git merge-base` exit code `1`):
1. **`HEAD` (`v0.50.0`–`v0.62.0`, `314` commits):** Sovereign Ladder Levels `10`–`50` (`production_status == "default_deny"`), `SOL-AMB` Neuro-Symbolic Engine, `66/66` Lean 4.36.0 `AxiomAudit` proofs, `213` Global Claims, `VectorizedSOLPhysicsAccelerator` (`10.65x` RK4 speedup, `<= 2.27e-13` sacred parity), `Coding Library v6` (`15` verified hardware modules `Depth 1 -> Depth 6`, `PointerCoprocessorSoC2BitAgent`), `Lumina -> SOL-WAVEGUIDE-RC2` cross-target compiler bridge, and the 6-stage sandboxed `sol-orchestrator`.
2. **`origin/main` (`de87d9e6`, `122` commits):** Venue 5 `pure_wave/` package (3-phase acoustic/phase wave gates, `Basin_Scratch_*` dynamic spilling, `BatchPureWaveVerifier`), unified Continuous Semantic Manifold `csm/` (`DiscreteWaveRK4Backend`, `RiemannianSheafKernelBackend`, `WideWordWaveguideShadowBackend`, machine-checked `Omega_CSM` Theorems `1`–`3`), `kernel/` (`geometry/`, `photonic/`, `causal/`, `synthesis/`), `benchmarks/`, `diagnostics/`, `sol/` visual dashboards, `V3 Brain` stateful Gemini Interactions API + `ReflectiveGeminiTeacher`, `docs/CLAIM_LEDGER.md` (`CL-01`–`CL-26`), `78` Cortex candidate `PP-*.md` proof packets, and `1,332` nightly `dream_sessions` / `cortex_sessions` / `memory_traces` artifacts.

`v0.63.0` merges both lineages into a single two-parent DAG commit (`git merge --allow-unrelated-histories`), allowing `origin/main` to advance via a **standard non-destructive fast-forward push (`0` `--force`)** while preserving every commit, tag, proof, claim, and telemetry record from both histories.

---

## 2. Quantitative Tree & Blob-Ancestry Audit (`28,904` Paths)

| Path Classification | Count | Resolution & Verification Outcome |
| :--- | ---: | :--- |
| **Byte-Identical Across Both Lineages** | `26,862` | Exact Git blob SHA match (`default_graph.json`, all `docs/SOL_WAVEGUIDE_*.json`, all `tests/regression/golden/*_golden.json`). |
| **Exclusive to `HEAD` (`v0.50.0`–`v0.62.0`)** | `214` | `tools/sol-amb/`, `amb_validation/lean/`, Dossiers `01`–`18`, `sol_fast_rk4_accelerator.py`, `sol_lumina_waveguide_bridge.py`, `Coding Library v2`–`v6` (`D=2..6`). Preserved `100%` intact. |
| **Exclusive to `origin/main`** | `1,662` | `pure_wave/`, `csm/`, `tests/csm/`, `kernel/`, `sol/`, `benchmarks/`, `diagnostics/`, `deliverables/`, `docs/CLAIM_LEDGER.md`, `78` `PP-*.md` packets, `21` `V3 Brain` runs, `1,332` autonomous session files. Imported `100%` intact. |
| **`origin/main` Blob Is an Ancestor in `HEAD`** | `125` | `HEAD` strictly evolved these modules past `origin/main`'s untouched Sept-30 snapshot (`78` `tools/sol-core/sol_*.py` Sovereign/Waveguide modules, `14` Rangers, `orchestrator.py`, `delegation_v1.py`, `rsi_engine.py`, `registry.json`, `LEDGER.md`). Retained `HEAD` (`--ours`) + unioned `.jsonl` logs. |
| **`HEAD` Equals `54674007` Root (`origin/main` Evolved)** | `13` | `10` additive improvements adopted (`--theirs`); `sol_engine.py` protected at sacred `K_0` (`a0330418ffe7...`), `sol-rsi.yml` pinned to `K_0`, and pure-wave `sr_latch` archived alongside `Coding Library v6` `sr_latch.py`. |
| **True Two-Sided Divergent Files** | `28` | `14` code/config files feature-unioned (`pure_wave` + `scratch` shims, `sol-llm`, `dream_cycle.py`, `run_loop.py`, `self_train/loop.py`, `library_agent.py`, `agentic_inventor.py`, `tools/cloud/__init__.py`, packaging/Docker); `14` data/ledger files union-merged (`69`-node `C144`-sanitized `memory_graph.json`, `5,724`-record `experiment_ledger`). |

---

## 3. Critical Architectural Reconciliations Verified in `v0.63.0`

1. **Sacred `K_0` Immutability Across `tools.cloud`, `integrity.py`, and `csm`:**
   - `tools/sol-core/sol_engine.py` remains `100%` byte-for-byte untouched (`56,389` bytes, LF-normalized SHA-256 `a0330418ffe7e728e7038becd73cf676860f1701294dde6c86907c6d880af72f`), matching `tools/sol-core/default_graph.json` (`d0a80462d2b9389160502b097aca1932bb014941adf6e4b77799997283e4a1bc`).
   - `origin/main`'s 0-ULP scalar batch-stepping helper was extracted into `pure_wave/engine_batch_stepper.py`, and `csm/omega_law.py` reads `getattr(phys, "_DEFAULT_GATE_10", 1.0 / (1.0 + math.exp(-10.0)))`, allowing all `3` `Omega_CSM` foundational theorems and all `3` `UnifiedCSMBackendRegistry` compute substrates to verify cleanly with `0` edits to `sol_engine.py`.
2. **Unified `pure_wave` (`pure_wave=False` & `pure_wave=True`) + `Depth-6` Hierarchical `LuminaCompiler`:**
   - `pure_wave/lumina_compiler.py` and `pure_wave/hybrid_subsystem_framework.py` now incorporate `ComponentASTTransformer.visit_Name`, private sub-component basin auto-encapsulation, `find_edge` O(1) lookup, and exact classical (`not self.pure_wave`) input/output wormhole gating.
   - Consequently, `scratch/{hybrid_subsystem_framework,logos_compiler,lumina_compiler}.py` operate as `18`-line canonical delegation shims into `pure_wave/*`, passing `test_pure_wave_promotion_and_scratch_shim_singleton_identity` **and** compiling & executing `PointerCoprocessorSoC2BitAgent` (`Depth 6`, `1,092` compacted `LogosVM` ops) with `< 2.27e-13` IEEE-754 lockstep RK4 field parity against `VectorizedSOLPhysicsAccelerator` (`FastLogosVM`).
3. **Gemini 4 `Carbon` & `Neon` Exclusivity + Stateful `V3 Brain` Reflection:**
   - `tools/sol-llm/` strictly enforces `gemini-4-carbon` (`primary`, `reasoning`) and `gemini-4-neon` (`fallback`) under the `$25.00` daily budget cap (`0` legacy `gemini-3.8` or `gemini-4-argon` routes), while exposing `run_gemini_interaction_with_tools`, `ReflectiveGeminiTeacher`, `CortexSession.run_holistic_manifold_reflection`, and `DreamCycle.consolidate_holo_reflective_traces`.
4. **Disjoint `69`-Node `C144`-Sanitized Hippocampal Memory Graph & `5,724`-Record Experiment Ledger:**
   - `HEAD`'s `63` consolidated trace nodes (`IDs 1128..1231`) and `origin/main`'s `31` consolidated trace nodes (`IDs 1343..1375`) occupied `100%` disjoint ID ranges. Applying Claim `C144` (`HomeostaticOverlay` core-cortical anti-hallucination invariant) quarantined `25` legacy `rhoMax >= 1000` bot-loop nodes from `origin/main` while preserving all `6` cortical-anchored `origin/main` trace nodes (`1347, 1352, 1371, 1372, 1373, 1375`), yielding a `69`-node, `127`-edge `0`-hallucination `data/memory_graph.json` alongside all `215` raw `MT-*.json` trace files and `5,724` `experiment_ledger` records across `4,301` runs and `386` dream nights (`5,006` dream findings).
