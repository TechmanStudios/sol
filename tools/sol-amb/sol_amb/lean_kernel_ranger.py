#!/usr/bin/env python3
"""
LeanKernelRanger (`K_0` Trusted Computing Base Adapter for SOL PromotionCourt)
==============================================================================
Invokes the real Lean 4 (`lake env lean`) verification kernel in an isolated
subprocess, inspects `#print axioms` output to forbid `sorryAx` and any custom
axioms, verifies syntactic operator binding (`bindsTransform`), and emits a
canonical `SovereignPacket` for `SOL`'s `PromotionCourt`.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI_LIB = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_SOL_CORE, _SOL_RSI_LIB):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from coding_library.sovereign_domain.evidence_packet import SovereignPacket

from .contracts import (
    GenesisConjectureCapsule,
    KernelVerificationReceipt,
    SymbolicConjectureCapsule,
    sha256_text,
)

# Only Lean 4's standard core logical axioms are permitted; `sorryAx` and any
# user-declared `axiom` are strictly rejected!
ALLOWED_FOUNDATIONAL_AXIOMS: Set[str] = {
    "propext",
    "Classical.choice",
    "Quot.sound",
}


def _default_lake_exe() -> str:
    elan_lake = Path.home() / ".elan" / "bin" / ("lake.exe" if os.name == "nt" else "lake")
    if elan_lake.exists():
        return str(elan_lake)
    return "lake"


class LeanKernelRanger:
    """
    Immutable Verification Kernel Ranger (`K_0`).
    Executes Lean 4 typechecking and `#print axioms` auditing in `amb_validation/lean/`.
    """

    def __init__(
        self,
        lean_project_dir: Optional[Path] = None,
        registered_transform_hashes: Optional[Dict[str, Tuple[str, str]]] = None,
    ) -> None:
        self.lean_project_dir = lean_project_dir or (_SOL_ROOT / "amb_validation" / "lean")
        self.lake_exe = _default_lake_exe()
        # Maps lean_theorem_full_name -> (expected_pass_id, expected_transform_sha256)
        self.registered_transform_hashes: Dict[str, Tuple[str, str]] = dict(
            registered_transform_hashes or {}
        )
        self._lean_version_cache: Optional[str] = None

    def register_theorem_binding(
        self, lean_theorem_full_name: str, pass_id: str, transform_sha256: str
    ) -> None:
        self.registered_transform_hashes[lean_theorem_full_name] = (pass_id, transform_sha256)

    @staticmethod
    def is_available() -> bool:
        """Returns True iff `lake` (`elan` Lean 4 toolchain) is available on this host."""
        exe = _default_lake_exe()
        return Path(exe).exists() or (shutil.which(exe) is not None)

    def get_lean_version(self) -> str:
        if self._lean_version_cache is not None:
            return self._lean_version_cache
        env = os.environ.copy()
        elan_bin = str(Path.home() / ".elan" / "bin")
        env["PATH"] = f"{elan_bin}{os.pathsep}{env.get('PATH', '')}"
        proc = subprocess.run(
            [self.lake_exe, "env", "lean", "--version"],
            cwd=str(self.lean_project_dir),
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self._lean_version_cache = (proc.stdout.strip().splitlines() or ["Lean 4"])[0]
        return self._lean_version_cache

    @staticmethod
    def _parse_axioms(stdout_text: str, theorem_name: str) -> Tuple[bool, Tuple[str, ...]]:
        """
        Parses `#print axioms <thm>` output from Lean 4:
          - `'Thm' does not depend on any axioms` -> (True, ())
          - `'Thm' depends on axioms: [a, b]`    -> (True, ('a', 'b'))
        """
        no_ax_pattern = rf"'{re.escape(theorem_name)}' does not depend on any axioms"
        if re.search(no_ax_pattern, stdout_text):
            return True, ()

        dep_pattern = rf"'{re.escape(theorem_name)}' depends on axioms:\s*\[([^\]]*)\]"
        m = re.search(dep_pattern, stdout_text)
        if not m:
            return False, ()
        raw_items = [tok.strip() for tok in m.group(1).split(",") if tok.strip()]
        return True, tuple(raw_items)

    def verify_capsule(
        self,
        capsule: Union[SymbolicConjectureCapsule, GenesisConjectureCapsule],
        mission_id: str = "SOL_AMB_THEOREM_LOOP_V0",
    ) -> Tuple[KernelVerificationReceipt, SovereignPacket]:
        is_genesis = isinstance(capsule, GenesisConjectureCapsule)
        thm_name = (
            capsule.lean_bridge_theorem_name
            if isinstance(capsule, GenesisConjectureCapsule)
            else capsule.lean_theorem_full_name
        )

        # 1. Verify syntactic `bindsTransform` contract (prevents pairing `1+0=1` with arbitrary pass!)
        binds_ok = False
        if capsule.channel == "tautology":
            binds_ok = (capsule.target_pass_id == "noop_tautology")
        elif thm_name in self.registered_transform_hashes:
            exp_pass, exp_sha = self.registered_transform_hashes[thm_name]
            binds_ok = (
                capsule.target_pass_id == exp_pass
                and capsule.target_transform_sha256 == exp_sha
            )

        # 2. Construct temporary Lean 4 audit file inside a scratch subdir of the Lean workspace
        lines: List[str] = ["import AMB", ""]
        if capsule.inline_lean_snippet:
            lines.append(capsule.inline_lean_snippet)
            lines.append("")

        if isinstance(capsule, GenesisConjectureCapsule):
            lines.append(f"#check @{capsule.lean_type_decl_name}")
            lines.append(f"#check @{capsule.lean_inhabitation_thm}")
            lines.append(f"#print axioms {capsule.lean_inhabitation_thm}")

        lines.append(f"#check @{thm_name}")
        lines.append(f"#print axioms {thm_name}")
        audit_src = "\n".join(lines) + "\n"

        env = os.environ.copy()
        elan_bin = str(Path.home() / ".elan" / "bin")
        env["PATH"] = f"{elan_bin}{os.pathsep}{env.get('PATH', '')}"

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".lean",
            prefix="_amb_k0_check_",
            dir=str(self.lean_project_dir),
            encoding="utf-8",
            delete=False,
        ) as tmp:
            tmp.write(audit_src)
            tmp_path = Path(tmp.name)

        t_k0_start = time.perf_counter()
        try:
            proc = subprocess.run(
                [self.lake_exe, "env", "lean", str(tmp_path)],
                cwd=str(self.lean_project_dir),
                env=env,
                capture_output=True,
                text=True,
                timeout=60,
            )
        finally:
            k0_latency_sec = round(time.perf_counter() - t_k0_start, 4)
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass

        combined_out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        # Scrub temporary absolute file path prefix from diagnostics for clean LLM repair prompts
        clean_diag = combined_out.replace(str(tmp_path), "_amb_k0_check.lean")
        if len(clean_diag) > 3000:
            clean_diag = clean_diag[:3000] + "\n...[truncated]"
        exit_ok = (proc.returncode == 0)
        parsed_ok, axioms = self._parse_axioms(combined_out, thm_name)
        if not parsed_ok:
            exit_ok = False

        # Forbid `sorryAx` and any custom axioms
        illegal_axioms = [ax for ax in axioms if ax not in ALLOWED_FOUNDATIONAL_AXIOMS]
        no_illegal = ("sorryAx" not in combined_out) and (len(illegal_axioms) == 0)

        genesis_wf_ok = True
        if isinstance(capsule, GenesisConjectureCapsule):
            if capsule.definitional_bits <= 0:
                genesis_wf_ok = False
            inh_parsed, inh_axs = self._parse_axioms(combined_out, capsule.lean_inhabitation_thm)
            if (not inh_parsed) or any(ax not in ALLOWED_FOUNDATIONAL_AXIOMS for ax in inh_axs):
                genesis_wf_ok = False

        reasons: List[str] = []
        if not exit_ok:
            reasons.append("LEAN_KERNEL_TYPECHECK_FAILED")
        if not no_illegal:
            reasons.append(f"ILLEGAL_AXIOMS_DETECTED:{illegal_axioms or ['sorryAx']}")
        if not binds_ok:
            reasons.append("BINDS_TRANSFORM_DIGEST_MISMATCH")
        if not genesis_wf_ok:
            reasons.append("GENESIS_INHABITATION_OR_POSITIVITY_FAILED")

        receipt = KernelVerificationReceipt(
            capsule_id=capsule.capsule_id,
            lean_version=self.get_lean_version(),
            theorem_full_name=thm_name,
            kernel_exit_zero=exit_ok,
            axioms_used=axioms,
            no_sorry_or_custom_axioms=no_illegal,
            binds_transform_verified=binds_ok,
            genesis_positivity_and_inhabitation_ok=genesis_wf_ok,
            rejection_reason="; ".join(reasons) if reasons else "APPROVED",
            compiler_diagnostics=clean_diag if not (exit_ok and no_illegal and genesis_wf_ok) else "",
            verification_latency_sec=k0_latency_sec,
        )

        evidence = {
            "capsule_id": capsule.capsule_id,
            "is_genesis": is_genesis,
            "theorem_full_name": thm_name,
            "kernel_approved": receipt.approved,
            "axioms_used": list(receipt.axioms_used),
            "binds_transform_verified": receipt.binds_transform_verified,
            "rejection_reason": receipt.rejection_reason,
            "verification_latency_sec": k0_latency_sec,
        }
        repro_hash = sha256_text(f"{capsule.capsule_id}:{thm_name}:{receipt.approved}:{receipt.axioms_used}")

        packet = SovereignPacket(
            packet_id=f"PKT_K0_{capsule.capsule_id}",
            domain="sol_amb_kernel",
            level=6,
            actor="LeanKernelRanger",
            actor_type="ranger",
            mission_id=mission_id,
            claim=f"Lean 4 K_0 verification of {thm_name}",
            evidence=evidence,
            invariants_checked=[
                "K0_TYPECHECK_EXIT_ZERO",
                "K0_ZERO_SORRY_ZERO_CUSTOM_AXIOMS",
                "K0_BINDS_TRANSFORM_SHA256",
            ]
            + (["K0_GENESIS_STRICT_POSITIVITY_AND_INHABITATION"] if is_genesis else []),
            artifacts=[str(self.lean_project_dir / "AMB" / "SOLSubstrate.lean")],
            recommendation="promote" if receipt.approved else "reject",
            confidence=1.0 if receipt.approved else 0.0,
            reproducibility_hash=repro_hash,
        )
        return receipt, packet
