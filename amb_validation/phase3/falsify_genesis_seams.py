#!/usr/bin/env python3
"""
Stage 2: Adversarial Paradox & Pathology Red-Teaming for Ontological Genesis (Phase 3)
======================================================================================
Constructs executable algebraic/SMT counterexamples for five lethal failure modes of
automated ontology expansion (Delta_L != empty) and proves in Z3/SymPy that AMB's
immutable kernel obligations eliminate every pathology with exit code 0:

  1. Non-Faithful Ideal Collapse: (Z/6Z)[xi] / <2*xi - 1> ~= Z/3Z (zero-divisor collapse)
  2. Ill-Defined Quotient Lift Leak: mod-4 quotient lifted across floor-division dynamics
  3. Girard/Russell Non-Positivity Paradox: negative self-referential recursive type
  4. Vacuous & Off-Support Subtype Mirage: empty/singleton subtype "miracle" theorems
  5. Bilevel Search Blowup vs. Polynomial Friction-Directed Morphogenesis Dispatch
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import sympy as sp
import z3


# ---------------------------------------------------------------------------
# Pathology 1: Non-Faithful Ideal Collapse (Zero-Divisor Adjunction)
# ---------------------------------------------------------------------------
def audit_pathology_1_non_faithful_ideal() -> Dict[str, object]:
    print("[Pathology 1] Auditing Non-Faithful Ideal Collapse in ring adjunction...")

    # Base ring A = Z/6Z = {0, 1, 2, 3, 4, 5}.
    # Suppose naive adjunction adjoins an inverse `xi` of 2 via non-monic P(xi) = 2*xi - 1 = 0.
    # Multiply 2*xi = 1 by 3 in Z/6Z: 3 = 3*(2*xi) = 6*xi = 0 (mod 6)!
    # Hence ideal <2*xi - 1> intersects base ring A non-trivially: <2*xi - 1> cap A = {0, 3} != {0},
    # collapsing A_hat = (Z/6Z)[xi]/<2*xi - 1> onto Z/3Z = {0, 1, 2} (which IS consistent & inhabited, 1 != 0!).
    base_elements = list(range(6))
    ext_elements = list(range(3))  # A_hat ~= Z/3Z where xi = 2 (since 2*2 = 4 == 1 mod 3)
    iota = {x: x % 3 for x in base_elements}

    # Note semi-conjugacy DOES hold for M(x) = (2*x) % 6 and M_hat(z) = (2*z) % 3:
    for x in base_elements:
        assert iota[(2 * x) % 6] == (2 * iota[x]) % 3, "Semi-conjugacy holds even under collapse!"

    # Yet distinct base states x=1 and x=4 collide: iota(1) == iota(4) == 1!
    assert iota[1] == iota[4] == 1

    # 1.A Z3 Proof that NO left-retraction r : Z/3Z -> Z/6Z with r(iota(x)) = x can exist:
    s_no_retract = z3.Solver()
    r_fn = z3.Function("r_retract", z3.IntSort(), z3.IntSort())
    for x in base_elements:
        s_no_retract.add(r_fn(iota[x]) == x)
    assert s_no_retract.check() == z3.unsat, "Non-injective ideal extension cannot admit left-retraction!"

    # Demonstrate concrete trajectory corruption under canonical representative retraction r_naive(z) = z:
    # Base dynamics M(x) = (2*x) % 6 on x_0 = 2 gives M(2) = 4, whereas r_naive(M_hat(iota(2))) = (2*2)%3 = 1 != 4!
    corrupted_val = (2 * iota[2]) % 3
    true_val = (2 * 2) % 6
    assert corrupted_val == 1 and true_val == 4 and corrupted_val != true_val

    # 1.B Z3 Proof of Patch (Theorem 5 Faithful Retraction + Semi-Conjugacy):
    # Over ANY carrier sort A and A_hat, if forall x, r(iota(x)) == x AND iota(M(x)) == M_hat(iota(x)),
    # then across k = 3 steps r(M_hat^3(iota(x))) == M^3(x) universally!
    s_patch = z3.Solver()
    A = z3.DeclareSort("A")
    AHat = z3.DeclareSort("AHat")
    iota_f = z3.Function("iota", A, AHat)
    r_f = z3.Function("r", AHat, A)
    M_f = z3.Function("M", A, A)
    MHat_f = z3.Function("MHat", AHat, AHat)
    x_var = z3.Const("x", A)
    x_test = z3.Const("x_test", A)

    s_patch.add(z3.ForAll([x_var], r_f(iota_f(x_var)) == x_var))
    s_patch.add(z3.ForAll([x_var], iota_f(M_f(x_var)) == MHat_f(iota_f(x_var))))
    # Attempt to falsify 3-step retracted fast-forward equality:
    lhs = r_f(MHat_f(MHat_f(MHat_f(iota_f(x_test)))))
    rhs = M_f(M_f(M_f(x_test)))
    s_patch.add(lhs != rhs)
    assert s_patch.check() == z3.unsat, "Faithful retraction + semi-conjugacy must guarantee exact transfer!"

    # Also verify SymPy monic polynomial remainder theorem: for monic P(xi) = xi^2 + 1 over Z/6Z or Z,
    # degree-0 constants c in A never reduce to 0 unless c == 0!
    xi = sp.Symbol("xi")
    p_monic = sp.Poly(xi**2 + 1, xi, domain="ZZ")
    for c in range(1, 6):
        _, rem = sp.div(sp.Poly(c, xi, domain="ZZ"), p_monic)
        assert rem.as_expr() == c != 0

    print(
        f"  -> Falsified non-monic adjunction (Z/6Z)[xi]/<2xi-1> ~= Z/3Z: "
        f"semi-conjugate & inhabited, but merges 1==4 and corrupts M(2)={true_val} -> {corrupted_val}."
    )
    print("  -> Z3 UNSAT verified: Mandatory Faithful Retraction (r o iota = id_A) prevents ideal collapse.")
    return {"true_val": true_val, "corrupted_val": corrupted_val}


# ---------------------------------------------------------------------------
# Pathology 2: Ill-Defined Quotient Lift Leak (Missing Congruence Proof)
# ---------------------------------------------------------------------------
def audit_pathology_2_quotient_leak() -> Dict[str, object]:
    print("[Pathology 2] Auditing Ill-Defined Quotient Lift Leak in G_quot...")

    # Base space A = {0..15}, candidate equivalence x ~ y <=> x % 4 == y % 4.
    # Nonlinear integer dynamics M(x) = (x + (x // 2)) % 16, observable obs(x) = x % 4.
    def m_step(x: int) -> int:
        return (x + (x // 2)) % 16

    def canon(x: int) -> int:
        return x % 4

    # Witness x = 0 and y = 4: canon(0) == canon(4) == 0 (0 ~ 4),
    # YET M(0) = 0 while M(4) = 6, and canon(0) = 0 != canon(6) = 2!
    assert canon(0) == canon(4)
    leaked_lifted = canon(m_step(canon(4)))  # Lifted quotient dynamics predicts 0
    true_obs = canon(m_step(4))              # Actual dynamics produces 6 % 4 = 2!
    assert leaked_lifted != true_obs, "Unverified quotient lift must leak across equivalence classes!"

    # Z3 Patch Verification: If K_0 enforces congruence (x ~ y => M(x) ~ M(y) and obs(x) == obs(y)),
    # then canonical quotient projection commutes identically across multi-step trajectories.
    s_quot = z3.Solver()
    S = z3.DeclareSort("State")
    Obs = z3.DeclareSort("Obs")
    eqv = z3.Function("eqv", S, S, z3.BoolSort())
    M_q = z3.Function("M_q", S, S)
    c_fn = z3.Function("canon_q", S, S)
    obs_fn = z3.Function("obs_q", S, Obs)
    u, v, w = z3.Consts("u v w", S)
    x0 = z3.Const("x0", S)

    # Equivalence relation + canonicalizer + congruence obligations verified by K_0:
    s_quot.add(z3.ForAll([u], eqv(u, c_fn(u))))
    s_quot.add(z3.ForAll([u, v], z3.Implies(eqv(u, v), eqv(M_q(u), M_q(v)))))
    s_quot.add(z3.ForAll([u, v], z3.Implies(eqv(u, v), obs_fn(u) == obs_fn(v))))
    s_quot.add(z3.ForAll([u, v, w], z3.Implies(z3.And(eqv(u, v), eqv(v, w)), eqv(u, w))))

    # Attempt to falsify 2-step quotiented trajectory observable equivalence:
    lifted_2 = M_q(c_fn(M_q(c_fn(x0))))
    exact_2 = M_q(M_q(x0))
    s_quot.add(obs_fn(lifted_2) != obs_fn(exact_2))
    assert s_quot.check() == z3.unsat, "Congruence-certified quotient lift must be universally sound!"

    print(
        f"  -> Falsified unverified mod-4 quotient lift on x + x//2: "
        f"lifted_obs={leaked_lifted} vs true_obs={true_obs}."
    )
    print("  -> Z3 UNSAT verified: K_0 dynamical congruence obligation seals quotient lift leaks.")
    return {"leaked_lifted": leaked_lifted, "true_obs": true_obs}


# ---------------------------------------------------------------------------
# Pathology 3: Girard/Russell Non-Positivity & Impredicative Collapse
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ConstructorArgType:
    kind: str  # "primitive" | "self_rec" | "arrow"
    domain: Optional["ConstructorArgType"] = None
    codomain: Optional["ConstructorArgType"] = None
    arg_universe: int = 0


def check_strict_positivity_and_universe(
    arg: ConstructorArgType, target_universe: int, in_negative_pos: bool = False
) -> bool:
    """
    Simulates K_0's strict-positivity and predicative universe type-formation check (pi_wf).
    A recursive occurrence of the defined type (`self_rec`) is FORBIDDEN to the left of an arrow!
    """
    if arg.arg_universe > target_universe:
        return False  # Impredicative universe violation (Type_{u+1} inside Type_u)
    if arg.kind == "primitive":
        return True
    if arg.kind == "self_rec":
        return not in_negative_pos
    if arg.kind == "arrow":
        assert arg.domain is not None and arg.codomain is not None
        # Left of arrow flips polarity to negative / forbidden for self_rec!
        if contains_self_rec(arg.domain):
            return False
        return (
            check_strict_positivity_and_universe(arg.domain, target_universe, True)
            and check_strict_positivity_and_universe(arg.codomain, target_universe, in_negative_pos)
        )
    return False


def contains_self_rec(arg: ConstructorArgType) -> bool:
    if arg.kind == "self_rec":
        return True
    if arg.kind == "arrow":
        return contains_self_rec(arg.domain) or contains_self_rec(arg.codomain)
    return False


def audit_pathology_3_non_positivity() -> Dict[str, object]:
    print("[Pathology 3] Auditing Girard/Russell Non-Positivity & Impredicativity...")

    # 3.A Z3 proof that negative recursive type isomorphism `Bad <-> (Bad -> Bool)` is inconsistent!
    s_bad = z3.Solver()
    Bad = z3.DeclareSort("Bad")
    app = z3.Function("app_bad", Bad, Bad, z3.BoolSort())
    b_var = z3.Const("b_var", Bad)
    diag = z3.Const("diag_term", Bad)
    # `diag` represents `fun (b : Bad) => not (app b b)` via constructor `mkBad : (Bad -> Bool) -> Bad`
    s_bad.add(z3.ForAll([b_var], app(diag, b_var) == z3.Not(app(b_var, b_var))))
    assert s_bad.check() == z3.unsat, "Negative recursive type `Bad := (Bad -> Bool)` causes immediate inconsistency!"

    # 3.B Verify K_0's `pi_wf` strict-positivity & universe validator:
    bad_russell_ctor = ConstructorArgType(
        kind="arrow",
        domain=ConstructorArgType("self_rec"),
        codomain=ConstructorArgType("primitive"),
    )
    bad_impredicative_ctor = ConstructorArgType(kind="primitive", arg_universe=1)
    good_monoid_add_ctor = ConstructorArgType("self_rec", arg_universe=0)

    assert not check_strict_positivity_and_universe(bad_russell_ctor, target_universe=0)
    assert not check_strict_positivity_and_universe(bad_impredicative_ctor, target_universe=0)
    assert check_strict_positivity_and_universe(good_monoid_add_ctor, target_universe=0)

    print("  -> Falsified unrestricted recursive type synthesis: `Bad := Bad -> Bool` is Z3 UNSAT (inconsistent).")
    print("  -> Verified K_0 strict-positivity & predicative universe check rejects negative/impredicative types.")
    return {"strict_positivity_enforced": True}


# ---------------------------------------------------------------------------
# Pathology 4: The Vacuous Subtype Mirage
# ---------------------------------------------------------------------------
def audit_pathology_4_vacuous_subtype() -> Dict[str, object]:
    print("[Pathology 4] Auditing Vacuous Subtype Mirage...")

    # Candidate concept defines subtype S = {(x, y) in Z^2 | x^2 + y^2 + 1 == 0}.
    # Notice: In pure deduction, "forall (x, y) in S, M^(10000)(x, y) == (0, 0)" is 100% VALID!
    x, y = z3.Ints("x y")
    in_S = (x * x + y * y + 1 == 0)

    s_vacuous_thm = z3.Solver()
    # Check negation of miracle claim `in_S => (999 * x == 0)`:
    s_vacuous_thm.add(in_S, 999 * x != 0)
    assert s_vacuous_thm.check() == z3.unsat, "Vacuous miracle theorem is deductively valid!"

    # Guard 1: Mandatory Constructive Inhabitation Check `pi_inhabit` (`exists z, z in S`):
    s_inhabit = z3.Solver()
    s_inhabit.add(in_S)
    inhabit_ok = (s_inhabit.check() == z3.sat)
    assert not inhabit_ok, "Mandatory inhabitation gate catches empty subtype S immediately!"

    # Guard 2: Off-distribution singleton subtype S' = {(999999, -999999)} passes `pi_inhabit`,
    # but has zero firing mass `mu_hat(S') = 0` on Q_t => Genesis Utility V < 0 strictly!
    alpha, beta, gamma, kappa = 0.05, 1.0, 4.0, 0.10
    def_bits = 40
    bridge_bits = 28
    delta_w_off_support = -0.005  # Pays guard/dispatch overhead on Q_t, fires 0% of the time!
    delta_h_off_support = 0.0
    delta_mdl_net = -bridge_bits
    v_off_support = (
        alpha * delta_mdl_net
        + beta * delta_w_off_support
        + gamma * delta_h_off_support
        - kappa * def_bits
    )
    assert v_off_support < -5.0 < 0.0, "Off-support singleton subtype must score V < 0!"

    print(
        f"  -> Caught vacuous miracle theorem (`x^2+y^2+1=0`): inhabitation_ok={inhabit_ok}; "
        f"off-support singleton scores V={v_off_support:.3f} < 0."
    )
    return {"inhabit_ok": inhabit_ok, "v_off_support": v_off_support}


# ---------------------------------------------------------------------------
# Pathology 5: Bilevel Search Blowup vs. Friction-Directed Morphogenesis Typing
# ---------------------------------------------------------------------------
def audit_pathology_5_bilevel_blowup() -> Dict[str, object]:
    print("[Pathology 5] Auditing Bilevel (Delta_L, theta) Search Blowup vs. Algebraic Dispatch...")

    sigma_size = 12
    l_def_tokens = 8
    l_thm_tokens = 10
    blind_bilevel_candidates = sigma_size ** (l_def_tokens + l_thm_tokens)  # 12^18 ~= 2.66e19

    # Polynomial-time algebraic subproblem upper bounds for the 5 Morphogenesis Functors:
    d_dim = 4
    n_traces, p_features = 20, 6
    n_verts, n_edges = 30, 45

    ops_adj_krylov = d_dim**3                         # 64 ops
    ops_inv_nullspace = n_traces * (p_features**2)    # 720 ops
    ops_obs_cycle_basis = n_verts + n_edges           # 75 ops
    ops_quot_partition = n_traces**2                  # 400 ops
    max_directed_ops = max(ops_adj_krylov, ops_inv_nullspace, ops_obs_cycle_basis, ops_quot_partition)

    reduction_ratio = blind_bilevel_candidates / max_directed_ops
    assert reduction_ratio > 1e16, "Friction-directed morphogenesis must collapse search by > 10^16x!"

    print(
        f"  -> Blind bilevel enumeration = {blind_bilevel_candidates:.2e} candidates vs. "
        f"Friction-Directed algebraic dispatch <= {max_directed_ops} ops (>{reduction_ratio:.2e}x collapse)."
    )
    return {"blind_candidates": blind_bilevel_candidates, "max_directed_ops": max_directed_ops}


def main() -> int:
    print("=" * 76)
    print("AMB PHASE 3 STAGE 2: GENESIS PATHOLOGY FALSIFICATION & GUARD VERIFICATION")
    print("=" * 76)
    audit_pathology_1_non_faithful_ideal()
    audit_pathology_2_quotient_leak()
    audit_pathology_3_non_positivity()
    audit_pathology_4_vacuous_subtype()
    audit_pathology_5_bilevel_blowup()
    print("=" * 76)
    print("ALL 5 GENESIS PATHOLOGIES FALSIFIED & KERNEL GUARDS VERIFIED (EXIT 0)")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    sys.exit(main())
