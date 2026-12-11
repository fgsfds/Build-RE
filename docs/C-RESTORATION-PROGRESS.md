# Restoration status

Current checkpoint: 2026-12-11, Europe/Belgrade. Restoration is active.
Redneck screen-capture and `setgamemode` adaptations add 330 compiler bytes;
all 67 `setgamemode` LE sites and the exact image gate pass.

## Measured coverage

| Category | Code-bearing bytes |
| --- | ---: |
| Compiler-generated C, lower bound | 164,898 |
| Guarded instruction replacements, upper bound | 56,875 |
| Verified inline assembly | 3,643 |
| Inline-containing code not yet classified | 56 |
| Assembly source, upper bound | 2,612 |
| Pinned engine/library code not yet attributed | 285,836 |
| Whole denominator | 513,920 |

Remaining assembly **<=67.9137%**, including inline, guards and unattributed
objects. The denominator excludes 2,229 verified C data bytes but can still
include embedded data/alignment. Registered pinned-object replacements total
36,109 bytes; registration as C does not make guarded bytes compiler-generated.

Acceptance commands and attribution definitions are in [EXACT-BUILD.md](EXACT-BUILD.md);
image layout and hashes are in [RDH.md](RDH.md).

## Resume points

- Continue ENGINE/A and pinned library restoration; their remaining code
  dominates coverage. Use the pinned NBlood/Redneck-Rampage-RE reference.
- Reduce existing guards and inline primitives as well as adding new C spans.
  High-cost candidates include runtime interpreter, overhead map, player/actor
  movement, handle-tree deletion, cache transfers and allocation.
- Small shared-frame remnants need context-aware compilation, not independent
  function replacements: `mc_log_detail`, `mc_slow_active`, `mc_tree_first`.
- Collision helpers retain overflow, aliasing and native division faults;
  retry frame/register allocation. See the research notes for local evidence.

## Estimate checkpoints

Time is active goal seconds, excluding requested pauses.

| Checkpoint | Active seconds | Compiler bytes | Projected hours remaining |
| --- | ---: | ---: | ---: |
| Reaudited baseline | 134 | 1,993 | - |
| Runtime opcode 42 palette staging | 120,263 | 164,568 | 71.7 |
| Redneck screen-capture C | 122,304 | 164,616 | 72.9 |
| Redneck setgamemode C | 124,729 | 164,898 | 74.2 |
| ENGINE renderer probes (no accepted span) | 127,702 | 164,898 | 75.9 |
| ENGINE C layout probes (no accepted span) | 129,468 | 164,898 | 77.0 |

Projection: `(513920 - C) * (seconds - 134) / (C - 1993) / 3600`.
It extrapolates the cumulative measured rate through the entire remaining scope;
irreducible assembly and harder routines make it approximate. Recompute after
accepted code changes; documentation edits do not change coverage.
