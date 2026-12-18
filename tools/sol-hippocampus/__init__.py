# SOL Hippocampus — Phase 5
"""
Full Hippocampus: manifold-as-memory, dream cycles, retrieval-augmented
experiments, and meta-learning.

The core SOL engine and default_graph.json are IMMUTABLE — they act as the
quantum transducer.  This package layers additive memory traces on top,
creating the overlay through graph composition at engine-creation time.

    from sol_hippocampus.memory_overlay import MemoryOverlay
    overlay = MemoryOverlay()
    engine = overlay.create_engine()
"""
