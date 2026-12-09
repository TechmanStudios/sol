"""
SOL Pure-Wave Substrate & Compilers (`pure_wave`)
=================================================
Canonical promoted home of Venue 5 Pure-Wave hardware/compiler stack:
  - `hybrid_subsystem_framework`: `UniversalManifold`, `ManifoldGroup`, `MicroInstructionSequencer`, `BatchPureWaveVerifier`, `Instruction`
  - `logos_compiler`: `LogosCompiler`, `CompiledLogosProgram`
  - `lumina_compiler`: `LuminaCompiler`, `LuminaAgent`, `LuminaASTVisitor`, `ComponentInstance`
"""
from __future__ import annotations

from .hybrid_subsystem_framework import (
    BasinConfig,
    BatchPureWaveVerifier,
    Instruction,
    ManifoldGroup,
    MicroInstructionSequencer,
    UniversalManifold,
)
from .logos_compiler import CompiledLogosProgram, LogosCompiler
from .lumina_compiler import ComponentInstance, LuminaASTVisitor, LuminaAgent, LuminaCompiler

__all__ = [
    "BasinConfig",
    "BatchPureWaveVerifier",
    "CompiledLogosProgram",
    "ComponentInstance",
    "Instruction",
    "LogosCompiler",
    "LuminaASTVisitor",
    "LuminaAgent",
    "LuminaCompiler",
    "ManifoldGroup",
    "MicroInstructionSequencer",
    "UniversalManifold",
]
