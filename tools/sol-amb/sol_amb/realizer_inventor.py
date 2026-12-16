#!/usr/bin/env python3
"""
AMBRealizerRegistry & AMBAcceleratedInventor ("Theorem Loop v0" on Live SOL)
============================================================================
Executes candidate `LuminaAgent` programs directly on `SOL`'s real `LuminaCompiler`,
`ManifoldGroup`, `SOLEngine` (RK4 PDE physics), and `LogosVM` (`agentic_inventor.run_trial`),
while compiling Lean 4 (`K_0`) certified theorems into live pre-`SETTLE` Channel II
barriers, Channel III symmetry-orbit quotients, and Phase 3 `GF(2)`-degree Genesis passes.
"""

from __future__ import annotations

import ast
import inspect
import itertools
import sys
import textwrap
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple, Type

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent.parent
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_SOL_ROOT, _SOL_RSI, _SOL_SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import agentic_inventor as sol_inventor
from claim_compiler import PendingClaim
from hybrid_subsystem_framework import Instruction, ManifoldGroup
from lumina_compiler import LuminaAgent, LuminaCompiler

from .conjecture_foundry import SOLConjectureFoundry, compute_2d_gf2_subcube_parity
from .contracts import (
    GenesisConjectureCapsule,
    SymbolicConjectureCapsule,
    sha256_text,
)
from .lean_kernel_ranger import LeanKernelRanger
from .promotion_gate import AMBPromotionCourt


# ===========================================================================
# 1. Sound Total Static Analyzers (Compiled Targets of Realizer Functor `R`)
# ===========================================================================
def _extract_flow_ast(code_src: str) -> Optional[ast.FunctionDef]:
    parsed = ast.parse(code_src)
    for node in ast.walk(parsed):
        if isinstance(node, ast.FunctionDef) and node.name == "flow":
            return node
    return None


def _eval_pure_bool_expr(expr: ast.AST, env: Dict[str, int]) -> Optional[int]:
    """Evaluates pure straight-line Lumina boolean AST node in `{0, 1}`; returns None if non-pure."""
    if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name) and expr.value.id == "self":
        return env.get(expr.attr)
    if isinstance(expr, ast.Name):
        return env.get(expr.id)
    if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, (ast.Invert, ast.Not)):
        sub = _eval_pure_bool_expr(expr.operand, env)
        return None if sub is None else (1 - sub)
    if isinstance(expr, ast.BinOp):
        l_val = _eval_pure_bool_expr(expr.left, env)
        r_val = _eval_pure_bool_expr(expr.right, env)
        if l_val is None or r_val is None:
            return None
        if isinstance(expr.op, ast.BitXor):
            return l_val ^ r_val
        if isinstance(expr.op, ast.BitAnd):
            return l_val & r_val
        if isinstance(expr.op, ast.BitOr):
            return l_val | r_val
        return None
    if isinstance(expr, ast.IfExp):
        c_val = _eval_pure_bool_expr(expr.test, env)
        t_val = _eval_pure_bool_expr(expr.body, env)
        f_val = _eval_pure_bool_expr(expr.orelse, env)
        if c_val is None or t_val is None or f_val is None:
            return None
        return t_val if c_val == 1 else f_val
    return None


def _canonical_comm_sexpr(expr: ast.AST, var_env: Dict[str, str]) -> Optional[str]:
    """Canonical commutative s-expression for straight-line AST symmetry checking."""
    if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name) and expr.value.id == "self":
        return var_env.get(expr.attr, f"(var {expr.attr})")
    if isinstance(expr, ast.Name):
        return var_env.get(expr.id, f"(var {expr.id})")
    if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, (ast.Invert, ast.Not)):
        sub = _canonical_comm_sexpr(expr.operand, var_env)
        return None if sub is None else f"(~ {sub})"
    if isinstance(expr, ast.BinOp):
        l_s = _canonical_comm_sexpr(expr.left, var_env)
        r_s = _canonical_comm_sexpr(expr.right, var_env)
        if l_s is None or r_s is None:
            return None
        op_sym = {ast.BitXor: "^", ast.BitAnd: "&", ast.BitOr: "|"}.get(type(expr.op))
        if op_sym is None:
            return None
        ordered = sorted([l_s, r_s])
        return f"({op_sym} {ordered[0]} {ordered[1]})"
    if isinstance(expr, ast.IfExp):
        c_s = _canonical_comm_sexpr(expr.test, var_env)
        t_s = _canonical_comm_sexpr(expr.body, var_env)
        f_s = _canonical_comm_sexpr(expr.orelse, var_env)
        if None in (c_s, t_s, f_s):
            return None
        return f"(ite {c_s} {t_s} {f_s})"
    return None


