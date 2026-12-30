# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Lumina -> Waveguide Cross-Target Verified Compiler Bridge (`v0.61.0`)
=========================================================================
Lowers:
  1) 4-slot 5-bit `(mem_en, op, b0, b1, jnz)` `LoadStoreSoC2Bit` stored-program
     ROM schedules (continuous RK4 `SOLEngine` Depth-5 SoC)
  2) Combinational `LuminaCompiler` `LogosVM` micro-instruction sequences
into word-strided (`addr = slot * max(1, width // 8)`) `SOL-WAVEGUIDE-RC2`
`WideWordProgramInstruction` control-memory programs with `NO_ALIAS` memory-range
disambiguation (`sol_waveguide_memory_alias.py`) and bit-exact architectural
state parity `(pc0, pc1, acc0, acc1, m0_0, m0_1, m1_0, m1_1)`.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Sequence, Tuple

from sol_waveguide_autotuning_policy import LOWEST_SIMULATED_CYCLES, STRICT_ONLY
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_memory_alias import (
    build_waveguide_memory_access,
    classify_waveguide_memory_alias,
    validate_waveguide_memory_reorder_safety,
)
from sol_wideword_computation_validation import WideWordProgramInstruction


def _b(v: Any) -> int:
    return 1 if int(v) != 0 else 0


