# Dossier 17: Writable Scratchpad RAM `Depth-5` Load/Store SoC (`Coding Library v5`) & Verified `Lumina -> SOL-WAVEGUIDE-RC2` Cross-Target Compiler Bridge (`v0.61.0`)

**Date:** 2026-12-18  
**Release Checkpoint:** `v0.61.0-depth5-ram-soc-and-lumina-waveguide-bridge`  
**Claims Added:** `C172`–`C175` (Claims `#206`–`#209` $\to$ **`209` Total Global Claims** in `solKnowledge/LEDGER.md`)  
**Lean 4.36.0 Build:** `64/64` jobs (`AMB.SOLDepth5SoCWaveguideBridge`, `AMB.AxiomAudit`), `0` warnings, `0` `sorry`, `0` custom axioms, **`0` `Classical.choice`** across all `8` new declarations  
**Live Gemini 4 Hybrid Telemetry:** `Stage-A="high"` / `Stage-B="low"`, **`$0.6502` total (`65.0 cents`)**, `0` length truncations

---

## 1. Executive Summary

`v0.61.0` elevates SOL's neuro-symbolic hardware hierarchy from `Depth 4` (`MicroCPU2BitAgent`, single 2-bit accumulator + ROM) to **`Depth 5` (`LoadStoreSoC2BitAgent`)** with addressable **2-word $\times$ 2-bit Writable Scratchpad RAM (`RegFile2x2BitAgent`)**, and constructs the first formally verified cross-target compiler bridge (`tools/sol-core/sol_lumina_waveguide_bridge.py`) lowering stored-program `Lumina` circuits directly onto 32-bit and 64-bit **`SOL-WAVEGUIDE-RC2`** microcode execution.

During pre-flight neuro-symbolic audit (`$0.00`), the word-strided memory-alias bridge test uncovered and resolved **two real production compiler hazards** in `tools/sol-core/sol_waveguide_scoreboard_scheduler.py` and `tools/sol-core/sol_waveguide_optimization_pass_manager.py`:
1. **Conservative Memory-Alias Fallback Inversion (`enable_memory_alias_analysis=False`):** Previously, disabling byte-range alias analysis (`SAFE_CONTROL`) fell back to exact start-address set equality (`{0} ∩ {1} = ∅`) instead of conservatively serializing `W-R` / `R-W` / `W-W` memory pairs. Because 32-bit byte-addressed accesses at `0` (`[0..3]`) and `1` (`[1..4]`) overlap (`MAY_ALIAS`), `SAFE_CONTROL` erroneously scheduled them in fewer wavefronts than `SAFE_MEMORY`, causing `LOWEST_SIMULATED_CYCLES` autotuning to select `SAFE_CONTROL` and bypass byte-range `MAY_ALIAS` hazard serialization. Restoring conservative memory hazard serialization when `enable_memory_alias_analysis=False` made optimization profiles strictly monotonic and sound.
2. **64-Bit Word-Width Hazard Propagation:** `build_waveguide_scoreboard` now forwards `width` (`32` or `64`) through `split_waveguide_superblocks` and `build_waveguide_instruction_hazards` into `build_waveguide_memory_access(..., width_default=width)`, ensuring 8-byte (`64`-bit) ranges `[addr, addr + 7]` are enforced even when per-instruction `.width` attributes are omitted.

---

## 2. Live Mission Matrix & Telemetry (`C172`–`C175`)

