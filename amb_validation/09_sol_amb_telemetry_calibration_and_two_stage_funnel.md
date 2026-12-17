# 09 — `SolLLM` & `SOL-AMB` Telemetry Forensic Audit, Thinking-Inclusive Rate Calibration & Two-Stage Neuro-Symbolic Funnel (`37x` Cost Drop, `4/4` Morphogenic Closure)

**Date:** 2026-12-17  
**Author / Decision Owner:** Bryan  
**Live Models:** `gemini-4-carbon` (`reasoning`, `\$4.00 / \$20.00` per 1M) & `gemini-4-neon` (`fallback`, `\$3.00 / \$15.00` per 1M) via calibrated `SolLLM`  
**Formal Verification Kernel (`K_0`):** Lean `4.36.0` (`lake build AMB.AxiomAudit` — `47/47` jobs, `0` warnings, `0` `sorryAx`, `0` custom axioms)  
**Key Files:** [models.json](file:///g:/docs/TechmanStudios/sol/tools/sol-llm/models.json), [config.py](file:///g:/docs/TechmanStudios/sol/tools/sol-llm/config.py), [client.py](file:///g:/docs/TechmanStudios/sol/tools/sol-llm/client.py), [llm_synthesizer.py](file:///g:/docs/TechmanStudios/sol/tools/sol-amb/sol_amb/llm_synthesizer.py), [manifold_morph_engine.py](file:///g:/docs/TechmanStudios/sol/tools/sol-amb/sol_amb/manifold_morph_engine.py), [test_sol_llm_telemetry_and_governor.py](file:///g:/docs/TechmanStudios/sol/tools/sol-amb/tests/test_sol_llm_telemetry_and_governor.py)

---

## 1. Forensic Reconciliation: Local Ledger (`\$0.6135`) vs. Google AI Studio (`\$94.05`)

Comparing the Google AI Studio usage/billing telemetry (`802,503` input tokens, `4,969,387` output tokens, `554` total HTTP requests including `~265` HTTP `429` errors, and `\$94.05` gross token value) against `python tools/sol-llm/client.py --audit-ledger` over [llm_cost_ledger.jsonl](file:///g:/docs/TechmanStudios/sol/data/rsi/llm_cost_ledger.jsonl) (`283` logged Gemini 4 rows, `746,289` input tokens, `201,485` visible output tokens, `21` zero-output spinouts `> 60s`, max latency `838.16s`) accounted for **100% of the token, request, and cost gap**:

1. **40.2x Thinking-Token Blind Spot (`usage.completion_tokens` vs. `usage.total_tokens`):**
   - On Google's OpenAI-compatible endpoint (`generativelanguage.googleapis.com/v1beta/openai/chat/completions`), `usage.completion_tokens` reports *only* visible `candidatesTokenCount`, whereas internal thinking tokens (`thoughtsTokenCount`) reside in `usage.total_tokens - usage.prompt_tokens - usage.completion_tokens` (and are billed at the full output rate).
   - **21 logged calls** hit `max_tokens = 32,768` during internal thinking (`~210s` each), returning `0` visible output tokens and logging `\$0.0007` instead of `32,768` billable output tokens (`\$0.49–\$0.66` per call).
2. **4.0x–12.5x Legacy Placeholder Pricing in `models.json`:**
   - `models.json` previously used legacy Gemini 1.5/2.5 placeholder rates (`Carbon`: `\$1.25 / \$5.00` per 1M; `Neon`: `\$0.30 / \$1.20` per 1M) rather than official Gemini 4 paid rates (**`Carbon`: `\$4.00 / \$20.00` per 1M**; **`Neon`: `\$3.00 / \$15.00` per 1M**).
   - Multiplied by Defect #1 (`~150x` governor undercount), `AdaptiveBudgetGovernor` believed `157` calls had spent `\$0.56` and launched **15 extra 4-worker Pareto Deepening Waves** (`~120` heavy calls) trying to reach `\$0.50`.
3. **Unlogged Primary Spinouts & Double-Spinout Fallback:**
   - In `complete_json`, when `Carbon` truncated at `32,768` thinking tokens (`parsed is None`), `response = fb_resp` **overwrote `Carbon`'s response without logging it** (`~56K` unlogged input tokens + `746K` logged = **`802.5K` exact AI Studio input total**) and re-sent the exact same prompt to `Neon` at `Neon`'s default `high` thinking level.
4. **Missing Per-Task `reasoning_effort` & Monolithic PDE + Lean Prompts:**
   - Without `reasoning_effort`, `Neon` defaulted to `high` thinking (`20–117s`, `~10K` thinking tokens) even when picking 3 float numbers for `red_team_falsifier`, and all 4 parallel workers spent `15K–32K` thinking tokens proving Lean 4.36.0 theorems *before* `SOLEngine` even tested whether their PDE morphism passed empirically.
5. **24x HTTP `429` Retry Multiplication & Unused `timeout_sec`:**
   - `OpenAI()` defaulted to `max_retries=2` (`3` inner attempts) stacked inside `_try_with_retries` (`4` outer attempts = `12` requests) plus cross-slot fallback (`+12` = **`24` HTTP requests per worker**), producing the `~265` HTTP `429` spike (`289` HTTP `200` + `265` HTTP `429` = **`554` total requests**), while `timeout_sec` in `models.json` was never passed to `OpenAI()` (causing one `838.16s` = 14-minute hang).

---

## 2. Engineering Fixes & Two-Stage "Physics-First, Proof-On-Winners" Funnel

1. **Exact Thinking-Inclusive Token & Official Rate Metering ([client.py](file:///g:/docs/TechmanStudios/sol/tools/sol-llm/client.py), [models.json](file:///g:/docs/TechmanStudios/sol/tools/sol-llm/models.json), [config.py](file:///g:/docs/TechmanStudios/sol/tools/sol-llm/config.py)):**
   - Added universal `extract_usage_tokens(usage)` reconciling both Gemini OpenAI-compat (`total_tokens > prompt_tokens + completion_tokens`) and OpenAI native (`completion_tokens_details.reasoning_tokens`) conventions without blind spots or double-counting.
   - Updated `models.json` to official Gemini 4 pricing (`Carbon`: `\$4.00 / \$20.00` per 1M, `\$0.20` cached; `Neon`: `\$3.00 / \$15.00` per 1M, `\$0.15` cached).
   - Moved `_record_attempt(response)` directly inside `_call_model` so **every** HTTP attempt (including truncated primaries prior to fallback) is logged to `session_cost_usd` and [llm_cost_ledger.jsonl](file:///g:/docs/TechmanStudios/sol/data/rsi/llm_cost_ledger.jsonl). If a primary call hits `finish_reason == "length"`, fallback automatically downgrades `reasoning_effort` to `"low"`.
2. **Single-Layer Retries & Instant `QuotaCircuitBreaker`:**
   - Configured `OpenAI(..., max_retries=0, timeout=float(budget["timeout_sec"]))` (`150s`).
   - Added `_is_fatal_quota_error` detecting project/monthly spend-cap `429`s (`"spending cap"`, `"monthly spending cap"`, `"insufficient_quota"`, `"billing"`), halting in **`1` HTTP request** (`0` retries, `0` cross-slot fallback) and tripping `AdaptiveBudgetGovernor`.
3. **Two-Stage Neuro-Symbolic Funnel ([manifold_morph_engine.py](file:///g:/docs/TechmanStudios/sol/tools/sol-amb/sol_amb/manifold_morph_engine.py)):**
   - **Stage A (Parallel Fast Physics Morphism Proposal):** All 4 workers propose `{scientific_hypothesis, ...morphism_config}` with `task="morphism_proposal"` (`reasoning_effort="low"`, `max_tokens=4096`), challenged by **1 shared wave-level `Neon` Red-Team call** (`reasoning_effort="low"`, `max_tokens=2048`, `4x` fewer `Neon` calls) and evaluated locally on `SOLEngine` CPU (`\$0.00`).
   - **Stage B (Lean 4.36.0 Proof Synthesis on Empirical Winners Only):** Only candidates passing `SOLEngine` + `Neon` empirical checks trigger Stage B Lean 4.36.0 formalization (`reasoning_effort="medium"`, `max_tokens=8192`) + 1 optional `low`-effort compiler-guided `proof_repair` pass, eliminating 100% of Lean thinking waste on rejected PDE morphisms.

---

## 3. Live Before-vs-After Calibration & Mission M3 Closure (`4/4` Missions Solved)

Resuming [amb_manifold_morphisms.json](file:///g:/docs/TechmanStudios/sol/data/rsi/amb_manifold_morphisms.json) under a strict `\$1.25` true-USD hard cap (`task-720` + `task-735`):

| Metric (Per 4-Worker Parallel Wave) | Uncalibrated Monolithic Architecture | Calibrated Two-Stage Funnel (Wave 3 Live) | Improvement |
| :--- | :---: | :---: | :---: |
| **HTTP Calls per Wave** | `8` (`+` unlogged spinout fallbacks) | **`5` (`0` physics pass) to `6` (`1` winner proved)** | **`25%–38%` fewer calls** |
| **Stage A Proposal Latency (4 Workers Parallel)** | `155s – 317s` (`max 838s`) | **`5.98s – 6.59s`!** | **`~35x` faster Stage A** |
| **`Neon` Red-Team Falsifier Latency** | `20s – 117s` (`4` calls/wave) | **`7.07s` (`1` shared call/wave, `702` thoughts)** | **`~12x` less `Neon` time** |
| **Stage B Lean 4.36.0 Synthesis (Winner Only)** | Bundled across all 4 workers (`~60K–130K` thoughts) | **`39.37s` (`638` vis + `3,503` think = `4,141` out)** | **`~15x–20x` fewer tokens** |
| **Total Output + Thinking Tokens / Wave** | `~140,000 – 260,000` tokens | **`4,484` (Stage A only) to `6,242` (Full Solved Wave)** | **`~25x–40x` token reduction** |
| **0-Output `32,768`-Token Spinouts** | `21` spinouts (`~688K` wasted tokens) | **`0` spinouts (`100%` clean `finish=stop`)** | **Eliminated (`0%`)** |
| **True Thinking-Inclusive Cost / Wave** | `~\$3.50 – \$6.00` / wave | **`\$0.097` (Stage A filter) to `\$0.1688` (Solved + Lean)** | **`~25x–37x` cheaper!** |

### Mission M3 Live Breakthrough (`Solved = True`, `Pareto = 60.1639`, Total Calibration Spend = `\$0.4117`)
- **Winning Schedule (`gauge_gate_waveguide_theorist`, Wave 3 Worker 1):**
  `wormhole_w0 = 32.0`, `alu_gate_w0 = 10.0`, `resonance_drive = 110.0`, `psi_relax_base = 24.0`, `load = 21+3`, `store = 14+3`, `alu = 21+4`, `copy = 21+3`.
- **Physical `ManifoldGroup` RK4 Result:**
  - Compressed `12,360` raw RK4 steps (`5,160` post-4-var-supercompiler steps) down to **`3,232` RK4 steps**:
  - **`1.597x` additional analog manifold speedup** on top of the 4-variable symbolic supercompiler,
  - **`3.824x` cumulative total RK4 speedup** over raw execution,
  - **`12 / 12` (`100%`) nominal truth-table exactness**, **`3 / 3` (`100%`) `Neon` `0.90x`-`dt` & `±0.15`-`rho` jitter survival**, and **`min_battery_charge_margin = 0.35`**.
- **Live Stage B Lean 4.36.0 Formalization (One-Shot Verified in `0.41s`, Archived in [SOLManifoldMorphisms.lean](file:///g:/docs/TechmanStudios/sol/amb_validation/lean/AMB/SOLManifoldMorphisms.lean#L329-L368)):**
  - `AMB.Morph.AnalogWormholeLatch_W3_1.gauge_waveguide_latch_sound` (`#print axioms`: `[propext, Quot.sound]`, **`0` `Classical.choice`**)
  - `AMB.Morph.AnalogWormholeLatch_W3_1.gauge_waveguide_latch_witness` (`#print axioms`: **`[]` — Zero axioms**, concrete witness `⟨21, 2, 45, 205, 3232, ...⟩`).