def word_slot_to_waveguide_address(slot: int, width: int = 32) -> int:
    """
    Map logical word slot `slot >= 0` to a byte-aligned `WaveguideMemoryShard`
    address `slot * max(1, width // 8)` so distinct slots occupy disjoint byte
    ranges `[s*B, s*B + B - 1]` and classify as `NO_ALIAS` in `sol_waveguide_memory_alias`.
    """
    if int(slot) < 0:
        raise ValueError(f"Negative memory slot not allowed: {slot}")
    stride = max(1, int(width) // 8)
    return int(slot) * stride


def simulate_regfile_2x2bit_reference(
    steps: Sequence[Tuple[int, int, int, int, int]],
    init_m0: Tuple[int, int] = (0, 0),
    init_m1: Tuple[int, int] = (0, 0),
) -> List[Tuple[int, int, int, int, int, int]]:
    """
    Golden 2-Word x 2-Bit Scratchpad Register File transition model (`C172`):
      - inputs per cycle: `(we, waddr, wdata0, wdata1, raddr)`
      - outputs per cycle: `(rdata0, rdata1, m0_0', m0_1', m1_0', m1_1')`
      - synchronous write-through: write occurs first when `we == 1`, then `raddr` selects word `m0'` or `m1'`.
    """
    m0_0, m0_1 = _b(init_m0[0]), _b(init_m0[1])
    m1_0, m1_1 = _b(init_m1[0]), _b(init_m1[1])
    trace: List[Tuple[int, int, int, int, int, int]] = []
    for we, waddr, wd0, wd1, raddr in steps:
        we_b, wa_b, d0_b, d1_b, ra_b = _b(we), _b(waddr), _b(wd0), _b(wd1), _b(raddr)
        if we_b == 1:
            if wa_b == 0:
                m0_0, m0_1 = d0_b, d1_b
            else:
                m1_0, m1_1 = d0_b, d1_b
        rd0, rd1 = (m1_0, m1_1) if ra_b == 1 else (m0_0, m0_1)
        trace.append((rd0, rd1, m0_0, m0_1, m1_0, m1_1))
    return trace


def simulate_load_store_soc_2bit_reference(
    rom_words: Sequence[Tuple[int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    init_pc: Tuple[int, int] = (0, 0),
    init_acc: Tuple[int, int] = (0, 0),
    init_m0: Tuple[int, int] = (0, 0),
    init_m1: Tuple[int, int] = (0, 0),
) -> List[Tuple[int, int, int, int, int, int, int, int]]:
    """
    Golden 4-Slot x 5-Bit Stored-Program Load/Store 2-Bit SoC ISA model (`C173` & `C174`).
    Each ROM word `rom_words[idx]` is `(mem_en, op, b0, b1, jnz)` for `idx = 2*pc1 + pc0`:
      - `run_en == 0`: `(PC', ACC', M0', M1') = (PC, ACC, M0, M1)`
      - `run_en == 1` and `jnz == 1` (`JNZ (b1, b0)`):
          `ACC' = ACC`, `M0' = M0`, `M1' = M1`;
          `PC' = (b0, b1)` if `(acc0 | acc1) == 1` else `(PC + 1) mod 4`
      - `run_en == 1`, `jnz == 0`, `mem_en == 0` (ALU):
          if `op == 0` (`XOR`): `ACC' = ACC ^ (b0, b1)`
          if `op == 1` (`ADD`): `ACC' = (ACC + (2*b1 + b0)) mod 4`
          `M0' = M0`, `M1' = M1`, `PC' = (PC + 1) mod 4`
      - `run_en == 1`, `jnz == 0`, `mem_en == 1` (Scratchpad RAM):
          if `op == 1` (`STORE [b0]`): `RAM[b0]' = ACC`, `ACC' = ACC`
          if `op == 0` (`LOAD [b0]`):  `ACC' = RAM[b0]`, `RAM' = RAM`
          `PC' = (PC + 1) mod 4`
    Returns `(pc0', pc1', acc0', acc1', m0_0', m0_1', m1_0', m1_1')` after each cycle.
    """
    if len(rom_words) != 4:
        raise ValueError("LoadStoreSoC2Bit requires exactly 4 5-bit ROM words")
    norm_rom = [(_b(w[0]), _b(w[1]), _b(w[2]), _b(w[3]), _b(w[4])) for w in rom_words]
    pc0, pc1 = _b(init_pc[0]), _b(init_pc[1])
    acc0, acc1 = _b(init_acc[0]), _b(init_acc[1])
    m0_0, m0_1 = _b(init_m0[0]), _b(init_m0[1])
    m1_0, m1_1 = _b(init_m1[0]), _b(init_m1[1])

    out: List[Tuple[int, int, int, int, int, int, int, int]] = []
    for run_en in run_en_sequence:
        if _b(run_en) == 1:
            idx = 2 * pc1 + pc0
            mem_en, op, b0, b1, jnz = norm_rom[idx]
            nxt = (idx + 1) & 3
            next_pc0, next_pc1 = nxt & 1, (nxt >> 1) & 1

            if jnz == 1:
                if (acc0 | acc1) == 1:
                    pc0, pc1 = b0, b1
                else:
                    pc0, pc1 = next_pc0, next_pc1
            elif mem_en == 1:
                if op == 1:  # STORE [b0]
                    if b0 == 0:
                        m0_0, m0_1 = acc0, acc1
                    else:
                        m1_0, m1_1 = acc0, acc1
                else:  # LOAD [b0]
                    acc0, acc1 = (m0_0, m0_1) if b0 == 0 else (m1_0, m1_1)
                pc0, pc1 = next_pc0, next_pc1
            else:
                if op == 0:  # XOR
                    acc0, acc1 = acc0 ^ b0, acc1 ^ b1
                else:  # ADD mod 4
                    s = ((2 * acc1 + acc0) + (2 * b1 + b0)) & 3
                    acc0, acc1 = s & 1, (s >> 1) & 1
                pc0, pc1 = next_pc0, next_pc1

        out.append((pc0, pc1, acc0, acc1, m0_0, m0_1, m1_0, m1_1))
    return out


def compile_load_store_rom_to_waveguide(
    rom_words: Sequence[Tuple[int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    width: int = 32,
    init_pc: Tuple[int, int] = (0, 0),
    init_acc: Tuple[int, int] = (0, 0),
    init_m0: Tuple[int, int] = (0, 0),
    init_m1: Tuple[int, int] = (0, 0),
    snapshot_base_slot: int = 16,
) -> Tuple[List[Any], Dict[str, Any]]:
    """
    Compile a 4-slot 5-bit `LoadStoreSoC2Bit` ROM program and cycle-enable vector
    into a native `SOL-WAVEGUIDE-RC2` control-memory program (`WideWordProgramInstruction` + labels).

    Register ABI:
      - `R0`: 2-bit architectural `PC` (`0..3`)
      - `R1`: 2-bit architectural `ACC` (`0..3`)
      - `R2`: temporary / scratch ALU register
      - `R3`, `R4`: cached `RAM[0]` and `RAM[1]` snapshot readers
    Memory ABI (word-strided `addr = slot * max(1, width // 8)` for `NO_ALIAS` disambiguation!):
      - Slot `0` (`addr 0`): `RAM[0]` (`2*m0_1 + m0_0`)
      - Slot `1` (`addr stride`): `RAM[1]` (`2*m1_1 + m1_0`)
      - Slots `snapshot_base_slot + 4*c .. +3`: cycle-`c` architectural trace `(PC, ACC, RAM[0], RAM[1])`
    """
    if len(rom_words) != 4:
        raise ValueError("Expected 4 ROM slots for LoadStoreSoC2Bit lowering")
    norm_rom = [(_b(w[0]), _b(w[1]), _b(w[2]), _b(w[3]), _b(w[4])) for w in rom_words]

    addr_ram0 = word_slot_to_waveguide_address(0, width)
    addr_ram1 = word_slot_to_waveguide_address(1, width)

    pc_init_val = (2 * _b(init_pc[1])) + _b(init_pc[0])
    acc_init_val = (2 * _b(init_acc[1])) + _b(init_acc[0])
    m0_init_val = (2 * _b(init_m0[1])) + _b(init_m0[0])
    m1_init_val = (2 * _b(init_m1[1])) + _b(init_m1[0])

    prog: List[Any] = [
        WideWordProgramInstruction("LOAD_IMM", "R0", pc_init_val),
        WideWordProgramInstruction("LOAD_IMM", "R1", acc_init_val),
        WideWordProgramInstruction("LOAD_IMM", "R3", m0_init_val),
        WideWordProgramInstruction("LOAD_IMM", "R4", m1_init_val),
        WideWordProgramInstruction("STORE", "R3", addr_ram0),
        WideWordProgramInstruction("STORE", "R4", addr_ram1),
    ]

    snapshot_addrs: List[Tuple[int, int, int, int]] = []

    for cyc_idx, run_en in enumerate(run_en_sequence):
        en_b = _b(run_en)
        end_lbl = f"L_CYC_{cyc_idx}_SNAP"
        if en_b == 1:
            for slot_idx in range(4):
                prog.append(WideWordProgramInstruction("SUB", "R2", "R0", slot_idx))
                prog.append(WideWordProgramInstruction("JZ", f"L_CYC_{cyc_idx}_SLOT_{slot_idx}"))
            prog.append(WideWordProgramInstruction("JMP", end_lbl))

            for slot_idx, (mem_en, op, b0, b1, jnz) in enumerate(norm_rom):
                prog.append(f"L_CYC_{cyc_idx}_SLOT_{slot_idx}:")
                imm2 = (2 * b1) + b0
                next_pc = (slot_idx + 1) & 3

                if jnz == 1:
                    prog.append(WideWordProgramInstruction("AND", "R2", "R1", 3))
                    prog.append(WideWordProgramInstruction("JZ", f"L_CYC_{cyc_idx}_S{slot_idx}_FALL"))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", imm2))
                    prog.append(WideWordProgramInstruction("JMP", end_lbl))
                    prog.append(f"L_CYC_{cyc_idx}_S{slot_idx}_FALL:")
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", next_pc))
                    prog.append(WideWordProgramInstruction("JMP", end_lbl))
                elif mem_en == 1:
                    target_addr = addr_ram0 if b0 == 0 else addr_ram1
                    if op == 1:  # STORE [b0]
                        prog.append(WideWordProgramInstruction("STORE", "R1", target_addr))
                    else:  # LOAD [b0]
                        prog.append(WideWordProgramInstruction("LOAD", "R1", target_addr))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", next_pc))
                    prog.append(WideWordProgramInstruction("JMP", end_lbl))
                else:
                    if op == 0:  # XOR imm2
                        prog.append(WideWordProgramInstruction("XOR", "R1", "R1", imm2))
                    else:  # ADD imm2 mod 4
                        prog.append(WideWordProgramInstruction("ADD", "R1", "R1", imm2))
                        prog.append(WideWordProgramInstruction("AND", "R1", "R1", 3))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", next_pc))
                    prog.append(WideWordProgramInstruction("JMP", end_lbl))

        prog.append(f"{end_lbl}:")
        base_slot = snapshot_base_slot + (4 * cyc_idx)
        a_pc = word_slot_to_waveguide_address(base_slot, width)
        a_acc = word_slot_to_waveguide_address(base_slot + 1, width)
        a_m0 = word_slot_to_waveguide_address(base_slot + 2, width)
        a_m1 = word_slot_to_waveguide_address(base_slot + 3, width)
        snapshot_addrs.append((a_pc, a_acc, a_m0, a_m1))

        # Independent word-strided loads/stores (`NO_ALIAS`!) enable parallel wavefront compression!
        prog.append(WideWordProgramInstruction("LOAD", "R3", addr_ram0))
        prog.append(WideWordProgramInstruction("LOAD", "R4", addr_ram1))
        prog.append(WideWordProgramInstruction("STORE", "R0", a_pc))
        prog.append(WideWordProgramInstruction("STORE", "R1", a_acc))
        prog.append(WideWordProgramInstruction("STORE", "R3", a_m0))
        prog.append(WideWordProgramInstruction("STORE", "R4", a_m1))

    prog.append(WideWordProgramInstruction("HALT"))
    meta = {
        "width": width,
        "addr_ram0": addr_ram0,
        "addr_ram1": addr_ram1,
        "snapshot_addrs": snapshot_addrs,
        "instruction_items": len(prog),
    }
    return prog, meta


def execute_compiled_rom_on_waveguide(
    rom_words: Sequence[Tuple[int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    width: int = 32,
    autotune: bool = True,
) -> Dict[str, Any]:
    """
    Compile and execute a `LoadStoreSoC2Bit` ROM program on `SOL-WAVEGUIDE-RC2`,
    returning the cycle-by-cycle 8-bit `(pc0, pc1, acc0, acc1, m0_0, m0_1, m1_0, m1_1)` trace.
    """
    prog, meta = compile_load_store_rom_to_waveguide(rom_words, run_en_sequence, width=width)
    policy = LOWEST_SIMULATED_CYCLES if autotune else STRICT_ONLY
    cfg = WaveguideControlMemoryBridgeConfig(
        width=width,
        memory_slots=4096,
        enable_pipeline_compaction=autotune,
        enable_scoreboard_scheduling=autotune,
        enable_branch_predication=autotune,
        enable_memory_alias_analysis=True,
        enable_cost_model=True,
        enable_deterministic_autotuning=True,
        autotuning_policy=policy,
    )
    state = build_waveguide_control_memory_state(width=width, memory_slots=4096, config=cfg)
    report = execute_waveguide_control_memory_program(prog, state, cfg)
    if not report.success or not report.oracle_match:
        raise RuntimeError(
            f"Waveguide execution failed (success={report.success}, oracle_match={report.oracle_match}, mismatches={report.mismatches[:2]})"
        )

    trace: List[Tuple[int, int, int, int, int, int, int, int]] = []
    cells = state.memory.cells
    for a_pc, a_acc, a_m0, a_m1 in meta["snapshot_addrs"]:
        pc_v = int(cells.get(a_pc, 0)) & 3
        acc_v = int(cells.get(a_acc, 0)) & 3
        m0_v = int(cells.get(a_m0, 0)) & 3
        m1_v = int(cells.get(a_m1, 0)) & 3
        trace.append(
            (
                pc_v & 1,
                (pc_v >> 1) & 1,
                acc_v & 1,
                (acc_v >> 1) & 1,
                m0_v & 1,
                (m0_v >> 1) & 1,
                m1_v & 1,
                (m1_v >> 1) & 1,
            )
        )

    acc_ram0 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R1", meta["addr_ram0"]), 0, width)
    acc_ram1 = build_waveguide_memory_access(WideWordProgramInstruction("LOAD", "R1", meta["addr_ram1"]), 1, width)
    ram_alias = classify_waveguide_memory_alias(acc_ram0, acc_ram1)
    ram_reorder_safe = validate_waveguide_memory_reorder_safety(acc_ram0, acc_ram1)

    return {
        "width": width,
        "policy": policy,
        "oracle_match": report.oracle_match,
        "trace": trace,
        "trace_steps_count": len(report.trace_steps),
        "ram0_ram1_alias": ram_alias,
        "ram0_ram1_reorder_safe": ram_reorder_safe,
        "pass_manager_report": report.pass_manager_report,
    }


def execute_combinational_logos_on_waveguide(
    logos_program: Sequence[Any],
    basin_inputs: Mapping[str, int],
    output_basins: Sequence[str],
    *,
    width: int = 32,
) -> Dict[str, int]:
    """
    Lower a flat/hierarchical combinational `LogosVM` micro-program (`LOAD`, `STORE`,
    `NOT`, `AND_MS`, `OR_MS`, `XOR`) into a word-strided 1-bit masked Waveguide
    `WideWordProgramInstruction` sequence and execute it on `SOL-WAVEGUIDE-RC2`.
    """
    reg_map = {"A": "R1", "B": "R2", "C": "R3", "D": "R4"}
    all_basins: List[str] = sorted(
        set(basin_inputs.keys())
        | set(output_basins)
        | {
            str(inst.args[1])
            for inst in logos_program
            if inst.op.upper() in ("LOAD", "STORE") and len(inst.args) >= 2
        }
    )
    basin_addr = {b: word_slot_to_waveguide_address(idx, width) for idx, b in enumerate(all_basins)}

    wg_prog: List[Any] = []
    for b_name, bit_val in sorted(basin_inputs.items()):
        wg_prog.append(WideWordProgramInstruction("LOAD_IMM", "R10", _b(bit_val)))
        wg_prog.append(WideWordProgramInstruction("STORE", "R10", basin_addr[b_name]))

    for inst in logos_program:
        op = inst.op.upper()
        args = inst.args
        if op == "LOAD":
            wg_prog.append(WideWordProgramInstruction("LOAD", reg_map[str(args[0])], basin_addr[str(args[1])]))
        elif op == "STORE":
            wg_prog.append(WideWordProgramInstruction("STORE", reg_map[str(args[0])], basin_addr[str(args[1])]))
        elif op == "COPY":
            wg_prog.append(WideWordProgramInstruction("MOV", reg_map[str(args[1])], reg_map[str(args[0])]))
        elif op == "CLEAR":
            wg_prog.append(WideWordProgramInstruction("LOAD_IMM", reg_map[str(args[0])], 0))
        elif op == "NOT":
            dst_r = reg_map[str(args[0])]
            src_r = reg_map[str(args[1])] if len(args) >= 2 else reg_map["A"]
            wg_prog.append(WideWordProgramInstruction("XOR", dst_r, src_r, 1))
        elif op == "AND_MS":
            dst_r = reg_map[str(args[0])]
            src_a = dst_r if len(args) >= 2 else reg_map["A"]
            src_b = reg_map[str(args[1])] if len(args) >= 2 else reg_map["B"]
            wg_prog.append(WideWordProgramInstruction("AND", dst_r, src_a, src_b))
        elif op == "OR_MS":
            dst_r = reg_map[str(args[0])]
            src_a = dst_r if len(args) >= 2 else reg_map["A"]
            src_b = reg_map[str(args[1])] if len(args) >= 2 else reg_map["B"]
            wg_prog.append(WideWordProgramInstruction("OR", dst_r, src_a, src_b))
        elif op == "XOR":
            dst_r = reg_map[str(args[0])]
            src_a = dst_r if len(args) >= 2 else reg_map["A"]
            src_b = reg_map[str(args[1])] if len(args) >= 2 else reg_map["B"]
            wg_prog.append(WideWordProgramInstruction("XOR", dst_r, src_a, src_b))
        elif op in ("SETTLE", "NUDGE", "ASSERT_MASS"):
            continue
        else:
            raise ValueError(f"Unsupported combinational LogosVM op for Waveguide bridge: {op}")

    wg_prog.append(WideWordProgramInstruction("HALT"))
    cfg = WaveguideControlMemoryBridgeConfig(
        width=width,
        memory_slots=4096,
        enable_cost_model=True,
        enable_deterministic_autotuning=True,
        autotuning_policy=LOWEST_SIMULATED_CYCLES,
    )
    state = build_waveguide_control_memory_state(width=width, memory_slots=4096, config=cfg)
    rep = execute_waveguide_control_memory_program(wg_prog, state, cfg)
    if not rep.success or not rep.oracle_match:
        raise RuntimeError(f"Combinational Lumina->Waveguide execution failed: {rep.mismatches[:2]}")

    return {b: int(state.memory.cells.get(basin_addr[b], 0)) & 1 for b in output_basins}


# ---------------------------------------------------------------------------
# `v0.62.0`: `Depth-5` `4x2`-Bit RAM & `Depth-6` Pointer + Waveguide Co-Processor SoC Bridge
# ---------------------------------------------------------------------------


def waveguide_coprocessor_transform_2bit(val: int) -> int:
    """Deterministic 2-bit Waveguide co-processor kernel `f(x) = ((x + 1) ^ 2) & 3`."""
    return (((int(val) & 3) + 1) ^ 2) & 3


def simulate_regfile_4x2bit_reference(
    steps: Sequence[Tuple[int, int, int, int, int, int, int]],
    init_words: Tuple[int, int, int, int] = (0, 0, 0, 0),
) -> List[Tuple[int, int, int, int, int, int, int, int, int, int]]:
    """
    Golden 4-Word x 2-Bit Scratchpad Register File transition model (`D = 5`, `C178`):
      - inputs per cycle: `(we, waddr0, waddr1, wdata0, wdata1, raddr0, raddr1)`
      - outputs per cycle: `(rdata0, rdata1, m0_0, m0_1, m1_0, m1_1, m2_0, m2_1, m3_0, m3_1)`
    """
    mem = [int(w) & 3 for w in init_words]
    trace: List[Tuple[int, int, int, int, int, int, int, int, int, int]] = []
    for we, wa0, wa1, wd0, wd1, ra0, ra1 in steps:
        if _b(we) == 1:
            w_idx = (_b(wa1) << 1) | _b(wa0)
            mem[w_idx] = (_b(wd1) << 1) | _b(wd0)
        r_idx = (_b(ra1) << 1) | _b(ra0)
        rv = mem[r_idx]
        trace.append(
            (
                rv & 1,
                (rv >> 1) & 1,
                mem[0] & 1,
                (mem[0] >> 1) & 1,
                mem[1] & 1,
                (mem[1] >> 1) & 1,
                mem[2] & 1,
                (mem[2] >> 1) & 1,
                mem[3] & 1,
                (mem[3] >> 1) & 1,
            )
        )
    return trace


def simulate_depth6_pointer_soc_reference(
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    init_pc: int = 0,
    init_acc: int = 0,
    init_ptr: int = 0,
    init_ram: Tuple[int, int, int, int] = (0, 0, 0, 0),
    init_rx: int = 0,
) -> List[Tuple[int, ...]]:
    """
    Golden `Depth-6` Pointer-Indirect & Waveguide Co-Processor 2-Bit SoC ISA (`C178` & `C179`).
    Each 6-bit ROM slot `rom_words[pc]` is `(m0, m1, op, b0, b1, jnz)` where
    `mode = 2*m1 + m0` and `imm = 2*b1 + b0`:
      - `run_en == 0`: state `(PC, ACC, PTR, RAM[0..3])` frozen, `tx_valid = 0, tx = 0`
      - `jnz == 1`: `JNZ imm` (`PC' = imm` if `ACC != 0` else `(PC + 1) & 3`, `tx_valid = 0`)
      - `jnz == 0, mode == 0` (ALU): `op=0 -> ACC ^= imm`, `op=1 -> ACC = (ACC + imm) & 3`
      - `jnz == 0, mode == 1` (PTR): `op=0 -> PTR = imm` (`SETPTR`), `op=1 -> PTR = ACC` (`MOVPTR_ACC`)
      - `jnz == 0, mode == 2` (Indirect RAM): `op=1 -> RAM[PTR] = ACC` (`STORE_IND`), `op=0 -> ACC = RAM[PTR]` (`LOAD_IND`)
      - `jnz == 0, mode == 3` (Waveguide Channel I/O):
          * `op=1` (`CHAN_SEND`): `tx_valid = 1, tx = ACC`, attached Waveguide co-processor updates `rx' = f_coproc(ACC)` for subsequent `CHAN_RECV`
          * `op=0` (`CHAN_RECV`): `ACC' = rx`, `tx_valid = 0`
    Returns per-cycle 17-bit tuple:
      `(pc0, pc1, acc0, acc1, ptr0, ptr1, m0_0, m0_1, m1_0, m1_1, m2_0, m2_1, m3_0, m3_1, tx_valid, tx_d0, tx_d1)`.
    """
    if len(rom_words) != 4:
        raise ValueError(f"Expected 4 6-bit ROM slots, got {len(rom_words)}")
    norm_rom = [tuple(_b(x) for x in w) for w in rom_words]
    pc = int(init_pc) & 3
    acc = int(init_acc) & 3
    ptr = int(init_ptr) & 3
    ram = [int(x) & 3 for x in init_ram]
    rx_latched = int(init_rx) & 3
    trace: List[Tuple[int, ...]] = []

    for run_en in run_en_sequence:
        tx_valid = 0
        tx_val = 0
        if _b(run_en) == 1:
            m0, m1, op, b0, b1, jnz = norm_rom[pc]
            mode = (m1 << 1) | m0
            imm = (b1 << 1) | b0
            nxt_pc = (pc + 1) & 3
            if jnz == 1:
                pc = imm if acc != 0 else nxt_pc
            else:
                if mode == 0:
                    acc = ((acc + imm) & 3) if op == 1 else (acc ^ imm)
                elif mode == 1:
                    ptr = acc if op == 1 else imm
                elif mode == 2:
                    if op == 1:
                        ram[ptr] = acc
                    else:
                        acc = ram[ptr]
                else:
                    if op == 1:
                        tx_valid = 1
                        tx_val = acc
                    else:
                        acc = rx_latched
                pc = nxt_pc

        trace.append(
            (
                pc & 1,
                (pc >> 1) & 1,
                acc & 1,
                (acc >> 1) & 1,
                ptr & 1,
                (ptr >> 1) & 1,
                ram[0] & 1,
                (ram[0] >> 1) & 1,
                ram[1] & 1,
                (ram[1] >> 1) & 1,
                ram[2] & 1,
                (ram[2] >> 1) & 1,
                ram[3] & 1,
                (ram[3] >> 1) & 1,
                tx_valid,
                tx_val & 1,
                (tx_val >> 1) & 1,
            )
        )
        if tx_valid == 1:
            rx_latched = waveguide_coprocessor_transform_2bit(tx_val)

    return trace


def compile_depth6_pointer_soc_to_waveguide(
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    width: int = 32,
    init_pc: int = 0,
    init_acc: int = 0,
    init_ptr: int = 0,
    init_ram: Tuple[int, int, int, int] = (0, 0, 0, 0),
    init_rx: int = 0,
) -> Tuple[List[Any], Dict[str, Any]]:
    """
    Lower a `Depth-6` Pointer-Indirect & Co-Processor 6-bit stored-ROM schedule
    onto `SOL-WAVEGUIDE-RC2` using:
      - Register-indirect shifted memory operations (`SHL R9, R2, shift_bits` + `LOAD/STORE R1, R9`)
      - 8-Channel Micro-ISA v1 co-processor instructions (`WG_CHAN_SEND 0, R1` ->
        `WG_CHAN_ROUTE 1, 0, 1` -> `WG_CHAN_FENCE` -> `WG_CHAN_RECV R8, 1` -> ALU transform into `R7`)
      - Snapshot trace table starting at word slot 8 (`PC, ACC, PTR, RAM[0..3], TXV, TX`).
    """
    if len(rom_words) != 4:
        raise ValueError(f"Expected 4 6-bit ROM slots, got {len(rom_words)}")
    norm_rom = [tuple(_b(x) for x in w) for w in rom_words]
    stride = max(1, int(width) // 8)
    shift_bits = {1: 0, 2: 1, 4: 2, 8: 3}.get(stride, 2)
    ram_addrs = [word_slot_to_waveguide_address(i, width) for i in range(4)]
    snap_base_slot = 8

    prog: List[Any] = [
        WideWordProgramInstruction("LOAD_IMM", "R0", int(init_pc) & 3),   # PC
        WideWordProgramInstruction("LOAD_IMM", "R1", int(init_acc) & 3),  # ACC
        WideWordProgramInstruction("LOAD_IMM", "R2", int(init_ptr) & 3),  # PTR
        WideWordProgramInstruction("LOAD_IMM", "R5", 0),                  # TX_VALID
        WideWordProgramInstruction("LOAD_IMM", "R6", 0),                  # TX_VAL
        WideWordProgramInstruction("LOAD_IMM", "R7", int(init_rx) & 3),   # RX_LATCHED
    ]
    for slot_i in range(4):
        prog.append(WideWordProgramInstruction("LOAD_IMM", "R10", int(init_ram[slot_i]) & 3))
        prog.append(WideWordProgramInstruction("STORE", "R10", ram_addrs[slot_i]))

    for cyc_idx, run_en in enumerate(run_en_sequence):
        prog.append(WideWordProgramInstruction("LOAD_IMM", "R5", 0))
        prog.append(WideWordProgramInstruction("LOAD_IMM", "R6", 0))
        snap_lbl = f"L6_SNAP_{cyc_idx}"

        if _b(run_en) == 1:
            for slot_idx in range(4):
                prog.append(WideWordProgramInstruction("CMP", "R0", slot_idx))
                prog.append(WideWordProgramInstruction("JZ", f"L6_C{cyc_idx}_S{slot_idx}"))
            prog.append(WideWordProgramInstruction("JMP", snap_lbl))

            for slot_idx, (m0, m1, op, b0, b1, jnz) in enumerate(norm_rom):
                prog.append(f"L6_C{cyc_idx}_S{slot_idx}:")
                mode = (m1 << 1) | m0
                imm = (b1 << 1) | b0
                nxt_pc = (slot_idx + 1) & 3
                if jnz == 1:
                    tk_lbl = f"L6_C{cyc_idx}_S{slot_idx}_TK"
                    prog.append(WideWordProgramInstruction("CMP", "R1", 0))
                    prog.append(WideWordProgramInstruction("JNZ", tk_lbl))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                    prog.append(f"{tk_lbl}:")
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", imm))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                elif mode == 0:
                    if op == 1:
                        prog.append(WideWordProgramInstruction("ADD", "R1", "R1", imm))
                        prog.append(WideWordProgramInstruction("AND", "R1", "R1", 3))
                    else:
                        prog.append(WideWordProgramInstruction("XOR", "R1", "R1", imm))
                        prog.append(WideWordProgramInstruction("AND", "R1", "R1", 3))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                elif mode == 1:
                    if op == 1:
                        prog.append(WideWordProgramInstruction("MOV", "R2", "R1"))
                    else:
                        prog.append(WideWordProgramInstruction("LOAD_IMM", "R2", imm))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                elif mode == 2:
                    prog.append(WideWordProgramInstruction("SHL", "R9", "R2", shift_bits))
                    if op == 1:
                        prog.append(WideWordProgramInstruction("STORE", "R1", "R9"))
                    else:
                        prog.append(WideWordProgramInstruction("LOAD", "R1", "R9"))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                else:
                    if op == 1:
                        # Outbound co-processor offload over 8-channel Waveguide fabric!
                        prog.append(WideWordProgramInstruction("LOAD_IMM", "R5", 1))
                        prog.append(WideWordProgramInstruction("MOV", "R6", "R1"))
                        prog.append(WideWordProgramInstruction("WG_CHAN_SEND", 0, "R1"))
                        prog.append(WideWordProgramInstruction("WG_CHAN_ROUTE", 1, 0, 1))
                        prog.append(WideWordProgramInstruction("WG_CHAN_FENCE"))
                        prog.append(WideWordProgramInstruction("WG_CHAN_RECV", "R8", 1))
                        prog.append(WideWordProgramInstruction("ADD", "R8", "R8", 1))
                        prog.append(WideWordProgramInstruction("XOR", "R8", "R8", 2))
                        prog.append(WideWordProgramInstruction("AND", "R7", "R8", 3))
                    else:
                        prog.append(WideWordProgramInstruction("MOV", "R1", "R7"))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))

        prog.append(f"{snap_lbl}:")
        base_s = snap_base_slot + 9 * cyc_idx
        prog.append(WideWordProgramInstruction("STORE", "R0", word_slot_to_waveguide_address(base_s + 0, width)))
        prog.append(WideWordProgramInstruction("STORE", "R1", word_slot_to_waveguide_address(base_s + 1, width)))
        prog.append(WideWordProgramInstruction("STORE", "R2", word_slot_to_waveguide_address(base_s + 2, width)))
        for k_ram in range(4):
            prog.append(WideWordProgramInstruction("LOAD", "R11", ram_addrs[k_ram]))
            prog.append(
                WideWordProgramInstruction("STORE", "R11", word_slot_to_waveguide_address(base_s + 3 + k_ram, width))
            )
        prog.append(WideWordProgramInstruction("STORE", "R5", word_slot_to_waveguide_address(base_s + 7, width)))
        prog.append(WideWordProgramInstruction("STORE", "R6", word_slot_to_waveguide_address(base_s + 8, width)))

    prog.append(WideWordProgramInstruction("HALT"))
    return prog, {
        "width": width,
        "stride": stride,
        "ram_addrs": ram_addrs,
        "snap_base_slot": snap_base_slot,
        "cycles": len(run_en_sequence),
    }


def execute_depth6_pointer_soc_on_waveguide(
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    width: int = 32,
    autotune: bool = True,
) -> Dict[str, Any]:
    """Compile and execute a `Depth-6` Pointer/Co-Processor ROM program on `SOL-WAVEGUIDE-RC2`."""
    prog, meta = compile_depth6_pointer_soc_to_waveguide(rom_words, run_en_sequence, width=width)
    policy = LOWEST_SIMULATED_CYCLES if autotune else STRICT_ONLY
    cfg = WaveguideControlMemoryBridgeConfig(
        width=width,
        memory_slots=4096,
        enable_micro_isa_v1_candidates=True,
        enable_waveguide_channel_state=True,
        enable_channel_independence_analysis=autotune,
        enable_pipeline_compaction=autotune,
        enable_scoreboard_scheduling=autotune,
        enable_branch_predication=autotune,
        enable_memory_alias_analysis=autotune,
        enable_cost_model=autotune,
        enable_deterministic_autotuning=autotune,
        autotuning_policy=(LOWEST_SIMULATED_CYCLES if autotune else None),
    )
    state = build_waveguide_control_memory_state(width=width, memory_slots=4096, config=cfg)
    rep = execute_waveguide_control_memory_program(prog, state, cfg)
    if not rep.success or not rep.oracle_match:
        raise RuntimeError(f"Depth-6 Waveguide execution failed (width={width}, policy={policy}): {rep.mismatches[:2]}")

    trace: List[Tuple[int, ...]] = []
    cells = state.memory.cells
    for cyc_idx in range(meta["cycles"]):
        bs = meta["snap_base_slot"] + 9 * cyc_idx
        pc_v = int(cells.get(word_slot_to_waveguide_address(bs + 0, width), 0)) & 3
        ac_v = int(cells.get(word_slot_to_waveguide_address(bs + 1, width), 0)) & 3
        pt_v = int(cells.get(word_slot_to_waveguide_address(bs + 2, width), 0)) & 3
        rm_v = [int(cells.get(word_slot_to_waveguide_address(bs + 3 + j, width), 0)) & 3 for j in range(4)]
        tx_f = int(cells.get(word_slot_to_waveguide_address(bs + 7, width), 0)) & 1
        tx_v = int(cells.get(word_slot_to_waveguide_address(bs + 8, width), 0)) & 3
        trace.append(
            (
                pc_v & 1,
                (pc_v >> 1) & 1,
                ac_v & 1,
                (ac_v >> 1) & 1,
                pt_v & 1,
                (pt_v >> 1) & 1,
                rm_v[0] & 1,
                (rm_v[0] >> 1) & 1,
                rm_v[1] & 1,
                (rm_v[1] >> 1) & 1,
                rm_v[2] & 1,
                (rm_v[2] >> 1) & 1,
                rm_v[3] & 1,
                (rm_v[3] >> 1) & 1,
                tx_f,
                tx_v & 1,
                (tx_v >> 1) & 1,
            )
        )

    return {
        "width": width,
        "policy": policy,
        "oracle_match": rep.oracle_match,
        "trace": trace,
        "channel_state": state.channel_state,
    }


# ---------------------------------------------------------------------------
# `v0.64.0`: `Depth-7` Autonomous On-Manifold Co-Processor 2-Bit SoC (`C183`)
# ---------------------------------------------------------------------------


def simulate_depth7_autonomous_coprocessor_soc_reference(
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    init_pc: int = 0,
    init_acc: int = 0,
    init_ptr: int = 0,
    init_ram: Tuple[int, int, int, int] = (0, 0, 0, 0),
    init_rx: int = 0,
) -> List[Tuple[int, ...]]:
    """
    Golden `Depth-7` Autonomous On-Manifold Co-Processor 2-Bit SoC ISA (`C183`).
    Eliminates external Python channel feedback: `AutonomousCoprocessorSoC2BitAgent` (`D = 7`)
    composes `pointer_coprocessor_soc_2bit` (`D = 6`), `half_adder` (`D = 1`), and
    `accumulator_2bit` (`D = 3`) so that:
      - `CHAN_RECV` (`mode=3, op=0`) loads the previously latched on-manifold `RXQ` into `ACC`,
        keeping `tx_valid = 0` and holding `RXQ` unchanged.
      - `CHAN_SEND` (`mode=3, op=1`) asserts `tx_valid = 1, tx = ACC` and synchronously latches
        the on-manifold co-processor response `RXQ' = ((ACC + 1) ^ 2) & 3` at the end of the cycle.
      - All non-`CHAN_SEND` cycles (`run_en == 0`, `JNZ`, ALU, PTR, RAM, `CHAN_RECV`) hold `RXQ' = RXQ`.
    Returns per-cycle 19-bit tuple:
      `(pc0, pc1, acc0, acc1, ptr0, ptr1, m0_0, m0_1, m1_0, m1_1, m2_0, m2_1, m3_0, m3_1, rx_q0, rx_q1, tx_valid, tx_d0, tx_d1)`.
    """
    if len(rom_words) != 4:
        raise ValueError(f"Expected 4 6-bit ROM slots, got {len(rom_words)}")
    norm_rom = [tuple(_b(x) for x in w) for w in rom_words]
    pc = int(init_pc) & 3
    acc = int(init_acc) & 3
    ptr = int(init_ptr) & 3
    ram = [int(x) & 3 for x in init_ram]
    rx_q = int(init_rx) & 3
    trace: List[Tuple[int, ...]] = []

    for run_en in run_en_sequence:
        tx_valid = 0
        tx_val = 0
        if _b(run_en) == 1:
            m0, m1, op, b0, b1, jnz = norm_rom[pc]
            mode = (m1 << 1) | m0
            imm = (b1 << 1) | b0
            nxt_pc = (pc + 1) & 3
            if jnz == 1:
                pc = imm if acc != 0 else nxt_pc
            else:
                if mode == 0:
                    acc = ((acc + imm) & 3) if op == 1 else (acc ^ imm)
                elif mode == 1:
                    ptr = acc if op == 1 else imm
                elif mode == 2:
                    if op == 1:
                        ram[ptr] = acc
                    else:
                        acc = ram[ptr]
                else:
                    if op == 1:
                        tx_valid = 1
                        tx_val = acc
                    else:
                        acc = rx_q
                pc = nxt_pc

        if tx_valid == 1:
            rx_q = waveguide_coprocessor_transform_2bit(tx_val)

        trace.append(
            (
                pc & 1,
                (pc >> 1) & 1,
                acc & 1,
                (acc >> 1) & 1,
                ptr & 1,
                (ptr >> 1) & 1,
                ram[0] & 1,
                (ram[0] >> 1) & 1,
                ram[1] & 1,
                (ram[1] >> 1) & 1,
                ram[2] & 1,
                (ram[2] >> 1) & 1,
                ram[3] & 1,
                (ram[3] >> 1) & 1,
                rx_q & 1,
                (rx_q >> 1) & 1,
                tx_valid,
                tx_val & 1,
                (tx_val >> 1) & 1,
            )
        )

    return trace


simulate_depth7_autonomous_soc_reference = simulate_depth7_autonomous_coprocessor_soc_reference


def compile_depth7_autonomous_soc_rom_to_waveguide(
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    width: int = 32,
    init_pc: int = 0,
    init_acc: int = 0,
    init_ptr: int = 0,
    init_ram: Tuple[int, int, int, int] = (0, 0, 0, 0),
    init_rx: int = 0,
) -> Tuple[List[Any], Dict[str, Any]]:
    """
    Lower a `Depth-7` Autonomous On-Manifold Co-Processor 6-bit stored-ROM schedule
    onto `SOL-WAVEGUIDE-RC2` (`32`-bit or `64`-bit) using:
      - Persistent architectural `RXQ` register `R8` initialized to `init_rx & 3`
      - 8-channel Micro-ISA v1 co-processor loop (`WG_CHAN_SEND 0, R1` ->
        `WG_CHAN_ROUTE 1, 0, 1` -> `WG_CHAN_FENCE` -> `WG_CHAN_RECV R9, 1` ->
        `ADD/XOR/AND` into `R8`)
      - Word-strided `NO_ALIAS` 10-slot per-cycle snapshot table starting at word slot 8
        (`PC, ACC, PTR, RAM[0..3], RXQ, TXV, TX`).
    """
    if len(rom_words) != 4:
        raise ValueError(f"Expected 4 6-bit ROM slots, got {len(rom_words)}")
    norm_rom = [tuple(_b(x) for x in w) for w in rom_words]
    stride = max(1, int(width) // 8)
    shift_bits = {1: 0, 2: 1, 4: 2, 8: 3}.get(stride, 2)
    ram_addrs = [word_slot_to_waveguide_address(i, width) for i in range(4)]
    snap_base_slot = 8

    prog: List[Any] = [
        WideWordProgramInstruction("LOAD_IMM", "R0", int(init_pc) & 3),   # PC
        WideWordProgramInstruction("LOAD_IMM", "R1", int(init_acc) & 3),  # ACC
        WideWordProgramInstruction("LOAD_IMM", "R2", int(init_ptr) & 3),  # PTR
        WideWordProgramInstruction("LOAD_IMM", "R5", 0),                  # TX_VALID
        WideWordProgramInstruction("LOAD_IMM", "R6", 0),                  # TX_VAL
        WideWordProgramInstruction("LOAD_IMM", "R8", int(init_rx) & 3),   # RXQ (persistent on-manifold latch)
    ]
    for slot_i in range(4):
        prog.append(WideWordProgramInstruction("LOAD_IMM", "R10", int(init_ram[slot_i]) & 3))
        prog.append(WideWordProgramInstruction("STORE", "R10", ram_addrs[slot_i]))

    for cyc_idx, run_en in enumerate(run_en_sequence):
        prog.append(WideWordProgramInstruction("LOAD_IMM", "R5", 0))
        prog.append(WideWordProgramInstruction("LOAD_IMM", "R6", 0))
        snap_lbl = f"L7_SNAP_{cyc_idx}"

        if _b(run_en) == 1:
            for slot_idx in range(4):
                prog.append(WideWordProgramInstruction("CMP", "R0", slot_idx))
                prog.append(WideWordProgramInstruction("JZ", f"L7_C{cyc_idx}_S{slot_idx}"))
            prog.append(WideWordProgramInstruction("JMP", snap_lbl))

            for slot_idx, (m0, m1, op, b0, b1, jnz) in enumerate(norm_rom):
                prog.append(f"L7_C{cyc_idx}_S{slot_idx}:")
                mode = (m1 << 1) | m0
                imm = (b1 << 1) | b0
                nxt_pc = (slot_idx + 1) & 3
                if jnz == 1:
                    tk_lbl = f"L7_C{cyc_idx}_S{slot_idx}_TK"
                    prog.append(WideWordProgramInstruction("CMP", "R1", 0))
                    prog.append(WideWordProgramInstruction("JNZ", tk_lbl))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                    prog.append(f"{tk_lbl}:")
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", imm))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                elif mode == 0:
                    if op == 1:
                        prog.append(WideWordProgramInstruction("ADD", "R1", "R1", imm))
                        prog.append(WideWordProgramInstruction("AND", "R1", "R1", 3))
                    else:
                        prog.append(WideWordProgramInstruction("XOR", "R1", "R1", imm))
                        prog.append(WideWordProgramInstruction("AND", "R1", "R1", 3))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                elif mode == 1:
                    if op == 1:
                        prog.append(WideWordProgramInstruction("MOV", "R2", "R1"))
                    else:
                        prog.append(WideWordProgramInstruction("LOAD_IMM", "R2", imm))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                elif mode == 2:
                    prog.append(WideWordProgramInstruction("SHL", "R7", "R2", shift_bits))
                    if op == 1:
                        prog.append(WideWordProgramInstruction("STORE", "R1", "R7"))
                    else:
                        prog.append(WideWordProgramInstruction("LOAD", "R1", "R7"))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))
                else:
                    if op == 1:
                        prog.append(WideWordProgramInstruction("LOAD_IMM", "R5", 1))
                        prog.append(WideWordProgramInstruction("MOV", "R6", "R1"))
                        prog.append(WideWordProgramInstruction("WG_CHAN_SEND", 0, "R1"))
                        prog.append(WideWordProgramInstruction("WG_CHAN_ROUTE", 1, 0, 1))
                        prog.append(WideWordProgramInstruction("WG_CHAN_FENCE"))
                        prog.append(WideWordProgramInstruction("WG_CHAN_RECV", "R9", 1))
                        prog.append(WideWordProgramInstruction("ADD", "R9", "R9", 1))
                        prog.append(WideWordProgramInstruction("XOR", "R9", "R9", 2))
                        prog.append(WideWordProgramInstruction("AND", "R8", "R9", 3))
                    else:
                        prog.append(WideWordProgramInstruction("MOV", "R1", "R8"))
                    prog.append(WideWordProgramInstruction("LOAD_IMM", "R0", nxt_pc))
                    prog.append(WideWordProgramInstruction("JMP", snap_lbl))

        prog.append(f"{snap_lbl}:")
        base_s = snap_base_slot + 10 * cyc_idx
        prog.append(WideWordProgramInstruction("STORE", "R0", word_slot_to_waveguide_address(base_s + 0, width)))
        prog.append(WideWordProgramInstruction("STORE", "R1", word_slot_to_waveguide_address(base_s + 1, width)))
        prog.append(WideWordProgramInstruction("STORE", "R2", word_slot_to_waveguide_address(base_s + 2, width)))
        for k_ram in range(4):
            prog.append(WideWordProgramInstruction("LOAD", "R11", ram_addrs[k_ram]))
            prog.append(
                WideWordProgramInstruction("STORE", "R11", word_slot_to_waveguide_address(base_s + 3 + k_ram, width))
            )
        prog.append(WideWordProgramInstruction("STORE", "R8", word_slot_to_waveguide_address(base_s + 7, width)))
        prog.append(WideWordProgramInstruction("STORE", "R5", word_slot_to_waveguide_address(base_s + 8, width)))
        prog.append(WideWordProgramInstruction("STORE", "R6", word_slot_to_waveguide_address(base_s + 9, width)))

    prog.append(WideWordProgramInstruction("HALT"))
    return prog, {
        "width": width,
        "stride": stride,
        "ram_addrs": ram_addrs,
        "snap_base_slot": snap_base_slot,
        "cycles": len(run_en_sequence),
    }


compile_depth7_autonomous_soc_to_waveguide = compile_depth7_autonomous_soc_rom_to_waveguide


def execute_depth7_autonomous_soc_on_waveguide(
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    width: int = 32,
    autotune: bool = True,
    init_pc: int = 0,
    init_acc: int = 0,
    init_ptr: int = 0,
    init_ram: Tuple[int, int, int, int] = (0, 0, 0, 0),
    init_rx: int = 0,
) -> Dict[str, Any]:
    """Compile and execute a `Depth-7` Autonomous Co-Processor ROM program on `SOL-WAVEGUIDE-RC2`."""
    prog, meta = compile_depth7_autonomous_soc_rom_to_waveguide(
        rom_words,
        run_en_sequence,
        width=width,
        init_pc=init_pc,
        init_acc=init_acc,
        init_ptr=init_ptr,
        init_ram=init_ram,
        init_rx=init_rx,
    )
    policy = LOWEST_SIMULATED_CYCLES if autotune else STRICT_ONLY
    cfg = WaveguideControlMemoryBridgeConfig(
        width=width,
        memory_slots=4096,
        enable_micro_isa_v1_candidates=True,
        enable_waveguide_channel_state=True,
        enable_channel_independence_analysis=autotune,
        enable_pipeline_compaction=autotune,
        enable_scoreboard_scheduling=autotune,
        enable_branch_predication=autotune,
        enable_memory_alias_analysis=autotune,
        enable_cost_model=autotune,
        enable_deterministic_autotuning=autotune,
        autotuning_policy=(LOWEST_SIMULATED_CYCLES if autotune else None),
    )
    state = build_waveguide_control_memory_state(width=width, memory_slots=4096, config=cfg)
    rep = execute_waveguide_control_memory_program(prog, state, cfg)
    if not rep.success or not rep.oracle_match:
        raise RuntimeError(f"Depth-7 Waveguide execution failed (width={width}, policy={policy}): {rep.mismatches[:2]}")

    trace: List[Tuple[int, ...]] = []
    cells = state.memory.cells
    for cyc_idx in range(meta["cycles"]):
        bs = meta["snap_base_slot"] + 10 * cyc_idx
        pc_v = int(cells.get(word_slot_to_waveguide_address(bs + 0, width), 0)) & 3
        ac_v = int(cells.get(word_slot_to_waveguide_address(bs + 1, width), 0)) & 3
        pt_v = int(cells.get(word_slot_to_waveguide_address(bs + 2, width), 0)) & 3
        rm_v = [int(cells.get(word_slot_to_waveguide_address(bs + 3 + j, width), 0)) & 3 for j in range(4)]
        rx_v = int(cells.get(word_slot_to_waveguide_address(bs + 7, width), 0)) & 3
        tx_f = int(cells.get(word_slot_to_waveguide_address(bs + 8, width), 0)) & 1
        tx_v = int(cells.get(word_slot_to_waveguide_address(bs + 9, width), 0)) & 3
        trace.append(
            (
                pc_v & 1,
                (pc_v >> 1) & 1,
                ac_v & 1,
                (ac_v >> 1) & 1,
                pt_v & 1,
                (pt_v >> 1) & 1,
                rm_v[0] & 1,
                (rm_v[0] >> 1) & 1,
                rm_v[1] & 1,
                (rm_v[1] >> 1) & 1,
                rm_v[2] & 1,
                (rm_v[2] >> 1) & 1,
                rm_v[3] & 1,
                (rm_v[3] >> 1) & 1,
                rx_v & 1,
                (rx_v >> 1) & 1,
                tx_f,
                tx_v & 1,
                (tx_v >> 1) & 1,
            )
        )

    acc_ram0 = build_waveguide_memory_access(
        WideWordProgramInstruction("STORE", "R1", meta["ram_addrs"][0]), 0, width
    )
    acc_ram1 = build_waveguide_memory_access(
        WideWordProgramInstruction("LOAD", "R1", meta["ram_addrs"][1]), 1, width
    )
    ram0_ram1_alias = classify_waveguide_memory_alias(acc_ram0, acc_ram1)

    return {
        "width": width,
        "policy": policy,
        "oracle_match": rep.oracle_match,
        "ram0_ram1_alias": ram0_ram1_alias,
        "trace": trace,
        "channel_state": state.channel_state,
    }
