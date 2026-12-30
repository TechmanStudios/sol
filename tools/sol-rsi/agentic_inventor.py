#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL RSI Agentic Code Inventor
===============================
An LLM-driven agent that autonomously designs, compiles, tests, and recursively
optimizes Lumina code running on the SOL substrate.
"""

import sys
import os
import json
import argparse
from pathlib import Path
from typing import Dict, Any, List, Tuple

# Resolve paths
sol_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(sol_root))
sys.path.insert(0, str(sol_root / "scratch"))
sys.path.insert(0, str(sol_root / "tools" / "sol-llm"))

from lumina_compiler import LuminaCompiler, LuminaAgent
from client import SolLLM
from hybrid_subsystem_framework import (
    UniversalManifold, SemanticManifold, ProcessingManifold,
    ManifoldGroup, Instruction, MicroInstructionSequencer
)
from test_logos_vm import LogosVM

# ---------------------------------------------------------------------------
# Monkey-patching the Sequencer to support Lumina custom instructions
# ---------------------------------------------------------------------------

original_execute = MicroInstructionSequencer.execute_instruction

def patched_execute_instruction(self, inst: Instruction):
    op = inst.op.upper()
    if op == "NUDGE":
        basin_name, amount = inst.args[0], inst.args[1]
        basin = self.group.semantic.basins[basin_name]
        hub = self.group.get_node(basin.hub_id)
        hub["rho"] += amount
    elif op == "SETTLE":
        steps = inst.args[0]
        for _ in range(steps):
            self.group.step(self.dt)
            self.record_telemetry()
    elif op == "ASSERT_MASS":
        reg, min_mass = inst.args[0], inst.args[1]
        bat_node = self.group.get_node(f"S_R{reg}_B")
        host_node = self.group.get_node(f"S_R{reg}")
        current_mass = host_node["rho"] + bat_node["rho"]
        if current_mass < min_mass:
            raise AssertionError(f"Mass preservation failure on Register {reg}: expected >= {min_mass}, got {current_mass}")
    else:
        original_execute(self, inst)

MicroInstructionSequencer.execute_instruction = patched_execute_instruction

# ---------------------------------------------------------------------------
# Task Definitions & Validation
# ---------------------------------------------------------------------------

TASKS = {
    "xor_gate": {
        "inputs": {"x": "Basin_A", "y": "Basin_B"},
        "outputs": {"z": "Basin_SUM"},
        "input_space": [(0, 0), (1, 0), (0, 1), (1, 1)],
        "expected_fn": lambda x, y: (x ^ y,),
        "verify_fn": lambda got, exp: got[0] == exp[0],
        "basins_def": [("Basin_A", 0), ("Basin_B", 10), ("Basin_SUM", 20)]
    },
    "half_adder": {
        "inputs": {"x": "Basin_A", "y": "Basin_B"},
        "outputs": {"sum": "Basin_SUM", "cout": "Basin_Cout"},
        "input_space": [(0, 0), (1, 0), (0, 1), (1, 1)],
        "expected_fn": lambda x, y: (x ^ y, x & y),
        "verify_fn": lambda got, exp: got[0] == exp[0] and got[1] == exp[1],
        "basins_def": [("Basin_A", 0), ("Basin_B", 10), ("Basin_SUM", 20), ("Basin_Cout", 30)]
    },
    "full_adder": {
        "inputs": {"x": "Basin_A", "y": "Basin_B", "cin": "Basin_Cin"},
        "outputs": {"sum": "Basin_SUM", "cout": "Basin_Cout"},
        "input_space": [
            (0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
            (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)
        ],
        "expected_fn": lambda x, y, cin: (x ^ y ^ cin, (x & y) | (cin & (x ^ y))),
        "verify_fn": lambda got, exp: got[0] == exp[0] and got[1] == exp[1],
        "basins_def": [("Basin_A", 0), ("Basin_B", 10), ("Basin_Cin", 20), ("Basin_SUM", 30), ("Basin_Cout", 40)]
    },
    "multiplexer": {
        "inputs": {"a": "Basin_A", "b": "Basin_B", "sel": "Basin_Sel"},
        "outputs": {"out": "Basin_Out"},
        "input_space": [
            (0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
            (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)
        ],
        "expected_fn": lambda a, b, sel: (b if sel else a,),
        "verify_fn": lambda got, exp: got[0] == exp[0],
        "basins_def": [("Basin_A", 0), ("Basin_B", 10), ("Basin_Sel", 20), ("Basin_Out", 30)]
    },
    "sr_latch": {
        "inputs": {"s": "Basin_S", "r": "Basin_R"},
        "outputs": {"q": "Basin_Q", "qbar": "Basin_Qbar"},
        "is_sequential": True,
        "sequence": [
            # ((s, r), (expected_q, expected_qbar))
            ((1, 0), (1, 0)),  # Set -> Q=1, Qbar=0
            ((0, 0), (1, 0)),  # Hold (Memory) -> Q=1, Qbar=0
            ((0, 1), (0, 1)),  # Reset -> Q=0, Qbar=1
            ((0, 0), (0, 1))   # Hold (Memory) -> Q=0, Qbar=1
        ],
        "basins_def": [("Basin_S", 0), ("Basin_R", 10), ("Basin_Q", 20), ("Basin_Qbar", 30)]
    },
    "ripple_adder_2bit": {
        "inputs": {"a0": "Basin_A0", "b0": "Basin_B0", "a1": "Basin_A1", "b1": "Basin_B1"},
        "outputs": {"s0": "Basin_S0", "c0": "Basin_C0", "s1": "Basin_S1", "cout": "Basin_Cout"},
        "verify_outputs": ("s0", "s1", "cout"),
        "input_space": [
            (a0, b0, a1, b1)
            for a1 in (0, 1)
            for a0 in (0, 1)
            for b1 in (0, 1)
            for b0 in (0, 1)
        ],
        "expected_fn": lambda a0, b0, a1, b1: (
            (a0 + b0) & 1,
            ((a1 + b1 + ((a0 + b0) >> 1)) & 1),
            ((a1 + b1 + ((a0 + b0) >> 1)) >> 1) & 1,
        ),
        "verify_fn": lambda got, exp: tuple(got) == tuple(exp),
        "basins_def": [
            ("Basin_A0", 0),
            ("Basin_B0", 10),
            ("Basin_A1", 20),
            ("Basin_B1", 30),
            ("Basin_S0", 40),
            ("Basin_C0", 50),
            ("Basin_S1", 60),
            ("Basin_Cout", 70),
        ],
    },
    "gated_d_latch": {
        "inputs": {"d": "Basin_D", "en": "Basin_EN"},
        "outputs": {"q": "Basin_Q", "qbar": "Basin_Qbar"},
        "is_sequential": True,
        "sequence": [
            ((1, 1), (1, 0)),  # Enable=1, D=1 -> Write Q=1, Qbar=0
            ((0, 0), (1, 0)),  # Enable=0, D=0 -> Hold Q=1 (immune to D=0!)
            ((1, 0), (1, 0)),  # Enable=0, D=1 -> Hold Q=1
            ((0, 1), (0, 1)),  # Enable=1, D=0 -> Write Q=0, Qbar=1
            ((1, 0), (0, 1)),  # Enable=0, D=1 -> Hold Q=0 (immune to D=1!)
            ((0, 0), (0, 1)),  # Enable=0, D=0 -> Hold Q=0
        ],
        "basins_def": [("Basin_D", 0), ("Basin_EN", 10), ("Basin_Q", 20), ("Basin_Qbar", 30)],
    },
    "micro_alu_2bit": {
        "inputs": {
            "op": "Basin_OP",
            "a0": "Basin_A0",
            "b0": "Basin_B0",
            "a1": "Basin_A1",
            "b1": "Basin_B1",
        },
        "outputs": {
            "xor0": "Basin_XOR0",
            "xor1": "Basin_XOR1",
            "add_s0": "Basin_AddS0",
            "add_c0": "Basin_AddC0",
            "add_s1": "Basin_AddS1",
            "add_cout": "Basin_AddCout",
            "y0": "Basin_Y0",
            "y1": "Basin_Y1",
            "cout": "Basin_Cout",
        },
        "verify_outputs": ("y0", "y1", "cout"),
        "input_space": [
            (op, a0, b0, a1, b1)
            for op in (0, 1)
            for a1 in (0, 1)
            for a0 in (0, 1)
            for b1 in (0, 1)
            for b0 in (0, 1)
        ],
        "expected_fn": lambda op, a0, b0, a1, b1: (
            ((a0 ^ b0), (a1 ^ b1), 0)
            if op == 0
            else (
                (a0 + b0) & 1,
                (a1 + b1 + ((a0 + b0) >> 1)) & 1,
                ((a1 + b1 + ((a0 + b0) >> 1)) >> 1) & 1,
            )
        ),
        "verify_fn": lambda got, exp: tuple(got) == tuple(exp),
        "basins_def": [
            ("Basin_OP", 0),
            ("Basin_A0", 10),
            ("Basin_B0", 20),
            ("Basin_A1", 30),
            ("Basin_B1", 40),
            ("Basin_XOR0", 50),
            ("Basin_XOR1", 60),
            ("Basin_AddS0", 70),
            ("Basin_AddC0", 80),
            ("Basin_AddS1", 90),
            ("Basin_AddCout", 100),
            ("Basin_Y0", 110),
            ("Basin_Y1", 120),
            ("Basin_Cout", 130),
        ],
    },
    "accumulator_2bit": {
        "inputs": {"d0": "Basin_D0", "d1": "Basin_D1", "en": "Basin_EN"},
        "outputs": {"q0": "Basin_Q0", "q0bar": "Basin_Q0bar", "q1": "Basin_Q1", "q1bar": "Basin_Q1bar"},
        "is_sequential": True,
        "sequence": [
            ((1, 0, 1), (1, 0, 0, 1)),  # Load 01 (d0=1, d1=0, en=1) -> Q=01
            ((0, 1, 0), (1, 0, 0, 1)),  # Hold under opposing 10 glitch (en=0) -> Q=01
            ((1, 1, 1), (1, 0, 1, 0)),  # Load 11 (d0=1, d1=1, en=1) -> Q=11
            ((0, 0, 0), (1, 0, 1, 0)),  # Hold under 00 glitch (en=0) -> Q=11
            ((0, 1, 1), (0, 1, 1, 0)),  # Load 10 (d0=0, d1=1, en=1) -> Q=10
            ((1, 0, 0), (0, 1, 1, 0)),  # Hold under opposing 01 glitch (en=0) -> Q=10
        ],
        "basins_def": [
            ("Basin_D0", 0),
            ("Basin_D1", 10),
            ("Basin_EN", 20),
            ("Basin_Q0", 30),
            ("Basin_Q0bar", 40),
            ("Basin_Q1", 50),
            ("Basin_Q1bar", 60),
        ],
    },
    "program_counter_2bit": {
        "inputs": {
            "en": "Basin_EN",
            "load_branch": "Basin_LoadBranch",
            "target0": "Basin_T0",
            "target1": "Basin_T1",
        },
        "outputs": {
            "pc0": "Basin_PC0",
            "pc1": "Basin_PC1",
        },
        "verify_outputs": ("pc0", "pc1"),
        "is_sequential": True,
        "sequence": [
            # ((en, load_branch, target0, target1), (expected_pc0, expected_pc1))
            ((1, 0, 0, 0), (1, 0)),  # 00 + 1 -> 01
            ((1, 0, 1, 1), (0, 1)),  # 01 + 1 -> 10 (target ignored when load_branch=0)
            ((1, 0, 0, 0), (1, 1)),  # 10 + 1 -> 11
            ((1, 0, 0, 0), (0, 0)),  # 11 + 1 -> 00 (mod-4 wrap-around!)
            ((1, 1, 0, 1), (0, 1)),  # Branch taken -> load 10 (pc0=0, pc1=1)
            ((0, 1, 1, 0), (0, 1)),  # Hold (en=0) immune to branch=1, target=01 glitch!
            ((0, 0, 1, 1), (0, 1)),  # Hold (en=0) immune to target=11 glitch!
            ((1, 0, 0, 0), (1, 1)),  # Resume increment 10 + 1 -> 11
        ],
        "basins_def": [
            ("Basin_EN", 0),
            ("Basin_LoadBranch", 10),
            ("Basin_T0", 20),
            ("Basin_T1", 30),
            ("Basin_PC0", 40),
            ("Basin_PC1", 50),
        ],
    },
    "micro_cpu_2bit": {
        "inputs": {
            "run_en": "Basin_RunEN",
            "i0_op": "Basin_I0_OP",
            "i0_b0": "Basin_I0_B0",
            "i0_b1": "Basin_I0_B1",
            "i0_jnz": "Basin_I0_JNZ",
            "i1_op": "Basin_I1_OP",
            "i1_b0": "Basin_I1_B0",
            "i1_b1": "Basin_I1_B1",
            "i1_jnz": "Basin_I1_JNZ",
            "i2_op": "Basin_I2_OP",
            "i2_b0": "Basin_I2_B0",
            "i2_b1": "Basin_I2_B1",
            "i2_jnz": "Basin_I2_JNZ",
            "i3_op": "Basin_I3_OP",
            "i3_b0": "Basin_I3_B0",
            "i3_b1": "Basin_I3_B1",
            "i3_jnz": "Basin_I3_JNZ",
        },
        "outputs": {
            "pc0": "Basin_PC0",
            "pc1": "Basin_PC1",
            "acc0": "Basin_ACC0",
            "acc1": "Basin_ACC1",
        },
        "verify_outputs": ("pc0", "pc1", "acc0", "acc1"),
        "is_sequential": True,
        # Stored Program A (Countdown JNZ Loop):
        #   ROM[0] (PC=00): ADD 2  (op=1, b0=0, b1=1, jnz=0) -> ACC=10, PC=01
        #   ROM[1] (PC=01): ADD 3  (op=1, b0=1, b1=1, jnz=0) -> ACC=(ACC-1 mod 4), PC=10
        #   ROM[2] (PC=10): JNZ 01 (op=0, b0=1, b1=0, jnz=1) -> if ACC!=0 PC=01 else PC=11 (ACC unchanged)
        #   ROM[3] (PC=11): XOR 3  (op=0, b0=1, b1=1, jnz=0) -> ACC=ACC^11=11, PC=00
        "sequence": [
            ((1, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (1, 0, 0, 1)),  # Cycle 1: PC=00->01, ACC=00->10 (2)
            ((1, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (0, 1, 1, 0)),  # Cycle 2: PC=01->10, ACC=10->01 (1)
            ((1, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (1, 0, 1, 0)),  # Cycle 3: PC=10->01 (JNZ TAKEN!), ACC=01 (1)
            ((1, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (0, 1, 0, 0)),  # Cycle 4: PC=01->10, ACC=01->00 (0)
            ((1, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (1, 1, 0, 0)),  # Cycle 5: PC=10->11 (JNZ EXIT!), ACC=00 (0)
            ((1, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (0, 0, 1, 1)),  # Cycle 6: PC=11->00, ACC=00^11->11 (3)
            ((0, 1,0,1,0, 1,1,1,0, 0,1,0,1, 0,1,1,0), (0, 0, 1, 1)),  # Cycle 7: Halted (run_en=0) -> PC=00, ACC=11 frozen!
        ],
        "basins_def": [
            ("Basin_RunEN", 0),
            ("Basin_I0_OP", 10), ("Basin_I0_B0", 20), ("Basin_I0_B1", 30), ("Basin_I0_JNZ", 40),
            ("Basin_I1_OP", 50), ("Basin_I1_B0", 60), ("Basin_I1_B1", 70), ("Basin_I1_JNZ", 80),
            ("Basin_I2_OP", 90), ("Basin_I2_B0", 100), ("Basin_I2_B1", 110), ("Basin_I2_JNZ", 120),
            ("Basin_I3_OP", 130), ("Basin_I3_B0", 140), ("Basin_I3_B1", 150), ("Basin_I3_JNZ", 160),
            ("Basin_PC0", 170),
            ("Basin_PC1", 180),
            ("Basin_ACC0", 190),
            ("Basin_ACC1", 200),
        ],
    },
    "regfile_2x2bit": {
        "inputs": {
            "we": "Basin_WE",
            "waddr": "Basin_WAddr",
            "wdata0": "Basin_WD0",
            "wdata1": "Basin_WD1",
            "raddr": "Basin_RAddr",
        },
        "outputs": {
            "rdata0": "Basin_RD0",
            "rdata1": "Basin_RD1",
            "m0_0": "Basin_M0_0",
            "m0_1": "Basin_M0_1",
            "m1_0": "Basin_M1_0",
            "m1_1": "Basin_M1_1",
        },
        "verify_outputs": ("rdata0", "rdata1", "m0_0", "m0_1", "m1_0", "m1_1"),
        "is_sequential": True,
        "sequence": [
            # ((we, waddr, wdata0, wdata1, raddr), (rdata0, rdata1, m0_0, m0_1, m1_0, m1_1))
            ((1, 0, 1, 0, 0), (1, 0, 1, 0, 0, 0)),  # Write RAM[0]=01 (d0=1,d1=0), read RAM[0]=01
            ((0, 0, 0, 1, 0), (1, 0, 1, 0, 0, 0)),  # Hold (we=0) immune to WD=10 glitch -> RAM[0]=01
            ((1, 1, 1, 1, 1), (1, 1, 1, 0, 1, 1)),  # Write RAM[1]=11 without clobbering RAM[0]=01! Read RAM[1]=11
            ((0, 1, 0, 0, 0), (1, 0, 1, 0, 1, 1)),  # Hold (we=0), switch raddr=0 -> read RAM[0]=01!
            ((0, 0, 0, 0, 1), (1, 1, 1, 0, 1, 1)),  # Hold (we=0), switch raddr=1 -> read RAM[1]=11!
            ((1, 0, 0, 1, 0), (0, 1, 0, 1, 1, 1)),  # Overwrite RAM[0]=10 (d0=0,d1=1); RAM[1]=11 intact!
            ((1, 1, 0, 0, 0), (0, 1, 0, 1, 0, 0)),  # Clear RAM[1]=00 while raddr=0 still reads RAM[0]=10!
            ((0, 1, 1, 1, 1), (0, 0, 0, 1, 0, 0)),  # Hold (we=0), raddr=1 -> read RAM[1]=00!
        ],
        "basins_def": [
            ("Basin_WE", 0),
            ("Basin_WAddr", 10),
            ("Basin_WD0", 20),
            ("Basin_WD1", 30),
            ("Basin_RAddr", 40),
            ("Basin_RD0", 50),
            ("Basin_RD1", 60),
            ("Basin_M0_0", 70),
            ("Basin_M0_1", 80),
            ("Basin_M1_0", 90),
            ("Basin_M1_1", 100),
        ],
    },
    "load_store_soc_2bit": {
        "inputs": {
            "run_en": "Basin_RunEN",
            "i0_mem": "Basin_I0_MEM", "i0_op": "Basin_I0_OP", "i0_b0": "Basin_I0_B0", "i0_b1": "Basin_I0_B1", "i0_jnz": "Basin_I0_JNZ",
            "i1_mem": "Basin_I1_MEM", "i1_op": "Basin_I1_OP", "i1_b0": "Basin_I1_B0", "i1_b1": "Basin_I1_B1", "i1_jnz": "Basin_I1_JNZ",
            "i2_mem": "Basin_I2_MEM", "i2_op": "Basin_I2_OP", "i2_b0": "Basin_I2_B0", "i2_b1": "Basin_I2_B1", "i2_jnz": "Basin_I2_JNZ",
            "i3_mem": "Basin_I3_MEM", "i3_op": "Basin_I3_OP", "i3_b0": "Basin_I3_B0", "i3_b1": "Basin_I3_B1", "i3_jnz": "Basin_I3_JNZ",
        },
        "outputs": {
            "pc0": "Basin_PC0",
            "pc1": "Basin_PC1",
            "acc0": "Basin_ACC0",
            "acc1": "Basin_ACC1",
            "m0_0": "Basin_M0_0",
            "m0_1": "Basin_M0_1",
            "m1_0": "Basin_M1_0",
            "m1_1": "Basin_M1_1",
        },
        "verify_outputs": ("pc0", "pc1", "acc0", "acc1", "m0_0", "m0_1", "m1_0", "m1_1"),
        "is_sequential": True,
        # Stored Program A (Write -> Clobber ACC -> Reload from RAM[1] -> ADD -> Freeze):
        #   ROM[0] (PC=00): ADD 3     (mem=0, op=1, b0=1, b1=1, jnz=0) -> ACC=11 (3), RAM=(00,00), PC=01
        #   ROM[1] (PC=01): STORE [1] (mem=1, op=1, b0=1, b1=0, jnz=0) -> ACC=11 (3), RAM[1]=11, PC=10
        #   ROM[2] (PC=10): XOR 3     (mem=0, op=0, b0=1, b1=1, jnz=0) -> ACC=00 (clobbered!), RAM[1]=11, PC=11
        #   ROM[3] (PC=11): LOAD [1]  (mem=1, op=0, b0=1, b1=0, jnz=0) -> ACC=11 (restored!), RAM[1]=11, PC=00
        "sequence": [
            ((1, 0,1,1,1,0, 1,1,1,0,0, 0,0,1,1,0, 1,0,1,0,0), (1, 0, 1, 1, 0, 0, 0, 0)),  # Cyc 1: PC=01, ACC=11, RAM=(00,00)
            ((1, 0,1,1,1,0, 1,1,1,0,0, 0,0,1,1,0, 1,0,1,0,0), (0, 1, 1, 1, 0, 0, 1, 1)),  # Cyc 2: PC=10, ACC=11, RAM[1]=11
            ((1, 0,1,1,1,0, 1,1,1,0,0, 0,0,1,1,0, 1,0,1,0,0), (1, 1, 0, 0, 0, 0, 1, 1)),  # Cyc 3: PC=11, ACC=00, RAM[1]=11
            ((1, 0,1,1,1,0, 1,1,1,0,0, 0,0,1,1,0, 1,0,1,0,0), (0, 0, 1, 1, 0, 0, 1, 1)),  # Cyc 4: PC=00, ACC=11 (LOAD [1]!), RAM[1]=11
            ((1, 0,1,1,1,0, 1,1,1,0,0, 0,0,1,1,0, 1,0,1,0,0), (1, 0, 0, 1, 0, 0, 1, 1)),  # Cyc 5: PC=01, ACC=(3+3)%4=10 (2), RAM[1]=11
            ((0, 0,1,1,1,0, 1,1,1,0,0, 0,0,1,1,0, 1,0,1,0,0), (1, 0, 0, 1, 0, 0, 1, 1)),  # Cyc 6: Halted (run_en=0) -> state frozen!
        ],
        "basins_def": [
            ("Basin_RunEN", 0),
            ("Basin_I0_MEM", 10), ("Basin_I0_OP", 20), ("Basin_I0_B0", 30), ("Basin_I0_B1", 40), ("Basin_I0_JNZ", 50),
            ("Basin_I1_MEM", 60), ("Basin_I1_OP", 70), ("Basin_I1_B0", 80), ("Basin_I1_B1", 90), ("Basin_I1_JNZ", 100),
            ("Basin_I2_MEM", 110), ("Basin_I2_OP", 120), ("Basin_I2_B0", 130), ("Basin_I2_B1", 140), ("Basin_I2_JNZ", 150),
            ("Basin_I3_MEM", 160), ("Basin_I3_OP", 170), ("Basin_I3_B0", 180), ("Basin_I3_B1", 190), ("Basin_I3_JNZ", 200),
            ("Basin_PC0", 210), ("Basin_PC1", 220),
            ("Basin_ACC0", 230), ("Basin_ACC1", 240),
            ("Basin_M0_0", 250), ("Basin_M0_1", 260),
            ("Basin_M1_0", 270), ("Basin_M1_1", 280),
        ],
    },
    "regfile_4x2bit": {
        "inputs": {
            "we": "Basin_WE",
            "waddr0": "Basin_WA0",
            "waddr1": "Basin_WA1",
            "wdata0": "Basin_WD0",
            "wdata1": "Basin_WD1",
            "raddr0": "Basin_RA0",
            "raddr1": "Basin_RA1",
        },
        "outputs": {
            "rdata0": "Basin_RD0",
            "rdata1": "Basin_RD1",
            "m0_0": "Basin_M0_0",
            "m0_1": "Basin_M0_1",
            "m1_0": "Basin_M1_0",
            "m1_1": "Basin_M1_1",
            "m2_0": "Basin_M2_0",
            "m2_1": "Basin_M2_1",
            "m3_0": "Basin_M3_0",
            "m3_1": "Basin_M3_1",
        },
        "verify_outputs": (
            "rdata0", "rdata1",
            "m0_0", "m0_1", "m1_0", "m1_1",
            "m2_0", "m2_1", "m3_0", "m3_1",
        ),
        "is_sequential": True,
        "sequence": [
            # ((we, wa0, wa1, wd0, wd1, ra0, ra1), (rd0, rd1, m0_0, m0_1, m1_0, m1_1, m2_0, m2_1, m3_0, m3_1))
            ((1, 0, 0, 1, 0, 0, 0), (1, 0, 1, 0, 0, 0, 0, 0, 0, 0)),  # Write RAM[0]=01, read RAM[0]=01
            ((1, 1, 0, 0, 1, 1, 0), (0, 1, 1, 0, 0, 1, 0, 0, 0, 0)),  # Write RAM[1]=10, read RAM[1]=10
            ((1, 0, 1, 1, 1, 0, 1), (1, 1, 1, 0, 0, 1, 1, 1, 0, 0)),  # Write RAM[2]=11 (high bank!), read RAM[2]=11
            ((1, 1, 1, 1, 0, 1, 1), (1, 0, 1, 0, 0, 1, 1, 1, 1, 0)),  # Write RAM[3]=01, read RAM[3]=01
            ((0, 0, 1, 0, 0, 0, 0), (1, 0, 1, 0, 0, 1, 1, 1, 1, 0)),  # Hold (we=0), read RAM[0]=01
            ((0, 1, 0, 1, 1, 1, 0), (0, 1, 1, 0, 0, 1, 1, 1, 1, 0)),  # Hold (we=0), read RAM[1]=10
            ((0, 1, 1, 0, 0, 0, 1), (1, 1, 1, 0, 0, 1, 1, 1, 1, 0)),  # Hold (we=0), read RAM[2]=11
            ((1, 0, 1, 0, 1, 0, 1), (0, 1, 1, 0, 0, 1, 0, 1, 1, 0)),  # Overwrite RAM[2]=10 without crosstalk!
        ],
        "basins_def": [
            ("Basin_WE", 0), ("Basin_WA0", 10), ("Basin_WA1", 20),
            ("Basin_WD0", 30), ("Basin_WD1", 40), ("Basin_RA0", 50), ("Basin_RA1", 60),
            ("Basin_RD0", 70), ("Basin_RD1", 80),
            ("Basin_M0_0", 90), ("Basin_M0_1", 100),
            ("Basin_M1_0", 110), ("Basin_M1_1", 120),
            ("Basin_M2_0", 130), ("Basin_M2_1", 140),
            ("Basin_M3_0", 150), ("Basin_M3_1", 160),
        ],
    },
    "pointer_coprocessor_soc_2bit": {
        "inputs": {
            "run_en": "Basin_RunEN",
            "rx_d0": "Basin_RX0",
            "rx_d1": "Basin_RX1",
            "i0_m0": "Basin_I0_M0", "i0_m1": "Basin_I0_M1", "i0_op": "Basin_I0_OP", "i0_b0": "Basin_I0_B0", "i0_b1": "Basin_I0_B1", "i0_jnz": "Basin_I0_JNZ",
            "i1_m0": "Basin_I1_M0", "i1_m1": "Basin_I1_M1", "i1_op": "Basin_I1_OP", "i1_b0": "Basin_I1_B0", "i1_b1": "Basin_I1_B1", "i1_jnz": "Basin_I1_JNZ",
            "i2_m0": "Basin_I2_M0", "i2_m1": "Basin_I2_M1", "i2_op": "Basin_I2_OP", "i2_b0": "Basin_I2_B0", "i2_b1": "Basin_I2_B1", "i2_jnz": "Basin_I2_JNZ",
            "i3_m0": "Basin_I3_M0", "i3_m1": "Basin_I3_M1", "i3_op": "Basin_I3_OP", "i3_b0": "Basin_I3_B0", "i3_b1": "Basin_I3_B1", "i3_jnz": "Basin_I3_JNZ",
        },
        "outputs": {
            "pc0": "Basin_PC0", "pc1": "Basin_PC1",
            "acc0": "Basin_ACC0", "acc1": "Basin_ACC1",
            "ptr0": "Basin_PTR0", "ptr1": "Basin_PTR1",
            "m0_0": "Basin_M0_0", "m0_1": "Basin_M0_1",
            "m1_0": "Basin_M1_0", "m1_1": "Basin_M1_1",
            "m2_0": "Basin_M2_0", "m2_1": "Basin_M2_1",
            "m3_0": "Basin_M3_0", "m3_1": "Basin_M3_1",
            "tx_valid": "Basin_TXV", "tx_d0": "Basin_TX0", "tx_d1": "Basin_TX1",
        },
        "verify_outputs": (
            "pc0", "pc1", "acc0", "acc1", "ptr0", "ptr1",
            "m0_0", "m0_1", "m1_0", "m1_1", "m2_0", "m2_1", "m3_0", "m3_1",
            "tx_valid", "tx_d0", "tx_d1",
        ),
        "is_sequential": True,
        "sequence": [],
        "basins_def": [
            ("Basin_RunEN", 0), ("Basin_RX0", 10), ("Basin_RX1", 20),
            ("Basin_I0_M0", 30), ("Basin_I0_M1", 40), ("Basin_I0_OP", 50), ("Basin_I0_B0", 60), ("Basin_I0_B1", 70), ("Basin_I0_JNZ", 80),
            ("Basin_I1_M0", 90), ("Basin_I1_M1", 100), ("Basin_I1_OP", 110), ("Basin_I1_B0", 120), ("Basin_I1_B1", 130), ("Basin_I1_JNZ", 140),
            ("Basin_I2_M0", 150), ("Basin_I2_M1", 160), ("Basin_I2_OP", 170), ("Basin_I2_B0", 180), ("Basin_I2_B1", 190), ("Basin_I2_JNZ", 200),
            ("Basin_I3_M0", 210), ("Basin_I3_M1", 220), ("Basin_I3_OP", 230), ("Basin_I3_B0", 240), ("Basin_I3_B1", 250), ("Basin_I3_JNZ", 260),
            ("Basin_PC0", 270), ("Basin_PC1", 280),
            ("Basin_ACC0", 290), ("Basin_ACC1", 300),
            ("Basin_PTR0", 310), ("Basin_PTR1", 320),
            ("Basin_M0_0", 330), ("Basin_M0_1", 340),
            ("Basin_M1_0", 350), ("Basin_M1_1", 360),
            ("Basin_M2_0", 370), ("Basin_M2_1", 380),
            ("Basin_M3_0", 390), ("Basin_M3_1", 400),
            ("Basin_TXV", 410), ("Basin_TX0", 420), ("Basin_TX1", 430),
        ],
    },
    "autonomous_coprocessor_soc_2bit": {
        "inputs": {
            "run_en": "Basin_RunEN",
            "i0_m0": "Basin_I0_M0", "i0_m1": "Basin_I0_M1", "i0_op": "Basin_I0_OP", "i0_b0": "Basin_I0_B0", "i0_b1": "Basin_I0_B1", "i0_jnz": "Basin_I0_JNZ",
            "i1_m0": "Basin_I1_M0", "i1_m1": "Basin_I1_M1", "i1_op": "Basin_I1_OP", "i1_b0": "Basin_I1_B0", "i1_b1": "Basin_I1_B1", "i1_jnz": "Basin_I1_JNZ",
            "i2_m0": "Basin_I2_M0", "i2_m1": "Basin_I2_M1", "i2_op": "Basin_I2_OP", "i2_b0": "Basin_I2_B0", "i2_b1": "Basin_I2_B1", "i2_jnz": "Basin_I2_JNZ",
            "i3_m0": "Basin_I3_M0", "i3_m1": "Basin_I3_M1", "i3_op": "Basin_I3_OP", "i3_b0": "Basin_I3_B0", "i3_b1": "Basin_I3_B1", "i3_jnz": "Basin_I3_JNZ",
        },
        "outputs": {
            "pc0": "Basin_PC0", "pc1": "Basin_PC1",
            "acc0": "Basin_ACC0", "acc1": "Basin_ACC1",
            "ptr0": "Basin_PTR0", "ptr1": "Basin_PTR1",
            "m0_0": "Basin_M0_0", "m0_1": "Basin_M0_1",
            "m1_0": "Basin_M1_0", "m1_1": "Basin_M1_1",
            "m2_0": "Basin_M2_0", "m2_1": "Basin_M2_1",
            "m3_0": "Basin_M3_0", "m3_1": "Basin_M3_1",
            "rx_q0": "Basin_RXQ0", "rx_q1": "Basin_RXQ1",
            "tx_valid": "Basin_TXV", "tx_d0": "Basin_TX0", "tx_d1": "Basin_TX1",
        },
        "verify_outputs": (
            "pc0", "pc1", "acc0", "acc1", "ptr0", "ptr1",
            "m0_0", "m0_1", "m1_0", "m1_1", "m2_0", "m2_1", "m3_0", "m3_1",
            "rx_q0", "rx_q1", "tx_valid", "tx_d0", "tx_d1",
        ),
        "is_sequential": True,
        "sequence": [],
        "basins_def": [
            ("Basin_RunEN", 0),
            ("Basin_I0_M0", 10), ("Basin_I0_M1", 20), ("Basin_I0_OP", 30), ("Basin_I0_B0", 40), ("Basin_I0_B1", 50), ("Basin_I0_JNZ", 60),
            ("Basin_I1_M0", 70), ("Basin_I1_M1", 80), ("Basin_I1_OP", 90), ("Basin_I1_B0", 100), ("Basin_I1_B1", 110), ("Basin_I1_JNZ", 120),
            ("Basin_I2_M0", 130), ("Basin_I2_M1", 140), ("Basin_I2_OP", 150), ("Basin_I2_B0", 160), ("Basin_I2_B1", 170), ("Basin_I2_JNZ", 180),
            ("Basin_I3_M0", 190), ("Basin_I3_M1", 200), ("Basin_I3_OP", 210), ("Basin_I3_B0", 220), ("Basin_I3_B1", 230), ("Basin_I3_JNZ", 240),
            ("Basin_PC0", 250), ("Basin_PC1", 260),
            ("Basin_ACC0", 270), ("Basin_ACC1", 280),
            ("Basin_PTR0", 290), ("Basin_PTR1", 300),
            ("Basin_M0_0", 310), ("Basin_M0_1", 320),
            ("Basin_M1_0", 330), ("Basin_M1_1", 340),
            ("Basin_M2_0", 350), ("Basin_M2_1", 360),
            ("Basin_M3_0", 370), ("Basin_M3_1", 380),
            ("Basin_RXQ0", 390), ("Basin_RXQ1", 400),
            ("Basin_TXV", 410), ("Basin_TX0", 420), ("Basin_TX1", 430),
        ],
    },
}

def read_basin_binary_state(group: ManifoldGroup, basin_name: str) -> int:
    """Read binary attractor state directly from the semantic basin hub's `psi` polarity (`>= 0` -> 1, `< 0` -> 0)."""
    hub_id = group.semantic.basins[basin_name].hub_id
    return 1 if float(group.get_node(hub_id).get("psi", -1.0)) >= 0.0 else 0

