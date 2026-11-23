---
name: powerslave-compiler-research
description: Investigate bounded historical compiler and ABI hypotheses for exact PowerSlave C conversion after independent assembly restoration.
---

Read the exact-restoration skill first. Do not start C conversion before the
independent assembly milestone. Fate's Watcom 10.5 pin is not evidence for
PowerSlave: establish the target compiler, runtime library, flags and ABI.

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