def pass_input_insulation_barrier(
    task_name: str,
    task_spec: Dict[str, Any],
    agent_inst: LuminaAgent,
    code_src: str,
    program: Sequence[Instruction],
) -> Optional[str]:
    """
    Compiled from `AMB.SOL.sol_thm_input_insulation_barrier`:
    Detects guaranteed input-basin overwrite on combinational tasks prior to `SETTLE` simulation.
    """
    if task_spec.get("is_sequential"):
        return None
    input_basins = set(task_spec["inputs"].values())
    stores_to_input = [
        inst.args[1] for inst in program if inst.op.upper() == "STORE" and inst.args[1] in input_basins
    ]
    if not stores_to_input:
        return None

    flow_fn = _extract_flow_ast(code_src)
    if flow_fn is None:
        return None
    # Only evaluate straight-line pure assignments for conservative 0-false-positive pruning
    if any(not isinstance(st, ast.Assign) for st in flow_fn.body):
        return None

    in_keys = list(task_spec["inputs"].keys())
    basin_to_in_key = {b: k for k, b in task_spec["inputs"].items()}
    out_var_to_basin = dict(agent_inst.outputs)

    for trial_inp in task_spec["input_space"]:
        env: Dict[str, int] = {in_keys[i]: int(trial_inp[i]) for i in range(len(in_keys))}
        basin_state: Dict[str, int] = {
            task_spec["inputs"][in_keys[i]]: int(trial_inp[i]) for i in range(len(in_keys))
        }
        aborted = False
        for st in flow_fn.body:
            assert isinstance(st, ast.Assign)
            tgt = st.targets[0]
            t_name = tgt.attr if isinstance(tgt, ast.Attribute) else (tgt.id if isinstance(tgt, ast.Name) else "")
            val = _eval_pure_bool_expr(st.value, env)
            if val is None:
                aborted = True
                break
            env[t_name] = val
            if t_name in out_var_to_basin:
                basin_state[out_var_to_basin[t_name]] = val
        if not aborted:
            for b_in, orig_k in basin_to_in_key.items():
                orig_idx = in_keys.index(orig_k)
                if basin_state[b_in] != int(trial_inp[orig_idx]):
                    return (
                        f"[AMB Channel II Pruned: sol_thm_input_insulation_barrier] "
                        f"Input {orig_k} ({b_in}) overwritten on input {trial_inp}."
                    )
    return None


