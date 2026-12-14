"""Project Sage, Stage 1.

A virtual network of coupled units ("points") joined by "threads", simulated as
bidirectional delay lines meeting at lossless scattering junctions.

Stage 1 asks one question only (CLAUDE.md §2): can this substrate sustain
activity near criticality within a narrow, identifiable parameter window?

Nothing in this package produces natural language, calls a language model, or
implements behaviour at the network level. See CLAUDE.md §1.
"""

__all__ = ["config", "junction", "provenance", "runfolder"]
