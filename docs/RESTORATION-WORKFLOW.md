# Restoration workflow

Assembly restoration continues on `main` following the user's explicit request
to merge `restoration/assembly` and continue there. Push verified progress with
unsigned commits. The earlier separate-branch restriction is superseded.

Continue restoration with the primary assistant only. The user requested removal
of the custom subagents. Do not spawn or resume restoration subagents.

Use the [exact-restoration skill](../.agents/skills/powerslave-exact-restoration/SKILL.md)
for acceptance and the [workflow skill](../.agents/skills/powerslave-restoration-coordination/SKILL.md)
for frozen snapshots, serialized builds, checkpoints and CI monitoring.

Keep probes and evidence under ignored `work/`. Freeze production inputs during
validation. Reuse a confirmed live process handle; an observation timeout does
not justify starting another build. Review provenance directly against pinned
originals and readable declarations before adding restoration credit.

After each unsigned push, monitor all push-triggered workflows for that exact
full SHA. Record run IDs, attempts and terminal job results. Pending, absent,
skipped or inaccessible checks do not prove success. Do not retry or dispatch
workflows or post comments without authorization.

The current scope ends at independent symbolic assembly that reproduces all
three pinned complete executables without original payload inputs. At that
point pause the goal as requested. Do not begin a C rewrite.
