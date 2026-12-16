#!/usr/bin/env python3
"""
Stage 2: Adversarial "Referee 2" Premise Audit & Executable Seam Falsification
===============================================================================
Targets `autopoietic_mathematical_bootstrapping.md` (v1.0) across six formal seams
(Seams A, B, C, D, E, F). Every critique is backed by an executable counterexample
and an SMT (Z3) or symbolic (SymPy) verification of the exact mathematical patch.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import Callable, Dict, List, Set, Tuple

import sympy as sp
import z3


# ---------------------------------------------------------------------------
# Seam A: Approximate Fast-Forwarding (eps_tol > 0) vs. Theorem 1 Transitivity
# ---------------------------------------------------------------------------
def audit_seam_a() -> Dict[str, object]:
    print("[Seam A] Auditing eps_tol > 0 fast-forwarding vs. Theorem 1 transitivity...")

    # A.1 Z3 Counterexample: Stepwise eps_tol proximity fails safety transitivity
    eps_tol = z3.RealVal("0.04")
    delta_safe = z3.RealVal("0.15")
    T = 4
    xs = [z3.Real(f"x_{t}") for t in range(T + 1)]

    s_falsify = z3.Solver()
    s_falsify.add(xs[0] == z3.RealVal("0.0"))
    for t in range(T):
        # Each upgrade step obeys |x_{t+1} - x_t| <= eps_tol (Channel I v1.0)
        s_falsify.add(z3.Abs(xs[t + 1] - xs[t]) <= eps_tol)
    # Violation of base safety envelope |x_T - x_0| > delta_safe
    s_falsify.add(z3.Abs(xs[T] - xs[0]) > delta_safe)
    res_falsify = s_falsify.check()
    assert res_falsify == z3.sat, "Expected Z3 counterexample to eps_tol transitivity!"
    model = s_falsify.model()
    drift_val = float(model.eval(xs[T] - xs[0]).as_decimal(6).rstrip("?"))

    # A.2 Dynamical Bistable Basin-Flip Counterexample (Lipschitz L = 1.5 > 1)
    # True base step: M_0(x) = clamp(1.5 * x, -1, 1); safety observable = sign(x)
    def m0_step(x: float) -> float:
        return max(-1.0, min(1.0, 1.5 * x))

    x_init = 0.025  # Safely inside positive attractor basin (+1)
    # Suppose 3 successive Channel I upgrades each introduce -0.01 bias (|err| <= 0.01)
    # composed across k = 4 macro-steps
    x_true = x_init
    x_approx = x_init
    per_upgrade_bias = -0.01
    num_upgrades = 3
    for _ in range(4):
        x_true = m0_step(x_true)
        x_approx = max(-1.0, min(1.0, 1.5 * x_approx + num_upgrades * per_upgrade_bias))
    assert x_true > 0 and x_approx < 0, "Expected basin sign flip (+1 -> -1)!"

    # A.3 Z3 Universal Soundness Proof of Patch A (Interval-Enclosure Refinement)
    # Represent each substrate E_t's abstraction at x as interval [l_t, u_t].
    # Base safety: m0_x in [l_0, u_0] subseteq [safe_l, safe_u].
    # Refinement E_{t+1} <= E_t: m0_x in [l_{t+1}, u_{t+1}] and [l_{t+1}, u_{t+1}] subseteq [l_t, u_t].
    s_patch = z3.Solver()
    m0_x, safe_l, safe_u = z3.Reals("m0_x safe_l safe_u")
    ls = [z3.Real(f"l_{t}") for t in range(T + 1)]
    us = [z3.Real(f"u_{t}") for t in range(T + 1)]

    # Base specification holds at t = 0
    s_patch.add(safe_l <= ls[0], ls[0] <= m0_x, m0_x <= us[0], us[0] <= safe_u)
    # Stepwise interval-enclosure refinement across T upgrades
    for t in range(T):
        s_patch.add(ls[t] <= ls[t + 1], ls[t + 1] <= m0_x, m0_x <= us[t + 1], us[t + 1] <= us[t])
    # Attempt to falsify base safety at epoch T:
    s_patch.add(z3.Or(ls[T] < safe_l, us[T] > safe_u, m0_x < ls[T], m0_x > us[T]))
    assert s_patch.check() == z3.unsat, "Interval-enclosure refinement must be universally sound!"

    print(
        f"  -> Falsified v1.0 eps_tol transitivity: Z3 drift={drift_val:.3f} > 0.15; "
        f"bistable trajectory flipped ({x_true:+.3f} vs {x_approx:+.3f})."
    )
    print("  -> Z3 UNSAT verified: Interval-enclosure refinement restores Theorem 1 soundness.")
    return {
        "z3_drift_witness": drift_val,
        "true_basin_end": x_true,
        "approx_basin_end": x_approx,
        "patch_unsat_verified": True,
    }


# ---------------------------------------------------------------------------
# Seam B: Theorem 2 Fixed-Budget Scaling vs. Theorem 3 Linear Dispatch Overhead
# ---------------------------------------------------------------------------
def audit_seam_b() -> Dict[str, object]:
    print("[Seam B] Auditing Theorem 2 fixed-budget horizon vs. Theorem 3 pass overhead...")

    # B.1 Symbolic derivation of coupled horizon equation & ignition threshold in SymPy
    B_sym, b_sym, c_T, c_next, E_T, eta_next, d_sym = sp.symbols(
        "B b c_T c_next E_T eta_next d", positive=True
    )
    # Cost of depth d after cumulative compression E_T = prod_{t=1}^T eta_t and dispatch cost c_T:
    # W_T(d) = c_T * b^(d / E_T) <= B
    sol_d = sp.solve(sp.Eq(c_T * b_sym ** (d_sym / E_T), B_sym), d_sym)[0]
    expected_expr = E_T * sp.log(B_sym / c_T) / sp.log(b_sym)
    assert sp.simplify(sol_d - expected_expr) == 0, "Symbolic coupled horizon derivation mismatch!"

    # Marginal horizon expansion condition d_max(T+1) > d_max(T):
    # (E_T * eta_next) * ln(B / c_next) > E_T * ln(B / c_T)
    # <=> c_next / c_T < (B / c_T)^(1 - 1/eta_next)
    B = 1024.0
    b = 2.0

    # B.2 Regime 1 (Failed Ignition): delta_match = 64.0 >= B^(1 - 1/1.25) - 1 = 3.0
    # Even T=1 shrinks reachable depth (4.97 < 10.0)!
    d0 = math.log(B, b)
    d1_failed = 1.25 * math.log(B / (1.0 + 64.0), b)
    assert d1_failed < d0, "High dispatch overhead must fail even T=1 ignition!"

    # B.3 Regime 2 (Pre-Saturation Takeoff followed by Linear Overhead Collapse):
    # eta = 1.25, delta_match = 2.0 < B^(0.2) - 1 = 3.0 (Ignites! Peaks, then collapses to 0 at T >= 512)
    eta = 1.25
    delta_match = 2.0

    def exact_d_max_linear(T: int) -> float:
        c = 1.0 + T * delta_match
        if c >= B:
            return 0.0
        return (eta**T) * math.log(B / c, b)

    def exact_d_max_trie_compacted(T: int, delta_trie: float = 0.5, c_max_passes: int = 64) -> float:
        active_passes = min(T, c_max_passes)
        c = 1.0 + delta_trie * math.log2(1.0 + active_passes)
        if c >= B:
            return 0.0
        return (eta**T) * math.log(B / c, b)

    # Check takeoff window T = 0..20 and collapse at T = 512
    linear_window = {t: exact_d_max_linear(t) for t in range(0, 30)}
    assert linear_window[1] > linear_window[0], "Must ignite when 1 + delta_match < B^(1 - 1/eta)!"
    assert linear_window[15] > 10.0 * linear_window[0], "Pre-saturation multiplicative scaling verified!"
    naive_T512 = (eta**512) * math.log(B, b)
    actual_linear_T512 = exact_d_max_linear(512)
    trie_T30 = exact_d_max_trie_compacted(30)
    assert actual_linear_T512 == 0.0 and naive_T512 > 1e40, (
        "Linear dispatch overhead must collapse reachable depth to 0 once c(T) >= B!"
    )
    assert trie_T30 > linear_window[29], "Trie indexing + pass compaction dominates linear dispatch!"

    print(
        f"  -> Discovered exact Ignition Threshold 1 + delta_match < B^(1 - 1/eta): "
        f"delta=64 fails T=1 ({d1_failed:.2f} < {d0:.2f}); delta=2 ignites ({linear_window[1]:.2f} > {d0:.2f})."
    )
    print(
        f"  -> Falsified unguarded Thm 2.2 at T=512: actual_linear={actual_linear_T512:.2f} (collapsed to 0), "
        f"while pre-saturation T=15 reaches d={linear_window[15]:.2f} and trie+compaction T=30 reaches {trie_T30:.2f}."
    )
    return {
        "d0": d0,
        "d1_failed_ignition": d1_failed,
        "d1_ignited": linear_window[1],
        "d15_linear": linear_window[15],
        "d512_linear_collapsed": actual_linear_T512,
        "d30_trie_compacted": trie_T30,
    }


# ---------------------------------------------------------------------------
# Seam C: Computability & Finite Telescoping of Epistemic MDL (Delta I_MDL)
# ---------------------------------------------------------------------------
def audit_seam_c() -> Dict[str, object]:
    print("[Seam C] Auditing computable Typed-AST + Residual MDL functional...")

    # Explicit O(|T_t| + |D|) computable code-length functional:
    # L_comp(T_t, D | L_t) = sum_{stmt in Interface(T_t, L_t)} bits(stmt)
    #                      + sum_{d in D \ Entailed_B(T_t)} bits(d)
    def compute_mdl_length(
        interface_bits: List[int], corpus_bits: Dict[str, int], entailed_ids: Set[str]
    ) -> int:
        stmt_cost = sum(interface_bits)
        residual_cost = sum(bits for cid, bits in corpus_bits.items() if cid not in entailed_ids)
        return stmt_cost + residual_cost

    corpus = {f"claim_{i}": 40 for i in range(10)}  # 400 bits of empirical anomalies
    l0 = compute_mdl_length([], corpus, set())
    assert l0 == 400

    # 1. Tautology (28 bits, entails 0 empirical claims):
    l_after_taut = compute_mdl_length([28], corpus, set())
    delta_taut = l0 - l_after_taut
    assert delta_taut == -28 < 0, "Tautology must yield strictly negative computable MDL gain!"

    # 2. Unifying theorem (55 bits, entails 6 empirical claims = 240 bits):
    l_after_thm = compute_mdl_length([55], corpus, {f"claim_{i}" for i in range(6)})
    delta_thm = l0 - l_after_thm
    assert delta_thm == 185 > 0, "Unifying theorem must yield positive computable MDL gain!"

    # 3. Z3 proof of telescoping upper bound across arbitrary K promotions on frozen D:
    K = 6
    Ls = [z3.Int(f"L_{k}") for k in range(K + 1)]
    deltas = [z3.Int(f"dMDL_{k}") for k in range(K)]
    s_mdl = z3.Solver()
    for k in range(K + 1):
        s_mdl.add(Ls[k] >= 0)  # Non-negative bit-lengths
    for k in range(K):
        s_mdl.add(deltas[k] == Ls[k] - Ls[k + 1])
    # Can cumulative MDL gain ever exceed initial description length L_0?
    s_mdl.add(z3.Sum(deltas) > Ls[0])
    assert s_mdl.check() == z3.unsat, "Cumulative computable MDL gain must be bounded by L_0!"

    print(
        f"  -> Verified O(|T|+|D|) computable MDL: delta_taut={delta_taut} bits, "
        f"delta_unifying=+{delta_thm} bits, Z3 telescoping bound <= L_0 UNSAT verified."
    )
    return {"delta_taut": delta_taut, "delta_thm": delta_thm}


# ---------------------------------------------------------------------------
# Seam D: Preorder-Enriched Functoriality of R & Universe-Stratified Reflection
# ---------------------------------------------------------------------------
def audit_seam_d() -> Dict[str, object]:
    print("[Seam D] Auditing categorical functoriality of R and stratified reflection...")

    # D.1 Falsify strict extensional equality of pass composition (phase-ordering difference),
    # while verifying preorder-enriched monoid soundness (both refine E_0).
    # Base interval enclosure on x in [0, 10]: E_0(x) = [0, 20] (true value f(x) = x)
    # Pass c_1 clamps upper bound via invariant f(x) <= 12: [l, min(u, 12)]
    # Pass c_2 tightens upper bound via affine scaling if u <= 15: [l, u - 2] if u >= 12 else [l, u]
    def c1(interval: Tuple[int, int]) -> Tuple[int, int]:
        l, u = interval
        return (l, min(u, 12))

    def c2(interval: Tuple[int, int]) -> Tuple[int, int]:
        l, u = interval
        return (l, u - 2) if u == 12 else (l, min(u, 14))

    e0 = (0, 20)
    c2_after_c1 = c2(c1(e0))  # c1 -> (0, 12), c2 -> (0, 10)
    c1_after_c2 = c1(c2(e0))  # c2 -> (0, 14), c1 -> (0, 12)
    assert c2_after_c1 != c1_after_c2, "Pass composition is non-commutative up to strict equality!"
    # Yet both refine e0 and preserve true range [0, 10]:
    for out in (c2_after_c1, c1_after_c2):
        assert e0[0] <= out[0] <= 0 and 10 <= out[1] <= e0[1]

    # D.2 Z3 Falsification of Unstratified Universal Self-Reflection (Tarski/Lob Diagonalization)
    s_unstrat = z3.Solver()
    Expr = z3.DeclareSort("Expr")
    true_pred = z3.Function("TruePred", Expr, z3.BoolSort())
    decide_fn = z3.Function("DecideFn", Expr, z3.BoolSort())
    e = z3.Const("e", Expr)
    e_liar = z3.Const("e_liar", Expr)

    # Unstratified assumption: total decision procedure is sound & complete for its own truth,
    # and syntax Expr quotes `not (decide_fn(x) == true)` via diagonal term e_liar:
    s_unstrat.add(z3.ForAll([e], decide_fn(e) == true_pred(e)))
    s_unstrat.add(true_pred(e_liar) == z3.Not(decide_fn(e_liar)))
    assert s_unstrat.check() == z3.unsat, "Unstratified self-reflection must be inconsistent (UNSAT)!"

    # Stratified universe reflection: Expr_0 -> Prop_1 (soundness without self-quotation)
    s_strat = z3.Solver()
    Expr0 = z3.DeclareSort("Expr0")
    denote1 = z3.Function("Denote1", Expr0, z3.BoolSort())
    decide0 = z3.Function("Decide0", Expr0, z3.BoolSort())
    e0_var = z3.Const("e0", Expr0)
    s_strat.add(z3.ForAll([e0_var], z3.Implies(decide0(e0_var), denote1(e0_var))))
    # Witness non-trivial decidable fragment (some true & decided, some undecided)
    a_true, a_false = z3.Consts("a_true a_false", Expr0)
    s_strat.add(decide0(a_true) == True, denote1(a_false) == False)
    assert s_strat.check() == z3.sat, "Stratified reflection u -> u+1 must be consistent (SAT)!"
    m_strat = s_strat.model()
    assert z3.is_false(m_strat.eval(decide0(a_false))), "Soundness must force decide0(a_false) == False!"

    print(
        f"  -> Verified preorder-enriched refinement under phase ordering ({c2_after_c1} vs {c1_after_c2})."
    )
    print("  -> Z3 verified: unstratified reflection is UNSAT; stratified u -> u+1 reflection is SAT & sound.")
    return {"c2_c1": c2_after_c1, "c1_c2": c1_after_c2}


# ---------------------------------------------------------------------------
# Seam E: Hidden Bug in Theorem 3 — Measure Drift mu_t & Horizon Re-Entry
# ---------------------------------------------------------------------------
def audit_seam_e() -> Dict[str, object]:
    print("[Seam E] Auditing hidden Theorem 3 bugs: time-varying mu_t and non-monotone H_B re-entry...")

    # E.1 Counterexample 1: Time-varying frontier measure mu_t diverges!
    # Stationary reference measure on tasks q = 1, 2, ... is mu_0(q) = 2^(-q), sum = 1.
    # Suppose epoch t unlocks task q = t, and adaptive frontier measure mu_t conditions on unsolved tasks >= t:
    # mu_t(q) = 2^(-(q - t + 1)) for q >= t. Then mu_t({t}) = 0.5 at EVERY epoch t!
    T_epochs = 10
    adaptive_sum = sum(0.5 for _ in range(1, T_epochs + 1))  # 5.0 > 1.0!
    assert adaptive_sum > 1.0, "Adaptive mu_t must violate v1.0 claim sum(Delta H_B) <= 1!"

    # E.2 Counterexample 2: Even with FIXED mu_0, non-monotone H_B (due to dispatch overhead) double-counts!
    # Tasks q1 (mu_0 = 0.6), q2 (mu_0 = 0.3), q3 (mu_0 = 0.1).
    # H_0 = {q1}
    # H_1 = {q2}          (pass 1 unlocks q2, but overhead pushes borderline q1 over budget B!)
    # H_2 = {q1, q2, q3}  (pass 2 speeds q1 back under B and unlocks q3)
    mu0 = {"q1": 0.6, "q2": 0.3, "q3": 0.1}
    H_seq = [{"q1"}, {"q2"}, {"q1", "q2", "q3"}]
    naive_fixed_mu_sum = sum(
        sum(mu0[q] for q in (H_seq[t + 1] - H_seq[t])) for t in range(len(H_seq) - 1)
    )
    # Step 0->1 gains q2 (0.3); Step 1->2 re-gains q1 (0.6) + q3 (0.1) => total 1.0,
    # even though q1 was ALREADY in H_0 (initial available residual mass was only 1 - 0.6 = 0.4, or add 1 more flip -> > 1.0)!
    H_seq_osc = [{"q1"}, {"q2"}, {"q1", "q2"}, {"q2", "q3"}, {"q1", "q2", "q3"}]
    naive_osc_sum = sum(
        sum(mu0[q] for q in (H_seq_osc[t + 1] - H_seq_osc[t])) for t in range(len(H_seq_osc) - 1)
    )
    assert naive_osc_sum > 1.0, f"Expected double-counting sum > 1.0, got {naive_osc_sum}"

    # E.3 Patch Verification (Z3 Universal Proof):
    # Anchor against stationary mu_0 over cumulative monotone union H_bar_t = Union_{k<=t} H_k.
    # Delta H_bar_t = mu_0(H_{t+1} \ H_bar_t).
    # Verify via Z3 over arbitrary finite task universe and arbitrary non-monotone sequence H_0..H_4:
    s_hor = z3.Solver()
    n_tasks = 4
    n_steps = 4
    weights = [z3.Real(f"w_{i}") for i in range(n_tasks)]
    for w in weights:
        s_hor.add(w >= 0)
    s_hor.add(z3.Sum(weights) == 1)

    H_mat = [[z3.Bool(f"H_{t}_{i}") for i in range(n_tasks)] for t in range(n_steps + 1)]
    H_bar = [[False] * n_tasks for _ in range(n_steps + 1)]
    for i in range(n_tasks):
        H_bar[0][i] = H_mat[0][i]
    for t in range(1, n_steps + 1):
        for i in range(n_tasks):
            H_bar[t][i] = z3.Or(H_bar[t - 1][i], H_mat[t][i])

    patched_deltas = []
    for t in range(n_steps):
        step_gain = z3.Sum(
            [
                z3.If(z3.And(H_mat[t + 1][i], z3.Not(H_bar[t][i])), weights[i], z3.RealVal("0"))
                for i in range(n_tasks)
            ]
        )
        patched_deltas.append(step_gain)

    # Can sum of patched cumulative-union horizon gains ever exceed 1?
    s_hor.add(z3.Sum(patched_deltas) > z3.RealVal("1.0"))
    assert s_hor.check() == z3.unsat, "Patched stationary cumulative-union horizon bound must be <= 1!"

    print(
        f"  -> Falsified v1.0 Horizon sum: adaptive mu_t sum={adaptive_sum:.2f} > 1; "
        f"non-monotone re-entry sum={naive_osc_sum:.2f} > 1."
    )
    print("  -> Z3 UNSAT verified: Stationary mu_0 over cumulative union H_bar_t strictly obeys sum <= 1.")
    return {"adaptive_sum": adaptive_sum, "naive_osc_sum": naive_osc_sum}


# ---------------------------------------------------------------------------
# Seam F: Decidability & Runtime Cost Accounting of Guard Domains Omega
# ---------------------------------------------------------------------------
def audit_seam_f() -> Dict[str, object]:
    print("[Seam F] Auditing Channel I guard domain decidability and guard-cost accounting...")

    # Suppose N-step simulation costs N * 10 = 1000 ops, fast-forward f_fast costs 5 ops,
    # BUT evaluating whether x in Omega takes 1200 ops (e.g., solving an expensive auxiliary check)
    # and Omega holds on 50% of queries.
    sim_cost = 1000.0
    fast_cost = 5.0
    expensive_guard_cost = 1200.0
    p_hit = 0.5

    # Uncharged guard model (v1.0 implicit assumption):
    illusory_w_new = p_hit * fast_cost + (1.0 - p_hit) * sim_cost
    illusory_delta_w = math.log(sim_cost / illusory_w_new)

    # True wall-clock work model (v1.1 patched accounting):
    # Every query pays guard_cost; hits pay fast_cost, misses fall back to sim_cost!
    true_w_new = expensive_guard_cost + p_hit * fast_cost + (1.0 - p_hit) * sim_cost
    true_delta_w = math.log(sim_cost / true_w_new)

    assert illusory_delta_w > 0 and true_delta_w < 0, (
        "Omitting guard evaluation cost produces illusory speedup on net-slowdown passes!"
    )

    # Cheap static interval guard (cost = 4 ops, conservative under-approximation of Omega hitting 45%):
    cheap_guard_cost = 4.0
    p_static_hit = 0.45
    patched_w_new = cheap_guard_cost + p_static_hit * fast_cost + (1.0 - p_static_hit) * sim_cost
    patched_delta_w = math.log(sim_cost / patched_w_new)
    assert patched_delta_w > 0, "Cheap sound static guard yields genuine net speedup!"

    print(
        f"  -> Falsified uncharged guard accounting: illusory_delta_W={illusory_delta_w:+.3f} vs "
        f"true_delta_W={true_delta_w:+.3f}."
    )
    print(f"  -> Verified static conservative guard accounting: net_delta_W={patched_delta_w:+.3f} > 0.")
    return {
        "illusory_delta_w": illusory_delta_w,
        "true_delta_w": true_delta_w,
        "patched_delta_w": patched_delta_w,
    }


def main() -> int:
    print("=" * 72)
    print("AMB STAGE 2: EXECUTABLE SEAM FALSIFICATION & PATCH VERIFICATION SUITE")
    print("=" * 72)
    audit_seam_a()
    audit_seam_b()
    audit_seam_c()
    audit_seam_d()
    audit_seam_e()
    audit_seam_f()
    print("=" * 72)
    print("ALL 6 SEAMS FALSIFIED IN v1.0 AND VERIFIED PATCHED FOR v1.1 (EXIT 0)")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
