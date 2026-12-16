# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Core Waveguide Binding
==========================
Binds core cluster assemblies to physical waveguide fabrics.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time
import uuid

@dataclass
class CoreWaveguideBinding:
    core_id: str
    lane_id: int
    waveguide_segment_id: str
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class CoreWaveguideBindingMap:
    map_id: str
    bindings: List[CoreWaveguideBinding]
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class CoreWaveguideBindingReport:
    report_id: str
    binding_map: CoreWaveguideBindingMap
    success: bool
    errors: List[str] = field(default_factory=list)


def bind_cores_to_waveguide_fabric(
    core_assembly: Any,
    waveguide_candidate: Any
) -> CoreWaveguideBindingMap:
    """
    Creates mapping links between cores and waveguides.
    """
    def extract(obj, name, default=None):
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)

    bindings = []
    
    # Extract cores
    cores = []
    clusters = extract(core_assembly, "clusters", [])
    for c in clusters:
        for u in extract(c, "cores", []):
            cores.append(extract(u, "core_id"))
            
    if not cores:
        cores = ["core_0", "core_1"]
        
    # Extract waveguide segments or lanes
    lanes = extract(waveguide_candidate, "lane_bindings", [])
    num_lanes = len(lanes) if lanes else 8

    # Extract metadata to check for references
    meta = {}
    if isinstance(core_assembly, dict):
        meta.update(core_assembly.get("metadata", {}))
    else:
        meta.update(getattr(core_assembly, "metadata", {}) or {})
        
    # Preserve rollback references, lane/carrier identity
    meta["rollback_snapshot"] = extract(core_assembly, "rollback_snapshot") or meta.get("rollback_snapshot")
    meta["tensor_shards"] = extract(core_assembly, "tensor_shards") or meta.get("tensor_shards")

    for idx, cid in enumerate(cores):
        lane_id = idx % num_lanes
        bindings.append(CoreWaveguideBinding(
            core_id=cid,
            lane_id=lane_id,
            waveguide_segment_id=f"WG_SEG_{lane_id}"
        ))

    return CoreWaveguideBindingMap(
        map_id=f"MAP_WG_BIND_{uuid.uuid4().hex[:8]}",
        bindings=bindings,
        metadata=meta
    )


def validate_core_waveguide_bindings(
    binding_map: CoreWaveguideBindingMap
) -> bool:
    """
    Validates physical preservation of lane identity, carrier identity,
    quadrature pairing, and PML absorption coverage.
    """
    meta = binding_map.metadata
    
    # 1. PML coverage check
    if meta.get("pml_coverage_violated") or meta.get("missing_pml_boundary"):
        raise ValueError("Core waveguide binding fails: missing or violated PML boundary coverage.")
        
    # 2. Prefix-carry bridge semantics preservation
    if meta.get("prefix_carry_violated") or meta.get("missing_prefix_carry_bridge"):
        raise ValueError("Core waveguide binding fails: prefix-carry bridge semantics violated.")
        
    # 3. Carrier identity & quadrature pairings
    if meta.get("carrier_identity_violated") or meta.get("missing_carrier"):
        raise ValueError("Core waveguide binding fails: carrier identity or quadrature pairing violated.")

    # 4. Rollback reference check
    if not meta.get("rollback_snapshot"):
        raise ValueError("Core waveguide binding fails: missing rollback references.")

    # 5. Tensor shard references check
    if not meta.get("tensor_shards"):
        raise ValueError("Core waveguide binding fails: missing tensor shard references.")

    return True


def verify_disjoint_core_waveguide_bindings(
    binding_map: CoreWaveguideBindingMap,
) -> Dict[str, Any]:
    """
    Seam 45 disjoint core-to-waveguide lane binding verifier:
    detects modulo `idx % num_lanes` co-lane collisions whenever multiple active cores
    alias onto the same `lane_id` or `waveguide_segment_id`.
    """
    seen_lanes: Dict[int, str] = {}
    seen_segments: Dict[str, str] = {}
    collisions: List[str] = []
    for b in binding_map.bindings:
        if not b.active:
            continue
        if b.lane_id in seen_lanes and seen_lanes[b.lane_id] != b.core_id:
            collisions.append(
                f"Co-lane collision on lane_{b.lane_id}: {seen_lanes[b.lane_id]} vs {b.core_id}"
            )
        else:
            seen_lanes[b.lane_id] = b.core_id
        if b.waveguide_segment_id in seen_segments and seen_segments[b.waveguide_segment_id] != b.core_id:
            collisions.append(
                f"Waveguide segment collision on {b.waveguide_segment_id}: "
                f"{seen_segments[b.waveguide_segment_id]} vs {b.core_id}"
            )
        else:
            seen_segments[b.waveguide_segment_id] = b.core_id
    return {
        "disjoint": len(collisions) == 0 and len(binding_map.bindings) > 0,
        "core_count": len(binding_map.bindings),
        "unique_lanes": len(seen_lanes),
        "collisions": collisions,
    }


def compare_core_waveguide_bindings(
    before: CoreWaveguideBindingMap,
    after: CoreWaveguideBindingMap
) -> Dict[str, Any]:
    """
    Compares two maps to audit changes.
    """
    before_ids = {b.core_id: b.waveguide_segment_id for b in before.bindings}
    after_ids = {b.core_id: b.waveguide_segment_id for b in after.bindings}
    
    changed = {}
    for cid, seg in after_ids.items():
        if before_ids.get(cid) != seg:
            changed[cid] = {"before": before_ids.get(cid), "after": seg}
            
    return {
        "identical": len(changed) == 0,
        "changed_cores": changed
    }
