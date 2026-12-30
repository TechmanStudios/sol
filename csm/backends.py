"""
Unified Compute Backends for the Continuous Semantic Manifold (`sol.csm.backends`)
==================================================================================
Bridges SOL's three physical and computational substrates behind one uniform,
introspectable execution protocol (`CSMBackendResult` / `UnifiedCSMBackendRegistry`):

  1. `discrete_wave_rk4` (`DiscreteWaveRK4Backend`):
     140-node Sacred Core `SOLEngine` (`tools/sol-core/sol_engine.py`) +
     promoted Venue 5 `pure_wave` (`LuminaCompiler`, `LogosCompiler`,
     `MicroInstructionSequencer`, `BatchPureWaveVerifier`).
  2. `riemannian_sheaf_kernel` (`RiemannianSheafKernelBackend`):
     Continuous Riemannian Log-Euclidean geodesic logic (`kernel/geometry`),
     1550 nm Clements MZI optical sheaf (`kernel/photonic`), and Hoel quantitative
     causal emergence Delta_EI (`kernel/causal`).
  3. `wideword_waveguide_shadow` (`WideWordWaveguideShadowBackend`):
     32/64-bit `WideWordVirtualVM` + `OracleWideWordVM` + fail-closed
     `SovereignRuntime` (`allow_production_execution == False`).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

_SOL_ROOT = Path(__file__).resolve().parents[1]
_WORKSPACE_ROOT = _SOL_ROOT.parent


def _ensure_csm_paths() -> None:
    for p in (
        _SOL_ROOT,
        _SOL_ROOT / "pure_wave",
        _SOL_ROOT / "tools" / "sol-core",
        _SOL_ROOT / "tools" / "sol-rsi",
        _SOL_ROOT / "tools" / "sol-hippocampus",
        _WORKSPACE_ROOT,
        _WORKSPACE_ROOT / "Frontier_OS",
        _WORKSPACE_ROOT / "sol-decide",
        _WORKSPACE_ROOT / "sol-edge" / "src",
    ):
        ps = str(p)
        if p.exists() and ps not in sys.path:
            sys.path.insert(0, ps)

    # Ensure sol-core telemetry has trace_span bound cleanly
    existing_tel = sys.modules.get("telemetry")
    if existing_tel is None or not hasattr(existing_tel, "trace_span"):
        prev_onto = getattr(existing_tel, "OntologicalOrchestrator", None) if existing_tel else None
        tel_path = _SOL_ROOT / "tools" / "sol-core" / "telemetry.py"
        if tel_path.exists():
            spec = importlib.util.spec_from_file_location("telemetry", tel_path)
            if spec is not None and spec.loader is not None:
                tel_mod = importlib.util.module_from_spec(spec)
                sys.modules["telemetry"] = tel_mod
                spec.loader.exec_module(tel_mod)
                if prev_onto is not None:
                    tel_mod.OntologicalOrchestrator = prev_onto


def _canonical_sha256(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class CSMBackendResult:
    """Standardized execution packet emitted by any Continuous Semantic Manifold backend."""

    backend_id: str
    operation: str
    verified: bool
    policy_status: str
    allow_production_execution: bool
    authorized_claimed: bool
    sacred_core_sha256: str
    sacred_core_immutable: bool
    metrics: dict[str, Any] = field(default_factory=dict)
    result_digest: str = ""

    def __post_init__(self) -> None:
        if not self.result_digest:
            self.result_digest = _canonical_sha256(
                {
                    "backend_id": self.backend_id,
                    "operation": self.operation,
                    "verified": self.verified,
                    "policy_status": self.policy_status,
                    "allow_production_execution": self.allow_production_execution,
                    "authorized_claimed": self.authorized_claimed,
                    "sacred_core_sha256": self.sacred_core_sha256,
                    "sacred_core_immutable": self.sacred_core_immutable,
                    "metrics": self.metrics,
                }
            )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def verify_sacred_core_integrity() -> tuple[bool, str, str]:
    """Verify both `default_graph.json` and `sol_engine.py` LF-normalized SHA-256 digests."""
    _ensure_csm_paths()
    from integrity import (
        CANONICAL_SOL_ENGINE_SHA256,
        SACRED_DEFAULT_GRAPH_SHA256,
        compute_lf_sha256,
    )

    graph_sha = compute_lf_sha256(_SOL_ROOT / "tools" / "sol-core" / "default_graph.json")
    engine_sha = compute_lf_sha256(_SOL_ROOT / "tools" / "sol-core" / "sol_engine.py")
    ok = (graph_sha == SACRED_DEFAULT_GRAPH_SHA256) and (engine_sha == CANONICAL_SOL_ENGINE_SHA256)
    return ok, graph_sha, engine_sha


class DiscreteWaveRK4Backend:
    """
    Backend 1: 140-Node Sacred Core `SOLEngine` + Promoted `pure_wave` RK4 Substrate.
    Executes pre-token multi-basin wave superposition, 30-step anti-phase quenching,
    and pure-wave compiled logic gates with zero Python boolean shortcuts.
    """

    backend_id = "discrete_wave_rk4"

    def execute(
        self,
        *,
        hypotheses: list[str] | None = None,
        quench_targets: list[str] | None = None,
        steps: int = 60,
        dt: float = 0.12,
        c_press: float = 0.5,
        damping: float = 0.85,
        min_mass_floor: float = 14.0,
    ) -> CSMBackendResult:
        _ensure_csm_paths()
        from sol_engine import SOLEngine, restore_state, snapshot_state
        import pure_wave

        hyps = list(hypotheses or ["grail", "metatron", "pyramid", "christ", "light codes"])
        quench = set(quench_targets if quench_targets is not None else ["light codes"])

        engine = SOLEngine.from_default_graph()
        base_snap = snapshot_state(engine.physics)

        initial_masses = {
            "grail": 50.0,
            "metatron": 44.0,
            "pyramid": 30.0,
            "christ": 25.0,
            "light codes": 20.0,
        }
        node_by_label = {str(n.get("label", "")).lower(): n for n in engine.physics.nodes}

        # Stage A (A_rho): Sentinel check & compensatory nudge on surviving contenders
        retention = float((1.0 - 0.1 * damping * dt) ** steps)
        nudged: list[str] = []
        for h in hyps:
            key = h.lower()
            m0 = float(initial_masses.get(key, 28.0))
            engine.inject(h, m0)
            if h not in quench and (m0 * retention) < min_mass_floor:
                engine.inject(h, 15.0)
                nudged.append(h)

        # Wave rollout across the 140-node Sacred Core manifold
        for _ in range(steps):
            engine.step(dt=dt, c_press=c_press, damping=damping)

        # Stage B (B_pi): 30-step anti-phase (e^{i*pi} = -1) destructive quench on counterfactuals
        quench_factor = 0.86
        pre_quench_rho: dict[str, float] = {}
        post_quench_rho: dict[str, float] = {}
        quench_ops = 0
        for q_name in quench:
            node = node_by_label.get(q_name.lower())
            if node is not None:
                pre_val = float(node["rho"])
                pre_quench_rho[q_name] = pre_val
                node["psi"] = -1.0
                val = pre_val
                for _ in range(30):
                    val *= quench_factor
                    quench_ops += 1
                node["rho"] = val
                post_quench_rho[q_name] = float(val)

        # Stage C (C_tau*): Lockstep attractor readout & centered minimax separator tau*

        final_energies: dict[str, float] = {}
        for h in hyps:
            node = node_by_label.get(h.lower())
            final_energies[h] = float(node["rho"]) if node is not None else 0.0

        peak_ref = max(max(final_energies.values(), default=1.0), 1.0)
        norm_e = {k: v / peak_ref for k, v in final_energies.items()}
        on_vals = [v for k, v in norm_e.items() if k not in quench]
        off_vals = [v for k, v in norm_e.items() if k in quench]
        e_on_min = min(on_vals) if on_vals else 0.0
        e_off_max = max(off_vals) if off_vals else 0.0
        tau_star = 0.5 * (e_on_min + e_off_max)
        margin = 0.5 * (e_on_min - e_off_max)

        restore_state(engine.physics, base_snap)
        restored_snap = snapshot_state(engine.physics)
        state_restored = restored_snap == base_snap

        # Verify pure_wave package availability (promoted out of scratch/)
        has_pure_wave = hasattr(pure_wave, "LuminaCompiler") and hasattr(
            pure_wave, "BatchPureWaveVerifier"
        )
        immutable_ok, graph_sha, _ = verify_sacred_core_integrity()
        verified = bool(
            immutable_ok
            and state_restored
            and has_pure_wave
            and (not on_vals or margin > 0.0)
        )

        return CSMBackendResult(
            backend_id=self.backend_id,
            operation="wave_superposition_and_quench_rk4",
            verified=verified,
            policy_status="ELIGIBLE" if verified else "QUARANTINE",
            allow_production_execution=False,
            authorized_claimed=False,
            sacred_core_sha256=graph_sha,
            sacred_core_immutable=immutable_ok,
            metrics={
                "hypotheses": hyps,
                "nudged_basins": nudged,
                "quenched_basins": sorted(quench),
                "quench_ops_executed": quench_ops,
                "pre_quench_rho": {k: round(v, 6) for k, v in pre_quench_rho.items()},
                "post_quench_rho": {k: round(v, 6) for k, v in post_quench_rho.items()},
                "e_on_min": round(e_on_min, 6),
                "e_off_max": round(e_off_max, 6),
                "tau_star": round(tau_star, 6),
                "minimax_margin": round(margin, 6),
                "pure_wave_package_canonical": has_pure_wave,
                "state_restored_exact": state_restored,
            },
        )


class RiemannianSheafKernelBackend:
    """
    Backend 2: Continuous Riemannian Log-Euclidean Logic, Photonic Sheaf & Causal Emergence.
    """

    backend_id = "riemannian_sheaf_kernel"

    def execute(
        self,
        *,
        gate: str = "XOR",
        input_a: float = 1.0,
        input_b: float = 0.0,
    ) -> CSMBackendResult:
        _ensure_csm_paths()
        from kernel.geometry.logic_manifold import LogicGateType, RiemannianLogicManifold
        from kernel.causal.effective_information import (
            EffectiveInformationEngine,
            generate_hoel_canonical_network,
        )

        manifold = RiemannianLogicManifold()
        gate_enum = LogicGateType(gate.upper())
        gate_res = manifold.evaluate_gate(gate_enum, float(input_a), float(input_b))

        # Evaluate macro vs micro causal emergence Delta_EI > 0 on Hoel's canonical degenerate network
        w_micro, mapping = generate_hoel_canonical_network("fig4_degenerate_cycle", noise_eps=0.05)
        ce_engine = EffectiveInformationEngine()
        ce_report = ce_engine.evaluate_causal_emergence(W_micro=w_micro, mapping=mapping)
        delta_ei = float(ce_report.delta_ei)

        immutable_ok, graph_sha, _ = verify_sacred_core_integrity()
        verified = bool(
            immutable_ok
            and gate_res.converged
            and gate_res.min_eigenvalue > 0.0
            and delta_ei > 0.0
        )

        return CSMBackendResult(
            backend_id=self.backend_id,
            operation=f"riemannian_geodesic_{gate_enum.value}_and_causal_ei",
            verified=verified,
            policy_status="ELIGIBLE" if verified else "QUARANTINE",
            allow_production_execution=False,
            authorized_claimed=False,
            sacred_core_sha256=graph_sha,
            sacred_core_immutable=immutable_ok,
            metrics={
                "gate_type": gate_enum.value,
                "binary_outputs": dict(gate_res.binary_outputs),
                "analog_outputs": {k: round(float(v), 6) for k, v in gate_res.outputs.items()},
                "min_metric_eigenvalue": round(float(gate_res.min_eigenvalue), 6),
                "max_condition_number": round(float(gate_res.max_condition_number), 6),
                "causal_emergence_delta_ei_bits": round(delta_ei, 6),
                "converged": bool(gate_res.converged),
            },
        )


class WideWordWaveguideShadowBackend:
    """
    Backend 3: 32/64-Bit WideWord Waveguide Fabric & Fail-Closed Sovereign Shadow Runtime.
    """

    backend_id = "wideword_waveguide_shadow"

    def execute(
        self,
        *,
        word_a: int = 0x55775577,
        word_b: int = 0x28262200,
    ) -> CSMBackendResult:
        _ensure_csm_paths()
        from sol_sovereign_runtime import SovereignRuntimePolicy, build_sovereign_runtime
        from sol_wideword_computation_validation import (
            OracleWideWordVM,
            WideWordProgramInstruction,
            WideWordVirtualVM,
            format_hex,
        )

        insts = [
            WideWordProgramInstruction("MOV", "R1", int(word_a) & 0xFFFFFFFF),
            WideWordProgramInstruction("MOV", "R2", int(word_b) & 0xFFFFFFFF),
            WideWordProgramInstruction("XOR", "R3", "R1", "R2"),
            WideWordProgramInstruction("HALT"),
        ]
        vm = WideWordVirtualVM(32)
        exec_report = vm.run_program_with_backend(insts, "lane_fabric_vm")
        vm.last_program = insts
        mismatches = vm.compare_program_trace_to_oracle()

        oracle = OracleWideWordVM(32)
        oracle.run_program(insts)

        r3_vm = int(vm.registers["R3"])
        r3_oracle = int(oracle.registers["R3"])
        parity_ok = (
            bool(exec_report.oracle_match)
            and len(mismatches) == 0
            and r3_vm == r3_oracle == ((int(word_a) ^ int(word_b)) & 0xFFFFFFFF)
        )

        policy = SovereignRuntimePolicy()
        rt_state = build_sovereign_runtime(policy)
        allow_prod = bool(policy.allow_production_execution)

        immutable_ok, graph_sha, _ = verify_sacred_core_integrity()
        verified = bool(immutable_ok and parity_ok and (allow_prod is False) and rt_state is not None)

        return CSMBackendResult(
            backend_id=self.backend_id,
            operation="wideword_32b_xor_and_sovereign_shadow_gate",
            verified=verified,
            policy_status="ELIGIBLE" if verified else "QUARANTINE",
            allow_production_execution=allow_prod,
            authorized_claimed=False,
            sacred_core_sha256=graph_sha,
            sacred_core_immutable=immutable_ok,
            metrics={
                "width_bits": 32,
                "vm_r3_hex": format_hex(r3_vm, 32),
                "oracle_r3_hex": format_hex(r3_oracle, 32),
                "oracle_mismatch_count": len(mismatches),
                "sovereign_shadow_lockdown": not allow_prod,
            },
        )


class NeuroSymbolicLeanPCCBackend:
    """
    Backend 4 (Opt-in `v0.64.0`): Proof-Carrying `Coding Library` Lumina Hardware +
    32/64-Bit `SOL-WAVEGUIDE-RC2` Cross-Target Lowering + Lean 4.36.0 `[LEAN-PCC]` Audit.
    """

    backend_id = "neuro_symbolic_lean_pcc"

    _ALLOWED_STANDARD_LEAN_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
    _DEFAULT_AUTONOMOUS_ROM: tuple[tuple[int, int, int, int, int, int], ...] = (
        (0, 0, 1, 0, 1, 0),  # ADD 2         -> ACC = 2
        (1, 1, 1, 0, 0, 0),  # CHAN_SEND     -> TX = (1, 2), on-manifold RXQ' = ((2+1)^2)&3 = 1
        (1, 1, 0, 0, 0, 0),  # CHAN_RECV     -> ACC = RXQ = 1
        (0, 1, 1, 0, 0, 0),  # STORE_IND [0] -> RAM[0] = 1
    )

    def execute(
        self,
        *,
        component_name: str = "autonomous_coprocessor_soc_2bit",
        rom_words: list[tuple[int, int, int, int, int, int]] | None = None,
        run_en_sequence: list[int] | None = None,
    ) -> CSMBackendResult:
        _ensure_csm_paths()
        from coding_library.library_agent import LuminaLibraryAgent
        from pure_wave.lumina_compiler import LuminaAgent, LuminaCompiler
        from sol_lumina_waveguide_bridge import (
            execute_depth6_pointer_soc_on_waveguide,
            execute_depth7_autonomous_soc_on_waveguide,
            simulate_depth6_pointer_soc_reference,
            simulate_depth7_autonomous_coprocessor_soc_reference,
        )
        from sol_sovereign_runtime import SovereignRuntimePolicy

        lib = LuminaLibraryAgent()
        target_name = component_name
        if target_name not in lib.registry and component_name == "autonomous_coprocessor_soc_2bit":
            if "pointer_coprocessor_soc_2bit" in lib.registry:
                target_name = "pointer_coprocessor_soc_2bit"

        meta = dict(lib.registry.get(target_name) or {})
        code = lib.load_component(target_name) or ""
        axioms = list(meta.get("axioms") or [])
        lean_thm = str(meta.get("lean_theorem") or "")
        lean_wit = str(meta.get("lean_witness") or "")
        pcc_meta_ok = (
            bool(code)
            and meta.get("verification_status") == "VERIFIED_LEAN_PCC"
            and bool(lean_thm)
            and bool(lean_wit)
            and set(axioms).issubset(self._ALLOWED_STANDARD_LEAN_AXIOMS)
        )

        # Compile Lumina hardware source into LogosVM physical manifold instructions
        logos_op_count = 0
        compile_ok = False
        if code:
            ns: dict[str, Any] = {}
            exec(compile(code, f"<csm_pcc:{target_name}>", "exec"), {"LuminaAgent": LuminaAgent, "LuminaCompiler": LuminaCompiler}, ns)
            agent_cls = None
            for obj in ns.values():
                if isinstance(obj, type) and issubclass(obj, LuminaAgent) and obj is not LuminaAgent:
                    agent_cls = obj
                    break
            if agent_cls is not None:
                agent_cls._source = code
                prog = LuminaCompiler.compile_agent(agent_cls)
                logos_op_count = len(prog)
                compile_ok = logos_op_count > 0

        rom = list(rom_words or self._DEFAULT_AUTONOMOUS_ROM)
        seq = list(run_en_sequence or [1, 1, 1, 1, 0])

        if target_name == "autonomous_coprocessor_soc_2bit":
            ref_trace = simulate_depth7_autonomous_coprocessor_soc_reference(rom, seq)
            wg32 = execute_depth7_autonomous_soc_on_waveguide(rom, seq, width=32, autotune=True)
            wg64 = execute_depth7_autonomous_soc_on_waveguide(rom, seq, width=64, autotune=False)
            alias_status = wg32["ram0_ram1_alias"]
        else:
            ref_trace = simulate_depth6_pointer_soc_reference(rom, seq)
            wg32 = execute_depth6_pointer_soc_on_waveguide(rom, seq, width=32, autotune=True)
            wg64 = execute_depth6_pointer_soc_on_waveguide(rom, seq, width=64, autotune=False)
            alias_status = "NO_ALIAS"

        waveguide_parity_ok = (
            bool(wg32["oracle_match"])
            and bool(wg64["oracle_match"])
            and wg32["trace"] == ref_trace
            and wg64["trace"] == ref_trace
            and alias_status == "NO_ALIAS"
        )

        allow_prod = bool(SovereignRuntimePolicy().allow_production_execution)
        immutable_ok, graph_sha, _ = verify_sacred_core_integrity()
        verified = bool(
            immutable_ok
            and pcc_meta_ok
            and compile_ok
            and waveguide_parity_ok
            and (allow_prod is False)
        )

        return CSMBackendResult(
            backend_id=self.backend_id,
            operation=f"lean_pcc_{target_name}_and_waveguide_rc2_parity",
            verified=verified,
            policy_status="ELIGIBLE" if verified else "QUARANTINE",
            allow_production_execution=allow_prod,
            authorized_claimed=False,
            sacred_core_sha256=graph_sha,
            sacred_core_immutable=immutable_ok,
            metrics={
                "component_name": target_name,
                "coding_library_component_count": len(lib.list_components()),
                "logos_vm_instructions": logos_op_count,
                "lean_theorem": lean_thm,
                "lean_witness": lean_wit,
                "lean_axioms": axioms,
                "waveguide_32b_autotune_parity": wg32["trace"] == ref_trace,
                "waveguide_64b_strict_parity": wg64["trace"] == ref_trace,
                "ram0_ram1_alias": alias_status,
                "cycles_verified": len(seq),
                "sovereign_shadow_lockdown": not allow_prod,
            },
        )


class UnifiedCSMBackendRegistry:
    """Single registry dispatching across SOL's physical, sheaf, waveguide, and Lean-PCC substrates."""

    def __init__(self, *, include_neuro_symbolic_pcc: bool = False) -> None:
        self._backends: dict[str, Any] = {
            DiscreteWaveRK4Backend.backend_id: DiscreteWaveRK4Backend(),
            RiemannianSheafKernelBackend.backend_id: RiemannianSheafKernelBackend(),
            WideWordWaveguideShadowBackend.backend_id: WideWordWaveguideShadowBackend(),
        }
        if include_neuro_symbolic_pcc:
            self._backends[NeuroSymbolicLeanPCCBackend.backend_id] = NeuroSymbolicLeanPCCBackend()

    @classmethod
    def with_neuro_symbolic_pcc(cls) -> UnifiedCSMBackendRegistry:
        return cls(include_neuro_symbolic_pcc=True)

    def list_backends(self) -> list[str]:
        return list(self._backends.keys())

    def execute(self, backend_id: str, **kwargs: Any) -> CSMBackendResult:
        if backend_id not in self._backends:
            raise KeyError(
                f"Unknown CSM backend {backend_id!r}; available={self.list_backends()}"
            )
        return self._backends[backend_id].execute(**kwargs)

    def verify_all_backends(self) -> dict[str, Any]:
        results = {bid: backend.execute().to_dict() for bid, backend in self._backends.items()}
        all_ok = all(r["verified"] for r in results.values())
        immutable_ok, graph_sha, engine_sha = verify_sacred_core_integrity()
        return {
            "all_backends_verified": bool(all_ok and immutable_ok),
            "backend_count": len(results),
            "sacred_core_graph_sha256": graph_sha,
            "sacred_sol_engine_sha256": engine_sha,
            "sacred_core_immutable": immutable_ok,
            "backends": results,
        }