def pass_causal_cone_barrier(
    task_name: str,
    task_spec: Dict[str, Any],
    agent_inst: LuminaAgent,
    code_src: str,
    program: Sequence[Instruction],
) -> Optional[str]:
    """
    Compiled from `AMB.SOL.sol_thm_causal_cone_barrier`:
    Computes backward dataflow read-cone of each output basin; prunes if an essential
    task input basin is completely absent from the causal cone.
    """
    if task_spec.get("is_sequential"):
        return None
    # Conservative bailout if control-flow jumps or indirect stores are used
    if any(
        inst.op.upper() in ("JUMP", "JUMP_IF_ACTIVE", "JUMP_IF_COLLAPSED", "CALL", "STORE_INDIRECT", "LOAD_INDIRECT")
        for inst in program
    ):
        return None

    reg_deps: Dict[str, Set[str]] = {"A": set(), "B": set(), "C": set(), "D": set()}
    basin_deps: Dict[str, Set[str]] = {b: {b} for b, _ in task_spec["basins_def"]}

    for inst in program:
        op = inst.op.upper()
        if op == "LOAD":
            reg, b_name = inst.args[0], inst.args[1]
            reg_deps[reg] = set(basin_deps.get(b_name, {b_name}))
        elif op == "CLEAR":
            reg_deps[inst.args[0]] = set()
        elif op == "COPY":
            src_r, dst_r = inst.args[0], inst.args[1]
            reg_deps[dst_r] = set(reg_deps.get(src_r, set()))
        elif op == "NOT":
            dst_r = inst.args[0]
            src_r = inst.args[1] if len(inst.args) > 1 else "A"
            reg_deps[dst_r] = set(reg_deps.get(src_r, set()))
        elif op in ("XOR", "XNOR", "AND", "AND_MS", "OR", "OR_MS", "NAND", "NOR"):
            dst_r = inst.args[0] if inst.args else "C"
            reg_deps[dst_r] = set(reg_deps["A"]) | set(reg_deps["B"])
        elif op == "CMOVE":
            dst_r, src_r, cond_r = inst.args[0], inst.args[1], inst.args[2]
            reg_deps[dst_r] = set(reg_deps[dst_r]) | set(reg_deps[src_r]) | set(reg_deps[cond_r])
        elif op == "STORE":
            src_r, b_name = inst.args[0], inst.args[1]
            basin_deps[b_name] = set(reg_deps.get(src_r, set()))

    in_keys = list(task_spec["inputs"].keys())
    out_keys = list(task_spec["outputs"].keys())
    inp_space = task_spec["input_space"]
    exp_fn = task_spec["expected_fn"]
    table = {tuple(pt): exp_fn(*pt) for pt in inp_space}

    for out_pos, out_k in enumerate(out_keys):
        out_basin = task_spec["outputs"][out_k]
        cone = basin_deps.get(out_basin, set())
        for axis_idx, in_k in enumerate(in_keys):
            in_basin = task_spec["inputs"][in_k]
            # Check if `axis_idx` is essential for `out_pos`
            essential = False
            for pt in inp_space:
                flipped = list(pt)
                flipped[axis_idx] = 1 - flipped[axis_idx]
                t_flip = tuple(flipped)
                if t_flip in table and table[tuple(pt)][out_pos] != table[t_flip][out_pos]:
                    essential = True
                    break
            if essential and (in_basin not in cone):
                return (
                    f"[AMB Channel II Pruned: sol_thm_causal_cone_barrier] "
                    f"Output '{out_k}' ({out_basin}) causal cone {sorted(cone)} misses essential input '{in_k}' ({in_basin})."
                )
    return None


def pass_mass_deficit_barrier(
    task_name: str,
    task_spec: Dict[str, Any],
    agent_inst: LuminaAgent,
    code_src: str,
    program: Sequence[Instruction],
) -> Optional[str]:
    """
    Compiled from `AMB.SOL.sol_thm_mass_deficit_barrier`:
    Catches `ASSERT_MASS(reg, min_mass)` guaranteed to fail because `reg` was never charged
    (initial unprimed mass = 5.0 + 0.0 = 5.0) or `min_mass` exceeds total physical capacity.
    """
    if any(inst.op.upper() in ("JUMP", "JUMP_IF_ACTIVE", "JUMP_IF_COLLAPSED", "CALL") for inst in program):
        return None

    reg_ever_charged: Dict[str, bool] = {"A": False, "B": False, "C": False, "D": False}
    MAX_PHYSICAL_REG_MASS = 45.0  # Host (20) + Battery (20) physical saturation ceiling

    for inst in program:
        op = inst.op.upper()
        if op in ("LOAD", "LOAD_INDIRECT"):
            reg_ever_charged[inst.args[0]] = True
        elif op == "COPY":
            if reg_ever_charged.get(inst.args[0], False):
                reg_ever_charged[inst.args[1]] = True
        elif op in ("XOR", "XNOR", "AND", "AND_MS", "OR", "OR_MS", "NAND", "NOR", "NOT", "CMOVE"):
            dst = inst.args[0] if inst.args else "C"
            reg_ever_charged[dst] = True
        elif op == "CLEAR":
            reg_ever_charged[inst.args[0]] = False
        elif op == "ASSERT_MASS":
            reg, min_mass = str(inst.args[0]), float(inst.args[1])
            if (not reg_ever_charged.get(reg, False)) and min_mass > 5.05:
                return (
                    f"[AMB Channel II Pruned: sol_thm_mass_deficit_barrier] "
                    f"ASSERT_MASS({reg}, {min_mass}) on uncharged register (mass=5.0 < {min_mass})."
                )
            if min_mass > MAX_PHYSICAL_REG_MASS:
                return (
                    f"[AMB Channel II Pruned: sol_thm_mass_deficit_barrier] "
                    f"ASSERT_MASS({reg}, {min_mass}) exceeds physical register capacity."
                )
    return None


