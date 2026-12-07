# Matching C restoration workflow

A bounded docs/configuration request leaves a paused restoration goal paused.
Use [exact build](EXACT-BUILD.md) for tool setup, commands and input provenance.

## Discover and probe

Start from historical source or the hash-verified original `RDH.EXE`; existing
assembly is not a required starting point. For unfamiliar code, recover boundaries,
ABI, types and control flow from callers and data consumers before naming it.
Consult [unresolved attempts](C-REWRITE-ATTEMPTS.md) before repeating research.

Locate the target in `src/` and `tools/verify_control.py` (`CODE`, bindings, flags
and guards); pinned Build modules also use `tools/link_enginera.py` and
`tools/data/enginera-bindings.json`. Record complete spans, reference identity,
compiler flags and expected LE classes/sites/targets in ignored `work/<probe>/`.
At the first mismatch distinguish load width/promotion, live registers, allocation,
scheduling, branch targets and OMF symbol/addend. Budget distinct hypotheses and
save the first useful candidate before another experiment.

## Ghidra tools

Prefer [ghidra-bundle](https://github.com/felipe-dos-santos81/ghidra-bundle) when
available, or an installed Ghidra with `lx-loader`. Import the verified original
`RDH.EXE` as LE/LX, not as an MZ stub or raw binary. Check object bases, permissions,
entry points and relocation sites/targets against [image layout](RDH.md) and
`tools/rdh.py` (`OBJECTS`, `Image.fixups`, `Image.file_offset`). Record any address
translation; a file offset, object-relative offset and loaded address differ.
GhidraDosToolbox supplies DOS stub/interrupt context, not the 32-bit engine map.

Use GhidraMCP/ReVa, when connected, for bounded function, caller, reference and
data queries. Keep endpoints on localhost; script tools execute inside Ghidra.
Trace strings, filenames, dispatch entries and interrupts through callers and
consumers before assigning names or layouts. Export only needed pseudocode,
callers, data and original bytes to ignored `work/`; keep projects there too.
Guessed types and pseudocode remain hypotheses until instructions and fixups agree.
Optional LLM/cloud decompilers are not required.

Without the LE loader, use BinaryLoader only for extracted raw x86 spans with a
recorded base and dependencies. Such imports lack LE relocation/context evidence;
compare on-disk operands with the loaded view before interpreting addresses.
REA is optional and does not load LE/LX: passing `RDH.EXE` can analyze only the
16-bit stub. Use it only for supported comparison inputs or extracted raw spans,
never to establish LE boundaries, relocation classes or exact byte matches.

Deer has no Fate `tools/restore.py`, `FateContext.java` or mapped-image exporter.
Do not copy Fate's headless commands or claim a relocation-applied draft without
an explicit verified export. Headless Ghidra is usable with the LE loader or
properly prepared raw inputs; its output still requires the checks below.

## Integrate and accept

Follow [exact restoration](../.agents/skills/deer-exact-restoration/SKILL.md).
Prefer whole readable C and defined arithmetic with truthful register/stack
contracts. Keep original ASM until the replacement qualifies. Guard instruction
corrections and every affected OMF fixup; prove independence before reordering.
Preserve private frame ownership, shared returns, padding and incoming entries.
Behavior-only comparisons help diagnose errors but do not qualify production code.

The integrator owns production edits and gates. Use pinned Watcom and serialize
windowless DOSBox Staging launches for this checkout; confirm exit before another
launch and leave other repos' jobs alone. Freeze source/tool inputs during gates.

```powershell
python tools/verify_ci_build.py --dosbox work/dosbox-staging/dosbox.exe
# After current sources pass exact acceptance:
python tools/code_attribution.py work/ci-build/RDH.EXE
# For tooling or verifier changes:
python -m unittest discover -s tools -p 'test_*.py'
```

The build verifies the pinned whole image, including loader/fixups. Count native C,
inline ASM, guarded instructions and unknown/data bytes separately; registration
as C alone does not establish compiler-generated coverage. Skip gameplay smoke.
After an authorized push, follow [exact-SHA CI observation](RESTORATION-AGENTS.md#ci-observation).
Keep only durable findings under the [documentation rules](../AGENTS.md#documentation-rules).
