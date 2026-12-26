---
name: lot7p-exact-restoration
description: Recover matching Lot7P C on main and verify code, inline assembly, LE fixups and all five production images.
---

Follow [AGENTS.md](../../../AGENTS.md) and the [workflow](../../../docs/RESTORATION-WORKFLOW.md).
Use matching-decomp on demand. Start with `restore.py context`. Load compiler
research for a concrete ABI or allocation question and coordination only for
independent work. Keep the accepted assembly as the comparison baseline.

## C stage

- Establish the actual compiler, flags, ABI, and object format through evidence. Do not assume Fate's Watcom version or helper contracts apply here.
- Prefer a whole readable, defined C routine. Preserve truncation, wrapping, carry/high products, partial registers, clobbers, stack cleanup, volatile accesses, continuations, and shared returns explicitly. Do not use undefined behavior to force a match.
- Convert data as typed declarations after tracing readers' field widths, strides and mutability. Confirm storage segment and public-symbol spelling from the actual object. Watcom's current readonly mask array emits in `_TEXT`/`CODE` with a leading-underscore public; this observation does not qualify other declarations. Do not hide machine instructions in C byte arrays.
- Keep the accepted assembly until the C object matches full code and LE evidence and is linked into the same production build. A private C demo build does not qualify.
- Rebuild complete current-source images and check all pinned hashes. Keep assembly-free C separate from mixed C/inline assembly in measured attribution.
- Count only compiled replacements actually used by the accepted whole-image build. Report C instruction bytes and C data bytes separately, with overlapping ranges counted once. `C-ATTRIBUTION.JSON` records the current CLI build mode and complete-file denominators; declarations or isolated probes alone earn no production attribution.

## Checkpoints

Update current coverage in `README.md` and findings in `docs/RECONSTRUCTION.md` only from frozen evidence. Keep commits focused, signed as specified in AGENTS.md, and on the requested branch. Preserve attribution/licenses for historical source references. Use an independent bounded review when ABI, coverage, or acceptance claims warrant it. After an authorized active-work push, the integrator observes CI for the exact SHA using the routing guide. Absent required checks remain unverified.
