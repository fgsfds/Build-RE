---
name: powerslave-restoration-coordination
description: Coordinate PowerSlave C restoration with frozen evidence, serialized DOSBox compilation, checkpoints, and direct exact-SHA CI monitoring.
---

Read `docs/RESTORATION-WORKFLOW.md` once. Work only as the primary assistant on
`c-restoration`. The user removed custom subagents; do not spawn or resume them.

- Keep research, probes, and logs under ignored `work/`. Own source
  integration, manifest changes, provenance review, inventories, acceptance,
  unsigned commits, and pushes directly.
- Freeze production inputs during validation and serialize compiler/DOSBox work
  owned by this checkout. Confirm process exit before starting another launch.
- Preserve exact bytes, LE relocation classes/sites/targets, and the 100%
  self-contained assembly baseline (`tools/build_source_only.py` and
  `tools/verify_source.py`).
- After each push, monitor all push-triggered workflows/checks for the exact
  full SHA, across pagination and attempts. Record run IDs and terminal job
  results. Pending, absent, skipped, or inaccessible checks are unverified.
  Fix failures and monitor the correction SHA. Do not retry or dispatch
  workflows or post comments without authorization.