def pass_gf2_affine_degree_barrier(
    task_name: str,
    task_spec: Dict[str, Any],
    agent_inst: LuminaAgent,
    code_src: str,
    program: Sequence[Instruction],
) -> Optional[str]:
    """
    Phase 3 Ontological Genesis Pass (`AMB.SOL.sol_genesis_gf2_affine_parity_barrier`):
    Prunes pure affine (`XOR`/`NOT`/copy) circuits whenever a target task output has
    odd 2D `GF(2)` subcube parity (`algDeg >= 2`, e.g., `cout` or `multiplexer.out`).
    """
    if task_spec.get("is_sequential"):
        return None
    flow_fn = _extract_flow_ast(code_src)
    if flow_fn is None or any(not isinstance(st, ast.Assign) for st in flow_fn.body):
        return None

    def _is_pure_affine_ast(node: ast.AST) -> bool:
        if isinstance(node, (ast.Name, ast.Attribute)):
            return True
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.Invert, ast.Not)):
            return _is_pure_affine_ast(node.operand)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitXor):
            return _is_pure_affine_ast(node.left) and _is_pure_affine_ast(node.right)
        return False

    var_is_affine: Dict[str, bool] = {k: True for k in task_spec["inputs"].keys()}
    for st in flow_fn.body:
        assert isinstance(st, ast.Assign)
        tgt = st.targets[0]
        t_name = tgt.attr if isinstance(tgt, ast.Attribute) else (tgt.id if isinstance(tgt, ast.Name) else "")
        is_aff = _is_pure_affine_ast(st.value)
        # Also verify referenced variables are themselves affine
        for sub in ast.walk(st.value):
            if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name) and sub.value.id == "self":
                if not var_is_affine.get(sub.attr, False):
                    is_aff = False
        var_is_affine[t_name] = is_aff

    out_keys = list(task_spec["outputs"].keys())
    for out_idx, out_k in enumerate(out_keys):
        # Find agent variable mapped to this task output basin
        target_basin = task_spec["outputs"][out_k]
        mapped_vars = [v for v, b in agent_inst.outputs.items() if b == target_basin]
        if len(mapped_vars) == 1 and var_is_affine.get(mapped_vars[0], False):
            if compute_2d_gf2_subcube_parity(task_spec["input_space"], task_spec["expected_fn"], out_idx):
                return (
                    f"[AMB Phase 3 Genesis Pruned: sol_genesis_gf2_affine_parity_barrier] "
                    f"Output '{out_k}' has GF(2) algebraic degree >= 2, but candidate AST is pure affine (deg <= 1)."
                )
    return None