def extend_basins_for_program(
    basins_def: List[Tuple[str, int]],
    program: List[Instruction],
) -> Tuple[List[Tuple[str, int]], List[str]]:
    """
    Auto-append physical semantic attractor basins for any encapsulated child wires
    or compiler spill basins (`Basin_*`) referenced by `LOAD`/`STORE` in `program`.
    Returns `(extended_basins_def, newly_added_basin_names)`.
    """
    extended = list(basins_def)
    known = {b_name for b_name, _ in extended}
    next_idx = (max((idx for _, idx in extended), default=-10) + 10)
    added: List[str] = []
    for inst in program:
        op = inst.op.upper()
        if op in ("LOAD", "STORE") and len(inst.args) >= 2:
            b_name = str(inst.args[1])
            if b_name not in known:
                known.add(b_name)
                extended.append((b_name, next_idx))
                added.append(b_name)
                next_idx += 10
    return extended, added


def build_custom_group(basins_def: List[Tuple[str, int]]) -> ManifoldGroup:
    nodes = []
    edges = []
    basins = []
    nodes_per_basin = 2 if len(basins_def) >= 20 else 10
    for b_name, start_idx in basins_def:
        b_nodes, b_edges, b_cfg = UniversalManifold.build_semantic_basin(b_name, num_nodes=nodes_per_basin, start_idx=start_idx)
        nodes.extend(b_nodes)
        edges.extend(b_edges)
        basins.append(b_cfg)
    
    semantic = SemanticManifold(nodes=nodes, edges=edges, basins=basins)
    processing = ProcessingManifold()
    return ManifoldGroup(semantic, processing, c_press=1.0, damping=0.01)

