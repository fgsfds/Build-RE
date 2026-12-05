---
name: powerslave-exact-restoration
description: Restore PowerSlave/Exhumed routines to readable C with pinned Watcom, exact instruction and LE relocation matching across all three releases, while preserving the 100% self-contained assembly build.
---

# Exact PowerSlave C restoration

Read repository `AGENTS.md` and `docs/RESTORATION-WORKFLOW.md` once per task.
Use [Watcom techniques](../../../docs/WATCOM-IDIOMS.md) before repeating a
compiler experiment.

- Prefer whole readable C, truthful register ABIs, and defined arithmetic.
  Preserve exact assembly in `src/` so `tools/build_source_only.py` and
  `tools/verify_source.py` remain 100% green across all three targets
  (`powerslave-us-retail`, `exhumed-eu-retail`, `powerslave-1996-09-24-modified`).
  Behavior or source similarity alone never establishes instruction/LE equality.
- Probe in ignored `work/` against the pinned spans in
  `tools/inputs/source-spans.json` and symbols in `tools/inputs/debug-metadata.json`.
  Compare bytes and LE relocation classes, sites, and targets across all three
  releases, including unplaced returns, wrappers, and tables.
- Consult PCExhumed (`work/refs/NBlood/source/exhumed/src/`) and
  `work/refs/PowerslaveGDX` when helpful, preserving attribution/licenses.
- Acceptance for C restoration runs `tools/c_restoration.py`,
  `tools/verify_source.py`, `tools/build_source_only.py --out work/source-only-executables`,
  and `python -m unittest discover -s tools/tests`.
- Keep concise unresolved failures and next hypotheses in
  [attempts](../../../docs/C-RESTORATION-ATTEMPTS.md), current C-restoration
  metrics and compiler pin in [progress](../../../docs/C-RESTORATION-PROGRESS.md),
  and detailed logs in ignored `work/`.
- If GPG-backed Git signing is used, serialize signing operations (never run
  signing jobs concurrently) and verify no `gpg`, `gpgconf`, Git signing client,
  or DOSBox job is active before cleaning up idle `keyboxd.exe` daemons from
  the same GnuPG installation; never stop a daemon while a client is active.

Use the workflow skill for serialized validation and direct CI monitoring,
and compiler-research for novel ABI questions. Work without subagents.
The primary assistant owns acceptance and unsigned progress pushes.