def compute_symmetric_input_orbits(
    task_spec: Dict[str, Any],
    agent_inst: LuminaAgent,
    code_src: str,
) -> Tuple[List[Tuple[int, ...]], Optional[str]]:
    """
    Compiled from `AMB.SOL.sol_thm_symmetric_input_orbit_quotient`:
    Determines all input-axis swap symmetries shared by BOTH `task_spec` AND `code_src`,
    returning `(canonical_orbit_representatives, canonical_program_signature)`.
    """
    if task_spec.get("is_sequential"):
        return [], None

    inp_space = list(task_spec["input_space"])
    flow_fn = _extract_flow_ast(code_src)
    if flow_fn is None or any(not isinstance(st, ast.Assign) for st in flow_fn.body):
        return inp_space, None

    # Build exact pure straight-line boolean table across `inp_space` (arity <= 6)
    in_keys = list(task_spec["inputs"].keys())
    if dict(agent_inst.inputs) != dict(task_spec["inputs"]) or dict(agent_inst.outputs) != dict(task_spec["outputs"]):
        return inp_space, None
    out_keys = list(task_spec["outputs"].keys())
    arity = len(in_keys)
    if arity > 6:
        return inp_space, None

    prog_table: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
    for pt in inp_space:
        env: Dict[str, int] = {in_keys[idx]: int(pt[idx]) for idx in range(arity)}
        for st in flow_fn.body:
            assert isinstance(st, ast.Assign)
            tgt = st.targets[0]
            t_name = tgt.attr if isinstance(tgt, ast.Attribute) else (tgt.id if isinstance(tgt, ast.Name) else "")
            val = _eval_pure_bool_expr(st.value, env)
            if val is None:
                return inp_space, None
            env[t_name] = val
        if any(ok not in env for ok in out_keys):
            return inp_space, None
        prog_table[tuple(pt)] = tuple(env[ok] for ok in out_keys)

    canon_prog_sig = "|".join(f"{pt}:{prog_table[tuple(pt)]}" for pt in sorted(inp_space))

    # Identify all valid swap generators (i, j) preserving BOTH task.expected_fn AND candidate semantics
    exp_fn = task_spec["expected_fn"]
    valid_swaps: List[Tuple[int, int]] = []
    for i in range(arity):
        for j in range(i + 1, arity):
            both_sym = True
            for pt in inp_space:
                t_pt = tuple(pt)
                sw = list(t_pt)
                sw[i], sw[j] = sw[j], sw[i]
                t_sw = tuple(sw)
                if exp_fn(*t_pt) != exp_fn(*t_sw) or prog_table.get(t_pt) != prog_table.get(t_sw):
                    both_sym = False
                    break
            if both_sym:
                valid_swaps.append((i, j))

    if not valid_swaps:
        return inp_space, canon_prog_sig

    # Compute connected orbit components under `valid_swaps` and select lexicographically minimal rep!
    visited: Set[Tuple[int, ...]] = set()
    orbit_reps: List[Tuple[int, ...]] = []
    inp_set = set(inp_space)
    for pt in inp_space:
        t_pt = tuple(pt)
        if t_pt in visited:
            continue
        orbit: Set[Tuple[int, ...]] = {t_pt}
        stack = [t_pt]
        while stack:
            cur = stack.pop()
            for i, j in valid_swaps:
                nxt_l = list(cur)
                nxt_l[i], nxt_l[j] = nxt_l[j], nxt_l[i]
                nxt = tuple(nxt_l)
                if nxt in inp_set and nxt not in orbit:
                    orbit.add(nxt)
                    stack.append(nxt)
        visited |= orbit
        orbit_reps.append(min(orbit))

    return orbit_reps, canon_prog_sig


# ===========================================================================
# 2. Realizer Registry (`R`) & Instrumented Live `SOLEngine` Inventor Runner
# ===========================================================================
PASS_FUNCTIONS: Dict[str, Callable[..., Any]] = {
    "pass_input_insulation_barrier": pass_input_insulation_barrier,
    "pass_causal_cone_barrier": pass_causal_cone_barrier,
    "pass_mass_deficit_barrier": pass_mass_deficit_barrier,
    "pass_symmetric_orbit_quotient": compute_symmetric_input_orbits,
    "pass_gf2_affine_degree_barrier": pass_gf2_affine_degree_barrier,
}


def get_transform_hashes() -> Dict[str, str]:
    """Computes deterministic SHA-256 hashes of compiled Python transforms for `bindsTransform`."""
    return {
        pid: sha256_text(textwrap.dedent(inspect.getsource(fn)))
        for pid, fn in PASS_FUNCTIONS.items()
    }


@dataclass
class EvaluationTelemetry:
    passed: bool
    message: str
    pde_rk4_steps: int
    guard_and_dispatch_ops: int
    wall_ms: float
    pruned_or_quotiented_by: str = "none"
    ast_rewrites_applied: int = 0
    rewritten_by: Tuple[str, ...] = ()


