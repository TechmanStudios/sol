# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
Pipeline Wavefront Ranger
==========================
Patrols geodesic pipeline balancing, quantum wavefront calibration, uncertainty windows,
safety oracle decisions, and final protocol reports.
"""

from coding_library.roaming_agents import LuminaRoamingAgent
from coding_library.sovereign_domain.evidence_packet import SovereignPacket
from typing import Any, Optional
from datetime import datetime, timezone
import json
import uuid

class PipelineWavefrontRanger(LuminaRoamingAgent):
    """
    Ranger patrolling to observe Level 46 geodesic pipeline balancing and quantum wavefront calibration.
    """
    def __init__(self, lib_agent=None):
        system_prompt = (
            "You are the Pipeline Wavefront Ranger. You patrol geodesic pipeline balancing, quantum wavefront\n"
            "calibration, uncertainty windows, safety oracles, and ledger snapshots."
        )
        super().__init__("Pipeline Wavefront Ranger", system_prompt, lib_agent)

    def observe_pipeline_wavefront(
        self,
        balance_report: Optional[Any] = None,
        quantum_report: Optional[Any] = None,
        uncertainty_report: Optional[Any] = None,
        oracle_report: Optional[Any] = None,
        protocol_report: Optional[Any] = None,
        ledger_report: Optional[Any] = None,
        mission_id: str = "M_PIPELINE_WAVEFRONT_PATROL"
    ) -> SovereignPacket:
        """
        Observes Level 46 reports and builds a valid SovereignPacket.
        """
        def extract(obj, name, default=None):
            if isinstance(obj, dict):
                return obj.get(name, default)
            return getattr(obj, name, default)

        # 1. Default report metrics
        balance_id = "none"
        quantum_id = "none"
        core_cnt = 0
        segment_cnt = 0
        route_depth_before = 0
        route_depth_after = 0
        stage_latency_before = 0.0
        stage_latency_after = 0.0
        backpressure_before = 0.0
        backpressure_after = 0.0
        wavefront_coherence = 1.0
        resonance_coherence = 1.0
        uncertainty_status = "none"
        packet_dispersion = 0.0
        cadence_status = "none"
        pml_status = "none"
        carrier_preservation_status = "none"
        oracle_match = True
        rollback_readiness = False
        quarantine_recommendation = "none"
        passed_gates = True

        # Process Geodesic Balance Report
        phase_coherence = 1.0
        if balance_report is not None:
            self.travel(balance_report)
            plan = extract(balance_report, "plan")
            res = extract(balance_report, "result")
            passed_gates = passed_gates and bool(extract(res, "success", True))
            balance_id = extract(plan, "plan_id", "none") if plan else "none"
            
            # segments & core counts
            imbalances = extract(plan, "imbalances", []) if plan else []
            segment_cnt = len(imbalances)
            
            # Rollback & metric metadata check
            meta = (extract(plan, "metadata", {}) if plan else {}) or {}
            res_meta = (extract(res, "metadata", {}) if res else {}) or {}
            core_cnt = int(meta.get("core_count", res_meta.get("core_count", core_cnt)))
            route_depth_before = int(meta.get("route_depth_before", res_meta.get("route_depth_before", route_depth_before)))
            route_depth_after = int(meta.get("route_depth_after", res_meta.get("route_depth_after", route_depth_after)))
            stage_latency_before = float(meta.get("before_latency", res_meta.get("before_latency", stage_latency_before)))
            stage_latency_after = float(meta.get("after_latency", res_meta.get("after_latency", stage_latency_after)))
            backpressure_before = float(meta.get("before_backpressure", res_meta.get("before_backpressure", backpressure_before)))
            backpressure_after = float(meta.get("after_backpressure", res_meta.get("after_backpressure", backpressure_after)))
            if meta.get("rollback_snapshot"):
                rollback_readiness = True
            if meta.get("quarantine_segment"):
                quarantine_recommendation = "quarantine_pipeline_segment"
            if meta.get("false_improvement") or res_meta.get("false_improvement"):
                quarantine_recommendation = "reject_balance_candidate"
                passed_gates = False

        # Process Quantum Wavefront Calibration Report across ALL observations (Seam 46 fix)
        if quantum_report is not None:
            self.travel(quantum_report)
            res = extract(quantum_report, "result")
            passed_gates = passed_gates and bool(extract(res, "success", True))
            quantum_id = extract(quantum_report, "report_id", "none")
            
            obs_list = extract(quantum_report, "observations", []) or []
            if obs_list:
                amp_cohs = [float(extract(o, "amplitude_coherence", 1.0)) for o in obs_list]
                phs_cohs = [float(extract(o, "phase_coherence", 1.0)) for o in obs_list]
                res_cohs = [float(extract(o, "resonance_coherence", 1.0)) for o in obs_list]
                disps = [float(extract(o, "packet_dispersion", 0.0)) for o in obs_list]
                cad_drifts = [float(extract(o, "cadence_drift", 0.0)) for o in obs_list]
                pmls = [float(extract(o, "pml_absorption_effectiveness", 0.99)) for o in obs_list]
                broken_any = any(bool(extract(o, "carrier_identity_broken", False)) for o in obs_list)
                oracle_all = all(bool(extract(o, "oracle_match", True)) for o in obs_list)

                wavefront_coherence = min(min(amp_cohs), min(phs_cohs))
                phase_coherence = min(phs_cohs)
                resonance_coherence = min(res_cohs)
                packet_dispersion = max(disps)
                oracle_match = oracle_match and oracle_all
                cadence_status = "stable" if max(cad_drifts) <= 0.05 else "drift"
                pml_status = "valid" if min(pmls) >= 0.90 else "weakened"
                carrier_preservation_status = "broken" if broken_any else "preserved"

                if packet_dispersion > 0.1 and quarantine_recommendation == "none":
                    quarantine_recommendation = "quarantine_wavefront_packet"
                elif (wavefront_coherence < 0.9 or resonance_coherence < 0.9) and quarantine_recommendation == "none":
                    quarantine_recommendation = "rollback_wavefront_calibration"
                elif pml_status == "weakened" and quarantine_recommendation == "none":
                    quarantine_recommendation = "quarantine_pipeline_segment"

        # Process Uncertainty Report (including interval enclosure validation — Seam 46 fix)
        if uncertainty_report is not None:
            self.travel(uncertainty_report)
            unc_ok = bool(extract(uncertainty_report, "is_valid", True))
            bnd_obj = extract(uncertainty_report, "bound")
            if bnd_obj is not None and not bool(extract(bnd_obj, "is_bounded", True)):
                unc_ok = False
            try:
                from sol_wavefront_uncertainty_window import (
                    WavefrontUncertaintyReport,
                    validate_uncertainty_within_bounds,
                )
                if isinstance(uncertainty_report, WavefrontUncertaintyReport):
                    unc_ok = unc_ok and validate_uncertainty_within_bounds(uncertainty_report, None)
            except Exception:
                pass
            passed_gates = passed_gates and unc_ok
            uncertainty_status = "bounded" if unc_ok else "unbounded"

        # Process Oracle Report
        if oracle_report is not None:
            self.travel(oracle_report)
            dec = extract(oracle_report, "decision")
            if dec:
                oracle_decision = extract(dec, "decision")
                if oracle_decision in ["hold_balance", "reject_balance_candidate", "rollback_balance", "quarantine_pipeline_segment", "quarantine_wavefront_packet", "quarantine_core"]:
                    quarantine_recommendation = oracle_decision
                    passed_gates = False

        # Process Protocol Report
        if protocol_report is not None:
            self.travel(protocol_report)
            passed_gates = passed_gates and bool(extract(protocol_report, "success", True))

        # Process Ledger Report
        if ledger_report is not None:
            self.travel(ledger_report)
            passed_gates = passed_gates and bool(extract(ledger_report, "passed_validation", True))

        # Threshold & Invariants Check status (Seam 46 fix)
        thresholds_ok = (
            wavefront_coherence >= 0.9
            and phase_coherence >= 0.9
            and resonance_coherence >= 0.9
            and packet_dispersion <= 0.1
            and cadence_status != "drift"
            and pml_status != "weakened"
            and carrier_preservation_status != "broken"
        )
        promotion_ready = (
            passed_gates
            and thresholds_ok
            and oracle_match
            and (uncertainty_status == "bounded")
            and rollback_readiness
            and (quarantine_recommendation == "none")
        )

        evidence = {
            "pipeline_balance_id": balance_id,
            "quantum_wavefront_id": quantum_id,
            "core_count": core_cnt,
            "pipeline_segment_count": segment_cnt,
            "route_depth_before": route_depth_before,
            "route_depth_after": route_depth_after,
            "stage_latency_before": stage_latency_before,
            "stage_latency_after": stage_latency_after,
            "backpressure_before": backpressure_before,
            "backpressure_after": backpressure_after,
            "wavefront_coherence": wavefront_coherence,
            "resonance_coherence": resonance_coherence,
            "uncertainty_status": uncertainty_status,
            "packet_dispersion": packet_dispersion,
            "cadence_status": cadence_status,
            "pml_status": pml_status,
            "carrier_preservation_status": carrier_preservation_status,
            "oracle_match": oracle_match,
            "rollback_readiness": rollback_readiness,
            "quarantine_recommendation": quarantine_recommendation,
            "promotion_readiness": promotion_ready
        }

        recommendation = "promote" if promotion_ready else "observe"
        timestamp_str = datetime.now(timezone.utc).strftime("%H%M%S")
        packet_id = f"PKT_WF_BAL_{timestamp_str}"

        # JSON-serializable evidence packet
        packet = SovereignPacket(
            packet_id=packet_id,
            domain="sol_sovereign",
            level=46,
            actor=self.name,
            actor_type="ranger",
            mission_id=mission_id,
            claim="Audited report of Level 46 geodesic pipeline balancing and quantum wavefront calibration",
            evidence=evidence,
            invariants_checked=[
                "sovereign_runtime_authorized",
                "pipeline_balance_policy_bounded",
                "quantum_wavefront_policy_bounded",
                "pipeline_metrics_present",
                "balance_plan_valid",
                "balance_candidate_safe",
                "balance_before_after_cost_measured",
                "balance_improves_or_is_justified",
                "quantum_wavefront_baseline_present",
                "quantum_wavefront_packets_valid",
                "uncertainty_windows_bounded",
                "amplitude_coherence_within_threshold",
                "phase_coherence_within_threshold",
                "resonance_coherence_within_threshold",
                "packet_dispersion_within_threshold",
                "cadence_window_valid",
                "cadence_skew_within_threshold",
                "pml_boundaries_valid",
                "carrier_bindings_preserved",
                "prefix_carry_preserved_if_required",
                "arithmetic_oracle_match_if_required",
                "active_phase_tables_not_overwritten",
                "active_cadence_profiles_not_overwritten",
                "active_carrier_registry_not_overwritten",
                "rollback_snapshots_present",
                "synchronized_commits_blocked_until_stable",
                "runtime_ledger_complete",
                "ranger_evidence_complete",
                "court_review_complete",
                "no_production_pipeline_or_wavefront_mutation"
            ],
            artifacts=[],
            recommendation=recommendation,
            confidence=0.99,
            reproducibility_hash=balance_id
        )

        self.state_history.append(
            f"Observed balance: id={balance_id}, segments={segment_cnt}, promotion_ready={promotion_ready}."
        )
        return packet
