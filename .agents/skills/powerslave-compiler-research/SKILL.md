---
name: powerslave-compiler-research
description: Investigate bounded historical compiler, data-layout and ABI hypotheses needed for exact PowerSlave assembly restoration.
---

Read the exact-restoration skill first. Current scope ends at independent
assembly recreation; pause at 100% and do not start C conversion or C probes.
The C-oriented guidance below is dormant unless separately authorized later.
Fate's Watcom 10.5 pin is not evidence for
PowerSlave: establish the target compiler, runtime library, flags and ABI.

For record or allocator questions, read
[compiler buffer constraints](../../../docs/COMPILER-BUFFER-MODEL.md).
The pinned research compiler allocates 256-byte main backing buffers while
limiting normal records to 192 bytes. Its separate source-reader allocation
is 4098 bytes with a 4096-byte read limit. Do not treat these as interchangeable
or infer an allocation chronology from matching arithmetic or source windows.

Start with a pinned reference, full routine boundaries, assembly source, known
LE sites/targets and one unresolved hypothesis. Inspect callers and consumers
before naming uncertain layouts. Consult historical Build/PCExhumed source with
attribution; similar source does not establish byte identity.

State the semantic operation, suspected compiler decision, expected instruction
change and budget (normally one probe, at most three distinct variants). Save
source/flags/hashes, exact commands and first meaningful byte/instruction or
relocation mismatch under work/. Stop after the budget; a new experiment needs
a new hypothesis. Avoid repeated expression spelling matrices.

Use defined C semantics: explicit widths, unsigned wrapping, valid shifts and
object bounds. Treat partial registers, clobbers, shared returns and outgoing
arguments as ABI questions. Prefer complete readable compiler-generated C over
inline instructions. Never hide behavior in false constants or raw byte arrays.

Return a stable exact candidate or restored baseline with evidence paths. Parent
owns production integration and full executable acceptance. Behavior, object
size, prefixes and relocation counts alone do not establish an exact match.