class AMBRealizerRegistry:
    """Preorder-enriched monoid of `K_0`-admitted passes active inside `AMBAcceleratedInventor`."""

    def __init__(self) -> None:
        self.admitted_ast_rewrites: List[Tuple[str, int, Callable[[str], Tuple[str, int]]]] = []
        self.admitted_barrier_passes: List[Tuple[str, int, Callable[..., Optional[str]]]] = []
        self.symmetry_quotient_active: bool = False
        self.symmetry_guard_ops: int = 0
        self.admitted_capsule_ids: List[str] = []
        self._orbit_memo: Dict[Tuple[str, str], Tuple[bool, str]] = {}

    def clear_memo(self) -> None:
        self._orbit_memo.clear()

    def clone(self) -> "AMBRealizerRegistry":
        c = AMBRealizerRegistry()
        c.admitted_ast_rewrites = list(self.admitted_ast_rewrites)
        c.admitted_barrier_passes = list(self.admitted_barrier_passes)
        c.symmetry_quotient_active = self.symmetry_quotient_active
        c.symmetry_guard_ops = self.symmetry_guard_ops
        c.admitted_capsule_ids = list(self.admitted_capsule_ids)
        return c

    def compile_and_admit(
        self,
        capsule: SymbolicConjectureCapsule | GenesisConjectureCapsule,
        dynamic_ast_rewrite: Optional[Callable[[str], Tuple[str, int]]] = None,
        dynamic_barrier_fn: Optional[Callable[..., Optional[str]]] = None,
    ) -> None:
        pid = capsule.target_pass_id
        self.admitted_capsule_ids.append(capsule.capsule_id)
        if dynamic_ast_rewrite is not None:
            self.admitted_ast_rewrites.append((pid, capsule.guard.worst_case_ops, dynamic_ast_rewrite))
        elif dynamic_barrier_fn is not None:
            self.admitted_barrier_passes.append((pid, capsule.guard.worst_case_ops, dynamic_barrier_fn))
        elif pid == "pass_symmetric_orbit_quotient":
            self.symmetry_quotient_active = True
            self.symmetry_guard_ops = capsule.guard.worst_case_ops
        elif pid in PASS_FUNCTIONS:
            self.admitted_barrier_passes.append(
                (pid, capsule.guard.worst_case_ops, PASS_FUNCTIONS[pid])
            )