| Mission | Claim (`#`) | Lean 4.36.0 Namespace (`AMB.SOLDepth5SoCWaveguideBridge`) | Physical / Waveguide Verification | Axioms (`sound` / `witness`) | Stage-A (`high`) | Stage-B (`low`) | Total Cost |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`L7`** | **`C172`** (`#206`) | `AMB.Lumina.ScratchpadRegFile2x2Bit` (`regfile_2x2bit.py`, `D = 4`) | `129` `LogosVM` ops, `16/16` cycles (`8` canonical + `8` `Neon`), **`98,800` RK4 steps** | `['propext']` / `[]` | `$0.1412` (`2` calls) | `$0.0170` (`1` call, `7.53s`) | **`$0.1582`** |
| **`L8`** | **`C173`** (`#207`) | `AMB.Lumina.Depth5LoadStoreSoC2Bit` (`load_store_soc_2bit.py`, `D = 5`) | `689` `LogosVM` ops, `41` encapsulated basins, `12/12` cycles, **`402,000` RK4 steps** | `['propext']` / `['propext']` | `$0.2854` (`2` calls) | `$0.0263` (`1` call, `9.52s`) | **`$0.3116`** |
| **`B1`** | **`C174`** (`#208`) | `AMB.Bridge.LuminaToWaveguideCompiler` (`sol_lumina_waveguide_bridge.py`) | `48` cross-target RK4 $\leftrightarrow$ Waveguide (`32b`/`64b`, `STRICT` & `AUTOTUNE`) cycles (`402,000` RK4 steps) + `32/32` `MicroALU2Bit` vectors | `['propext']` / `['propext']` | `$0.0539` (`2` calls) | `$0.0388` (`1` call, `12.93s`) | **`$0.0926`** |
| **`B2`** | **`C175`** (`#209`) | `AMB.Bridge.WaveguideMemoryAliasDisambiguation` (`sol_waveguide_memory_alias.py`) | Unstrided (`0..3`, `MAY_ALIAS`): `5` wavefronts vs Word-strided (`0,4,8,12`, `NO_ALIAS`): `2` wavefronts (**`2.50x` speedup**) | `['propext', 'Quot.sound']` / `[]` | `$0.0359` (`2` calls) | `$0.0518` (`2` calls, `18.42s`) | **`$0.0877`** |
| **Total** | **`209` Claims** | **`8` Constructive Declarations (`0` `Classical.choice`)** | **`902,800` Continuous RK4 Steps + `2.50x` Wavefront Compression** | **`0` `sorry`, `0` custom** | **`$0.5164`** (`0` trunc) | **`$0.1338`** (`0` trunc) | **`$0.6502`** |

---

## 3. Architectural & Mathematical Highlights

### 3.1 `Coding Library v5`: `Depth-4` Scratchpad RAM (`C172`) & `Depth-5` Load/Store SoC (`C173`)
- **`RegFile2x2BitAgent` (`components/regfile_2x2bit.py`, `D = 4`):** Composes `2 x accumulator_2bit` (`word0`, `word1`) with address-decoded write gates `we0 = we & (~waddr)`, `we1 = we & waddr` and `2 x multiplexer` (`rmux0`, `rmux1`) ordered synchronously after word updates for deterministic write-through readback.
- **`LoadStoreSoC2BitAgent` (`components/load_store_soc_2bit.py`, `D = 5`):** Composes `15 x multiplexer` (five 4-to-1 ROM fetch trees over `20` ROM basins for `(mem, op, b0, b1, jnz)`), `micro_alu_2bit`, `regfile_2x2bit`, `2 x multiplexer` (ALU vs RAM writeback), `accumulator_2bit`, and `program_counter_2bit` (`689` `LogosVM` micro-instructions, `41` private encapsulated attractor basins). Verified on continuous RK4 `SOLEngine` physics across the canonical `ADD 3 -> STORE [1] -> XOR 3 (clobber ACC=00) -> LOAD [1] (restore ACC=11 from RAM!) -> ADD 3 -> Freeze` program and `Neon`'s adversarial `XOR/LOAD/STORE/JNZ` program.

### 3.2 Cross-Target `Lumina -> SOL-WAVEGUIDE-RC2` Equivalence (`C174`) & Word-Strided Disambiguation (`C175`)
- **`sol_lumina_waveguide_bridge.py` (`C174`):** Lowers 5-bit `LoadStoreSoC2Bit` ROM programs (`compile_load_store_rom_to_waveguide`) and combinational `LogosVM` microprograms (`execute_combinational_logos_on_waveguide`) into word-strided (`addr = slot * max(1, width // 8)`) `WideWordProgramInstruction` streams. `AMB.Bridge.LuminaToWaveguideCompiler.lumina_to_waveguide_step_simulation_sound` proves step-by-step commuting-diagram simulation (`decodeWG (execWaveguideLowered rom runEn (encodeSoC s)) = stepLuminaSoC rom runEn s`) via `Nat.mod_mod` idempotency.
- **Word-Strided `NO_ALIAS` Disambiguation (`C175`):** `AMB.Bridge.WaveguideMemoryAliasDisambiguation.word_strided_no_alias_and_store_commute_sound` proves that while unstrided 4-byte accesses `[0, 3]` and `[1, 4]` overlap (`rangesOverlap 0 3 1 4 = true`), distinct 4-byte-strided slots `slot1 ≠ slot2` occupy strictly disjoint closed intervals `[4*slot1, 4*slot1 + 3]` (`strided4Overlap slot1 slot2 = false`), guaranteeing store-load non-interference and pointwise store commutativity (`5 -> 2` scoreboard wavefronts, `2.50x` speedup).
