---
name: powerslave-restoration-coordination
description: Manage PowerSlave batches, serialized windowless compiler runs, signed checkpoints and exact-commit CI observation.
---

# PowerSlave checkpoints

Use [the helper](../../../.codex/agents/powerslave-helper.toml) for optional,
low-cost checks of existing logs, lists or links. Supply one question,
a fixed revision, paths and a stop condition. Recheck the findings locally.
The primary agent runs compilers, integrates changes, performs
[acceptance](../../../docs/RESTORATION-WORKFLOW.md#acceptance) and handles
[authorized publication and CI](../../../docs/RESTORATION-WORKFLOW.md#publishing-and-ci).

Keep inputs frozen and serialize windowless launches in this checkout.
On pause, stop new launches and track the active process until exit.
Preserve live handles through waits. A timeout does not authorize a retry.
Documentation and setup leave restoration paused.