class AMBAcceleratedInventor:
    """
    Opt-in Theorem-Accelerated Wrapper around `agentic_inventor.py` (`LuminaCompiler` + `LogosVM` + `SOLEngine`).
    Measures exact `ManifoldGroup.step` RK4 PDE step counts and preserves 100% verdict equivalence.
    """

    def __init__(self, registry: Optional[AMBRealizerRegistry] = None) -> None:
        self.registry = registry or AMBRealizerRegistry()

    @staticmethod
    def compile_lumina_source(code_src: str) -> Tuple[Type[LuminaAgent], LuminaAgent, List[Instruction]]:
        local_vars: Dict[str, Any] = {}
        exec_globals = {"LuminaAgent": LuminaAgent, "LuminaCompiler": LuminaCompiler}
        exec(code_src, exec_globals, local_vars)
        agent_cls = None
        for _, val in local_vars.items():
            if isinstance(val, type) and issubclass(val, LuminaAgent) and val is not LuminaAgent:
                agent_cls = val
                break
        if agent_cls is None:
            raise ValueError("No LuminaAgent subclass found in candidate source.")
        agent_cls._source = code_src  # type: ignore[attr-defined]
        agent_inst = agent_cls()
        program = LuminaCompiler.compile_agent(agent_cls)
        return agent_cls, agent_inst, program

    def evaluate_candidate(
        self, task_name: str, code_src: str, use_amb_passes: bool = True
    ) -> EvaluationTelemetry:
        t0 = time.perf_counter()
        task_spec = sol_inventor.TASKS[task_name]

        effective_code_src = code_src
        guard_ops = 0
        total_ast_rewrites = 0
        applied_rw_ids: List[str] = []

        if use_amb_passes:
            # Discrimination-tree dispatch overhead O(log(1 + |C_t|))
            n_passes = (
                len(self.registry.admitted_ast_rewrites)
                + len(self.registry.admitted_barrier_passes)
                + (1 if self.registry.symmetry_quotient_active else 0)
            )
            if n_passes > 0:
                guard_ops += max(1, int(n_passes.bit_length()))

            # 0. Execute admitted Channel Ia exact AST supercompilation rewrites prior to Lumina compilation
            for rw_pid, rw_cost, rw_fn in self.registry.admitted_ast_rewrites:
                guard_ops += rw_cost
                effective_code_src, hits = rw_fn(effective_code_src)
                if hits > 0:
                    total_ast_rewrites += hits
                    applied_rw_ids.append(rw_pid)

        _, agent_inst, program = self.compile_lumina_source(effective_code_src)

        if use_amb_passes:
            # 1. Execute admitted Channel II & Phase 3 Genesis barrier passes
            for pid, g_cost, pass_fn in self.registry.admitted_barrier_passes:
                guard_ops += g_cost
                prune_msg = pass_fn(task_name, task_spec, agent_inst, effective_code_src, program)
                if prune_msg is not None:
                    dt_ms = (time.perf_counter() - t0) * 1000.0
                    return EvaluationTelemetry(
                        passed=False,
                        message=prune_msg,
                        pde_rk4_steps=0,
                        guard_and_dispatch_ops=guard_ops,
                        wall_ms=dt_ms,
                        pruned_or_quotiented_by=pid,
                        ast_rewrites_applied=total_ast_rewrites,
                        rewritten_by=tuple(applied_rw_ids),
                    )

        # 2. Determine input trials (full `input_space` vs. Channel III canonical symmetry orbits)
        inputs_to_test: List[Any] = []
        canon_sig: Optional[str] = None
        used_quotient = False

        if task_spec.get("is_sequential"):
            inputs_to_test = [None]
        elif use_amb_passes and self.registry.symmetry_quotient_active:
            guard_ops += self.registry.symmetry_guard_ops
            orbit_reps, canon_sig = compute_symmetric_input_orbits(task_spec, agent_inst, effective_code_src)
            if canon_sig is not None and (task_name, canon_sig) in self.registry._orbit_memo:
                cached_ok, cached_msg = self.registry._orbit_memo[(task_name, canon_sig)]
                dt_ms = (time.perf_counter() - t0) * 1000.0
                return EvaluationTelemetry(
                    passed=cached_ok,
                    message=f"[AMB Channel III AST-Equivalence Memo] {cached_msg}",
                    pde_rk4_steps=0,
                    guard_and_dispatch_ops=guard_ops,
                    wall_ms=dt_ms,
                    pruned_or_quotiented_by="pass_symmetric_orbit_quotient_memo",
                    ast_rewrites_applied=total_ast_rewrites,
                    rewritten_by=tuple(applied_rw_ids),
                )
            inputs_to_test = orbit_reps
            used_quotient = len(orbit_reps) < len(task_spec["input_space"])
        else:
            inputs_to_test = list(task_spec["input_space"])

        # 3. Execute physical `SOLEngine` RK4 PDE simulation via `agentic_inventor.run_trial`
        pde_steps = 0
        orig_step = ManifoldGroup.step

        def counted_step(group_self: ManifoldGroup, dt: float = 0.05) -> None:
            nonlocal pde_steps
            pde_steps += 1
            orig_step(group_self, dt)

        ManifoldGroup.step = counted_step  # type: ignore[method-assign]
        try:
            passed_all = True
            final_msg = "All verification checks passed!"
            for trial_in in inputs_to_test:
                _, ok, msg = sol_inventor.run_trial(task_name, trial_in, program)
                if not ok:
                    passed_all = False
                    final_msg = f"Failed on input {trial_in}: {msg}" if trial_in is not None else msg
                    break
        finally:
            ManifoldGroup.step = orig_step  # type: ignore[method-assign]

        if use_amb_passes and self.registry.symmetry_quotient_active and canon_sig is not None:
            self.registry._orbit_memo[(task_name, canon_sig)] = (passed_all, final_msg)

        dt_ms = (time.perf_counter() - t0) * 1000.0
        tag = (
            "pass_symmetric_orbit_quotient"
            if used_quotient
            else (applied_rw_ids[0] if applied_rw_ids else "none")
        )
        return EvaluationTelemetry(
            passed=passed_all,
            message=final_msg,
            pde_rk4_steps=pde_steps,
            guard_and_dispatch_ops=guard_ops,
            wall_ms=dt_ms,
            pruned_or_quotiented_by=tag,
            ast_rewrites_applied=total_ast_rewrites,
            rewritten_by=tuple(applied_rw_ids),
        )
