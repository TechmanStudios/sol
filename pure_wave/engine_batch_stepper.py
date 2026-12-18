"""
0-ULP Scalar Batch Stepper for Sacred `SOLEngine` (`pure_wave.engine_batch_stepper`)
====================================================================================
Executes `steps` consecutive simulation steps on an unmodified Sacred Core
`SOLEngine` (`tools/sol-core/sol_engine.py`, `a0330418ffe7...`) with optional
per-step boundary pumping (`pre_step_node`, `pre_step_rho`, `pre_step_psi`),
preserving 0-ULP parity with `SOLEngine.step` and zero edits to `sol_engine.py`.
"""
from __future__ import annotations

from typing import Any


def run_engine_steps(
    engine: Any,
    steps: int,
    *,
    dt: float | None = None,
    c_press: float | None = None,
    damping: float | None = None,
    pre_step_node: dict[str, Any] | None = None,
    pre_step_rho: float = 500.0,
    pre_step_psi: float = 0.0,
) -> dict[str, Any]:
    """Execute `steps` consecutive steps on `engine`, honoring `engine.run_steps` if present."""
    if hasattr(engine, "run_steps"):
        return engine.run_steps(
            steps,
            dt=dt,
            c_press=c_press,
            damping=damping,
            pre_step_node=pre_step_node,
            pre_step_rho=pre_step_rho,
            pre_step_psi=pre_step_psi,
        )

    if steps <= 0:
        return {
            "totalFlux": 0.0,
            "activeCount": sum(1 for n in engine.physics.nodes if n["rho"] > 0.1),
        }

    dt_val = dt or engine.dt
    c_press_val = c_press if c_press is not None else engine.c_press
    damping_val = damping if damping is not None else engine.damping

    last_res: dict[str, Any] = {"totalFlux": 0.0, "activeCount": 0}
    step_fn = engine.step
    for _ in range(steps):
        if pre_step_node is not None:
            pre_step_node["rho"] = pre_step_rho
            pre_step_node["psi"] = pre_step_psi
        last_res = step_fn(dt_val, c_press_val, damping_val)
    return last_res
