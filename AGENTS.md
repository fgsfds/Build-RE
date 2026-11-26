# PowerSlave-RE agent instructions

Adapted from the Fate-RE restoration workflow at the user's request.

- Keep instructions, skills, restoration notes, and reports in English.
- Restore a complete symbolic assembly build that needs no original executable
  and reproduces all three pinned complete files and LE relocation sites/targets.
- Current user stop condition: pause the goal when independent assembly recreation
  reaches 100% and the complete-file hashes match. Do not proceed to a C rewrite.
  This supersedes the earlier instruction to start C on a separate branch.
- Continue assembly restoration on `main`, following the user's explicit
  instruction to merge `restoration/assembly` into `main`. This supersedes the
  earlier separate-branch restriction. Push verified progress unsigned.
- Use [exact restoration](.agents/skills/powerslave-exact-restoration/SKILL.md)
  for acceptance, [workflow](.agents/skills/powerslave-restoration-coordination/SKILL.md)
  for validation and checkpoints, and [compiler research](.agents/skills/powerslave-compiler-research/SKILL.md)
  only for novel compiler/ABI questions.
- Never substitute binary slices, incbin payloads, opaque byte arrays, or
  instruction bytes disguised as data for restored code. Reference executables
  are analysis and verification inputs. Track remaining reference dependencies
  honestly: the inherited full builder still copies unrestored payload bytes.
- For allocation-history research, use the verified distinctions in
  [compiler buffer constraints](docs/COMPILER-BUFFER-MODEL.md): backing capacity,
  record limit and source-read capacity are separate quantities. These facts
  pin one research compiler, not the exact producer of every target object.
- Preserve symbol names, calling conventions, shared returns, padding, licenses,
  and version-specific bindings. Restore data through named fields or justified
  algorithms. Do not count copied bytes as restoration.
- Run `python -B tools/verify_source.py` for all three targets. After changing
  production code or tooling, also freshly run `python -B tools/build_powerslave.py
  <references> --out work/verified-executables`. It pins each original and output
  by size, CRC32, and SHA-256 and compares complete files. This verifies matching
  output, not independence from the original; audit dependencies separately.
- Report source restoration and reference dependency separately. Use explicit
  denominators and measured inventories for percentages; behavior, matching
  prefixes, or a stale output hash do not earn exact restoration credit.
- Keep probes and logs under ignored `work/`. The primary assistant owns builds,
  bindings, inventories, review, acceptance, commits and pushes. Freeze source
  during verification.
- Work without subagents, as the user requested. Custom agent profiles have
  been removed. Do not spawn or resume subagents. Follow the
  [restoration workflow](docs/RESTORATION-WORKFLOW.md).
- Push focused progress regularly on the current restoration branch. Use
  `fgsfds <4870330+fgsfds@users.noreply.github.com>` and **unsigned commits**
  (`git -c commit.gpgsign=false commit`). Do not enable signing inherited from Fate.
- Monitor exact-SHA CI directly after active-work pushes. Pending, skipped,
  absent, or inaccessible checks are unverified. Fix failures and watch the
  correction SHA. Never post comments or dispatch/retry CI without authorization.
- Stop restoration on explicit pause. Configuration alone does not resume
  paused work. Run DOSBox windowless if needed; skip game smoke for this task.
- This checkout has no `restore.py`, pinned C compiler, or C registration suite.
  Do not invent those capabilities or reuse Fate's Watcom 10.5 pin. Establish
  PowerSlave-specific compiler evidence for historical layout questions; no C
  phase is currently authorized.
