# Deer-RE agent instructions

- Keep code documentation and reports in English. Work on the requested branch;
  never modify the default branch. Commit as
  `fgsfds <4870330+fgsfds@users.noreply.github.com>`, signed with `141D19E46490A9B1`.
- For exact C restoration, read [deer-exact-restoration](.agents/skills/deer-exact-restoration/SKILL.md)
  once per task. Follow [workflow](docs/RESTORATION-WORKFLOW.md) for discovery,
  Ghidra and integration; read only relevant source, ABI and unresolved notes.
- Prefer readable C and truthful ABIs. Preserve exact instructions, LE relocation
  classes/sites/targets, alignment and reachable entries. Behavior or source
  similarity alone does not qualify a replacement. Account for inline ASM separately.
- Use pinned Watcom in windowless DOSBox Staging for local restoration. Serialize
  this checkout's compiler launches, confirm exit before another launch, and leave
  other repos' jobs alone. Freeze source/tool inputs during gates. Skip game smoke.
- Serialize GPG-backed Git operations with one signer/pusher. After the final
  operation, confirm no `gpg`, `gpgconf`, `gpgsm`, Git signing client or DOSBox job
  is active, then run `gpgconf --kill keyboxd` from its installation directory and
  verify `keyboxd.exe` exited. If `gpgconf` cannot launch, stop `keyboxd.exe` only
  after confirming no client is active. Never stop a daemon while a client runs;
  leave `gpg-agent` running.
- Keep probes, projects and full logs in ignored `work/`. The integrator owns
  production edits, registries, acceptance, attribution, small docs updates and
  publication. Delegate only independent questions using [profiles](docs/RESTORATION-AGENTS.md).
- Use [exact build and verification](docs/EXACT-BUILD.md) for acceptance commands
  and pinned provenance. After an authorized push, observe all checks for the exact
  SHA to completion using the [CI procedure](docs/RESTORATION-AGENTS.md#ci-observation).
  Pending, missing or skipped expected checks are unverified; retain live handles.
- A bounded documentation/configuration request does not resume a paused
  restoration goal. Leave coverage and ETA checkpoints unchanged for docs-only work.

## Documentation rules

- Default to no tracked docs change for a code batch. Save only facts that change
  a future restoration decision, prevent a known failed probe, or reproduce/verify
  the build. Routine progress belongs in chat.
- Give each fact one home: current coverage/resume points/ETA in
  [status](docs/C-RESTORATION-PROGRESS.md), unresolved failures in
  [attempts](docs/C-REWRITE-ATTEMPTS.md), methods in the relevant guide, and
  implementation/ABI contracts beside source or verifiers. Link instead of repeating.
- Replace snapshots; never append batch histories. Retain at most the ETA baseline
  and two recent comparable checkpoints. Keep plans, handoffs, session chronology,
  temporary environment problems, full logs, exhaustive matrices, disassembly,
  rolling test counts and CI IDs in ignored `work/` or chat.
- Keep a failed attempt only if it rules out a plausible approach or supplies a
  reproducible mismatch and evidenced next probe. Use at most three sentences:
  target/nondefault flags or variant; first meaningful mismatch; next hypothesis
  and one evidence path. Merge equivalent failures; inconclusive trials stay in scratch.
- Remove resolved blockers in the same change. Preserve still-relevant constraints
  in their proper home, without success stories or solved probe sequences. Check
  current source and attribution before retaining an alleged gap.
- Edit existing sections first. New findings normally fit within 100 words; longer
  text needs necessary commands, ABI/domain constraints, provenance or licenses.
  Preserve copyright/license notices. Do not add recaps or boilerplate entries.
- Apply these rules to READMEs, skills, generated docs, comments and agent output.
  Do not hide reports in docstrings or schemas. Allow "no durable finding" instead
  of requiring filler. Commit messages cover the change, reason, material validation
  and limitations, not intermediate probes or prior accomplishments.
- Before committing, prune stale/duplicate text and check affected facts and links.
  Docs-only cleanup should shrink narrative; net growth must supply missing
  actionable information. Delete sentences that would not change a future action,
  constraint or reproducible check. Leave unchanged decisions and metrics alone.

## Source code references

Start with the [pinned Build input provenance](docs/EXACT-BUILD.md#input-provenance).
Use NBlood/Redneck-Rampage-RE actively for algorithms, types and compiler idioms;
verify every proposed match against Deer instructions and relocations. Preserve
upstream attribution and licenses. Additional references:

- <https://github.com/fabiensanglard/vanilla_duke3D>
- <https://github.com/NBlood/Redneck-Rampage-RE/>
- <https://github.com/videogamepreservation/dukenukem3d>
- <https://github.com/commercial-game-sources/duke_nukem_3d>
- <https://github.com/NBlood/Blood-RE>
