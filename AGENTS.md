# PowerSlave-RE agent instructions

Adapted from the Fate-RE restoration workflow at the user's request.

- Keep instructions, skills, restoration notes, and reports in English.
- First restore a complete symbolic assembly build that needs no original
  executable. Only then convert assembly to C that replaces it in the production
  build and preserves exact executable bytes and LE relocation sites/targets.
- Keep assembly restoration on `main`. Once independent assembly is complete,
  start and push the C conversion on a separate branch, as requested by the user.
- Use [exact restoration](.agents/skills/powerslave-exact-restoration/SKILL.md)
  for acceptance, [coordination](.agents/skills/powerslave-restoration-coordination/SKILL.md)
  for delegation, and [compiler research](.agents/skills/powerslave-compiler-research/SKILL.md)
  only for novel compiler/ABI questions.
- Never substitute binary slices, incbin payloads, opaque byte arrays, or
  instruction bytes disguised as data for restored code. Reference executables
  are analysis and verification inputs. Track remaining reference dependencies
  honestly: the inherited full builder still copies unrestored payload bytes.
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
- Keep probes and logs under ignored `work/`. Assign disjoint routines and
  scratch paths. The integrator owns shared builds, bindings, inventories,
  acceptance, commits, and pushes. Freeze source during verification.
- Use [role profiles](docs/RESTORATION-AGENTS.md) for bounded useful work, usually
  zero to two children, within host limits. Use fresh context and supported
  model/effort settings. No worker quota or speculative research assignments.
- Push focused progress regularly on the current restoration branch. Use
  `fgsfds <4870330+fgsfds@users.noreply.github.com>` and **unsigned commits**
  (`git -c commit.gpgsign=false commit`). Do not enable signing inherited from Fate.
- Delegate exact-SHA CI monitoring after active-work pushes. Pending, skipped,
  absent, or inaccessible checks are unverified. Fix failures and watch the
  correction SHA. Never post comments or dispatch/retry CI without authorization.
- Stop restoration workers on explicit pause. Configuration alone does not
  resume paused work. Run DOSBox windowless if needed; skip game smoke for this task.
- This checkout has no `restore.py`, pinned C compiler, or C registration suite.
  Do not invent those capabilities or reuse Fate's Watcom 10.5 pin. Establish
  PowerSlave-specific compiler evidence when phase two begins.