def run_trial(task_name: str, inputs_val: Any, program: List[Instruction]) -> Tuple[List[dict], bool, str]:
    task = TASKS[task_name]
    ext_basins_def, extra_basins = extend_basins_for_program(task["basins_def"], program)
    group = build_custom_group(ext_basins_def)
    
    # Prime architectural & auto-encapsulated outputs to clean default state initially
    for key in task["outputs"]:
        group.prime_basin(task["outputs"][key], active=False)
    for b_extra in extra_basins:
        group.prime_basin(b_extra, active=False)
        
    for reg in ('A', 'B', 'C', 'D'):
        group.prime_register(reg, active=False)
        
    sequencer = MicroInstructionSequencer(group)
    vm = LogosVM(sequencer)
    
    if task.get("is_sequential"):
        full_history = []
        for step_idx, (in_val, exp_val) in enumerate(task["sequence"]):
            # Prime inputs for this transition step
            input_keys = list(task["inputs"].keys())
            for idx, key in enumerate(input_keys):
                group.prime_basin(task["inputs"][key], active=(in_val[idx] == 1))
                
            try:
                history = vm.run(program)
                if not history:
                    return [], False, f"Step {step_idx}: Execution empty history"
                full_history.extend(history)
            except Exception as e:
                return [], False, f"Step {step_idx}: Sequencer VM execution error: {e}"
                
            # Verify outputs for this step (supports arbitrary basin counts)
            out_keys = list(task.get("verify_outputs") or task["outputs"].keys())
            got_vals = [read_basin_binary_state(group, task["outputs"][out_name]) for out_name in out_keys]

            if got_vals != list(exp_val):
                return full_history, False, f"Step {step_idx} (Inputs {in_val}): Expected {exp_val}, got {got_vals}"

            # Insulation check: check inputs are not modified
            for idx, key in enumerate(input_keys):
                basin_name = task["inputs"][key]
                got_in = read_basin_binary_state(group, basin_name)
                if got_in != in_val[idx]:
                    return full_history, False, f"Step {step_idx}: Insulation breach: input {key} ({basin_name}) changed to {got_in}"
                
        # Mass preservation check on active registers in the final step
        for reg in ('A', 'B', 'C', 'D'):
            reg_active = full_history[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0
            if reg_active:
                reg_mass = full_history[-1].get(f"rho_reg_{reg.lower()}", 0.0)
                if reg_mass < 14.0:
                    return full_history, False, f"Mass preservation breach: active Register {reg} mass is {reg_mass:.2f} (< 14.0)"
                    
        return full_history, True, "All sequential verification checks passed!"
        
    else:
        # Combinational task
        # Prime inputs
        input_keys = list(task["inputs"].keys())
        for idx, key in enumerate(input_keys):
            group.prime_basin(task["inputs"][key], active=(inputs_val[idx] == 1))
            
        try:
            history = vm.run(program)
            if not history:
                return [], False, "Execution empty history"
        except Exception as e:
            return [], False, f"Sequencer VM execution error: {e}"
            
        # Verify outputs (supports >5 semantic basins cleanly via hub psi polarity)
        out_keys = list(task.get("verify_outputs") or task["outputs"].keys())
        got_vals = [read_basin_binary_state(group, task["outputs"][out_name]) for out_name in out_keys]

        expected_vals = task["expected_fn"](*inputs_val)
        logical_ok = task["verify_fn"](got_vals, expected_vals)

        if not logical_ok:
            return history, False, f"Expected {expected_vals}, got {got_vals}"

        # Insulation check: check inputs are not modified
        for idx, key in enumerate(input_keys):
            basin_name = task["inputs"][key]
            got_in = read_basin_binary_state(group, basin_name)
            if got_in != inputs_val[idx]:
                return history, False, f"Insulation breach: input {key} ({basin_name}) changed to {got_in}"
                
        # Mass check: active registers retain mass
        for reg in ('A', 'B', 'C', 'D'):
            reg_active = history[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0
            if reg_active:
                reg_mass = history[-1].get(f"rho_reg_{reg.lower()}", 0.0)
                if reg_mass < 14.0:
                    return history, False, f"Mass preservation breach: active Register {reg} mass is {reg_mass:.2f} (< 14.0)"
                    
        return history, True, "All verification checks passed!"

# ---------------------------------------------------------------------------
# RSI Loop & LLM Orchestration
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are LuminaCreator, an autonomous agentic code inventing agent for the SOL engine substrate.
Lumina is a programming language for writing agents and logic running on the SOL physical manifold.

Your task is to write a single LuminaAgent subclass containing configure() and flow() methods.
Lumina syntax and design guidelines:
1. Subclass LuminaAgent.
2. configure() maps variable names to their physical memory basins.
3. flow() defines execution logic.
4. Supported logic operators: ^ (XOR), & (AND), | (OR), ~ (NOT).
5. Ternary conditionals: value_if_true if condition else value_if_false.
6. Support control flow using `while condition:` loops.
7. Support analog and assertion helpers:
   - self.nudge("Basin_SUM", 5.0) -> Increments basin hub mass. First argument is basin name (string constant), second is float constant.
   - self.settle(10) -> Steps the simulator without register actions. Argument is integer constant.
   - self.assert_mass("C", 14.0) -> Asserts register mass preservation. First argument is register name "A", "B", "C", or "D" (string constant), second is float constant.
8. ALL variables are symbolic wrappers for physical basins. Do NOT assign raw numbers/constants to variables. Assign one variable to another, e.g., `self.z = self.x`.
9. The flow() method should ONLY implement the logic mapping the inputs to outputs. Do NOT attempt to test inputs or define test cases (such as self.x = 0 or self.x = self.one) inside flow(). E.g. the inputs are primed and tested externally by the trial runner. Keep flow() simple, elegant and focused on the math/logical expression.
10. All arguments to self.nudge, self.settle, and self.assert_mass must be raw constants. Do NOT pass variables, attributes, or expressions to these functions.
11. For sequential/stateful tasks (like sr_latch), you can read a variable's state from your own output (e.g., `self.q = self.s | (self.q & ~self.r)`). The compiler translates these self-referential reads into dynamic state feedback loops reading from and writing to the same physical attractor basin.

Example:
```python
from lumina_compiler import LuminaAgent

class DynamicAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"z": "Basin_SUM"}

    def flow(self):
        self.z = self.x ^ self.y
```

Return ONLY the code block inside a python markdown fence (```python ... ```). Do not include any conversational explanation.
"""

def extract_code(llm_response: str) -> str:
    lines = llm_response.splitlines()
    code_lines = []
    in_code = False
    for line in lines:
        if line.strip().startswith("```python"):
            in_code = True
            continue
        if line.strip().startswith("```") and in_code:
            in_code = False
            break
        if in_code:
            code_lines.append(line)
    return "\n".join(code_lines)

def run_rsi_loop(task_name: str, max_cycles: int = 5) -> Tuple[bool, str]:
    if task_name not in TASKS:
        print(f"Unknown task: {task_name}")
        return False, ""
        
    print(f"[START] Initializing RSI Agentic Code Inventor for task: {task_name}")
    task = TASKS[task_name]
    
    # Initialize SolLLM (Gemini 4 Carbon / Neon)
    try:
        llm = SolLLM()
    except Exception as e:
        print(f"[ERROR] Failed to load Gemini 4 SolLLM client: {e}. Check GEMINI_API_KEY in .env.")
        return False, ""
        
    prompt = f"""Write a LuminaAgent to implement the '{task_name}' logic.
Inputs: {task['inputs']}
Outputs: {task['outputs']}
This should calculate the expected outputs for all input combinations.
"""
    
    history_log = []
    compiled_code = ""
    
    for cycle in range(1, max_cycles + 1):
        print(f"\n--- RSI Cycle {cycle}/{max_cycles} ---")
        response = llm.complete(prompt, system=SYSTEM_PROMPT, task="code_generation", reasoning_effort="high", max_tokens=16384)
        
        if not response.success:
            print(f"[ERROR] LLM completion call failed: {response.error}")
            break
            
        code = extract_code(response.content)
        if not code.strip():
            print("[ERROR] Failed to extract Python code block from LLM response. Retrying...")
            prompt += "\nError: You did not return code inside a ```python ``` block. Please fix this."
            continue
            
        print("Generated Lumina code candidate:")
        print("--------------------------------")
        print(code)
        print("--------------------------------")
        
        # 1. Compile the code
        # Write to a temporary string and compile
        print("Compiling code to register-allocated instructions...")
        try:
            # We mock the class definition by executing it in a local dict
            local_vars = {}
            # Import LuminaAgent inside execution namespace
            exec_globals = {"LuminaAgent": LuminaAgent, "LuminaCompiler": LuminaCompiler}
            exec(code, exec_globals, local_vars)
            
            # Find the LuminaAgent subclass
            agent_cls = None
            for name, val in local_vars.items():
                if isinstance(val, type) and issubclass(val, LuminaAgent) and val != LuminaAgent:
                    agent_cls = val
                    break
            
            if not agent_cls:
                raise ValueError("No subclass of LuminaAgent found in code.")
                
            agent_cls._source = code
            program = LuminaCompiler.compile_agent(agent_cls)
            print(f"Generated {len(program)} instructions successfully.")
        except Exception as e:
            err_msg = f"Compilation Error: {e}"
            print(f"[ERROR] {err_msg}")
            try:
                from coding_library.experts import LuminaExpertTeam
                expert_team = LuminaExpertTeam()
                expert_advice = expert_team.ask_expert("compiler", f"Here is the code that failed to compile:\n```python\n{code}\n```\nError message:\n{err_msg}", context_details={"task": task_name, "error": err_msg})
                print(f"[EXPERT CONSULTATION] Advice from Compiler Expert:\n{expert_advice}\n")
                advice_str = f"\n\nExpert Recommendation:\n{expert_advice}"
            except Exception as ex:
                advice_str = ""
            prompt = f"Lumina compilation failed with error:\n{err_msg}{advice_str}\n\nHere was your code:\n```python\n{code}\n```\nPlease fix this compilation issue."
            history_log.append({"cycle": cycle, "status": "COMPILE_FAIL", "error": err_msg, "code": code})
            continue
            
        # 2. Run verification trials on the VM
        print("Running physical verification trials...")
        passed_all = True
        trial_err = ""
        
        if task.get("is_sequential"):
            # Run the single sequential transition sequence
            history, ok, msg = run_trial(task_name, None, program)
            if not ok:
                passed_all = False
                trial_err = msg
                print(f"[ERROR] {trial_err}")
        else:
            # Run multiple combinational truth-table inputs
            for trial_input in task["input_space"]:
                history, ok, msg = run_trial(task_name, trial_input, program)
                if not ok:
                    passed_all = False
                    trial_err = f"Failed on input {trial_input}: {msg}"
                    print(f"[ERROR] {trial_err}")
                    break
                
        if passed_all:
            print("[SUCCESS] Lumina Agent passed all truth-table verification, mass preservation, and insulation checks!")
            compiled_code = code
            history_log.append({"cycle": cycle, "status": "SUCCESS", "code": code})
            break
        else:
            try:
                from coding_library.experts import LuminaExpertTeam
                expert_team = LuminaExpertTeam()
                expert_to_ask = "substrate" if "mass" in trial_err.lower() or "preservation" in trial_err.lower() else "synthesis"
                expert_advice = expert_team.ask_expert(expert_to_ask, f"Here is the code that failed verification:\n```python\n{code}\n```\nVerification error:\n{trial_err}", context_details={"task": task_name, "error": trial_err})
                print(f"[EXPERT CONSULTATION] Advice from {expert_to_ask.capitalize()} Expert:\n{expert_advice}\n")
                advice_str = f"\n\nExpert Recommendation ({expert_to_ask.capitalize()} Expert):\n{expert_advice}"
            except Exception as ex:
                advice_str = ""
            prompt = f"Lumina agent failed verification tests with error:\n{trial_err}{advice_str}\n\nHere was your code:\n```python\n{code}\n```\nPlease fix the logical/physical verification errors."
            history_log.append({"cycle": cycle, "status": "VERIFICATION_FAIL", "error": trial_err, "code": code})
            
    # Save ledger entries
    ledger_path = sol_root / "data" / "rsi" / "inventor_ledger.jsonl"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with open(ledger_path, "a", encoding="utf-8") as f:
        log_entry = {
            "task": task_name,
            "cycles_run": len(history_log),
            "success": any(h["status"] == "SUCCESS" for h in history_log),
            "final_status": history_log[-1]["status"] if history_log else "NO_ATTEMPTS",
            "history": history_log
        }
        f.write(json.dumps(log_entry) + "\n")
        
    return log_entry["success"], compiled_code

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="SOL RSI Agentic Code Inventor")
    ap.add_argument("--task", default="half_adder", choices=list(TASKS.keys()), help="Target task to solve")
    ap.add_argument("--cycles", type=int, default=5, help="Maximum mutation refinement cycles")
    args = ap.parse_args()
    
    success, code = run_rsi_loop(args.task, args.cycles)
    sys.exit(0 if success else 1)
