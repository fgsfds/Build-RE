---
name: powerslave-restoration-coordination
description: Manage PowerSlave batches, serialized windowless compiler runs, signed checkpoints and exact-commit CI observation.
---

# Restoration checkpoints

Follow [AGENTS.md](../../../AGENTS.md) on `main`. Work as the primary
assistant without subagents. Preserve the assembly branch and respect
explicit pauses, including during setup and documentation changes.

- [Plan a batch](../../../docs/RESTORATION-WORKFLOW.md#plan-a-batch).
  Group related matches, reuse valid checks and keep experiments in ignored
  `work/`.
- Follow the [runner requirements](../../../docs/RESTORATION-WORKFLOW.md#compiler-environment).
  Serialize this checkout's DOSBox Staging launches and verify termination.
- Freeze inputs and run [acceptance](../../../docs/RESTORATION-WORKFLOW.md#acceptance)
  once. Review the staged files, attribution and licenses. Keep private
  inputs, tool outputs and logs out of the commit.
- Sign authorized commits, verify the remote SHA after a push and follow
  [all checks for that SHA](../../../docs/RESTORATION-WORKFLOW.md#publishing-and-ci).
  Preserve live run handles across waits. Never dispatch or retry without
  authorization.
