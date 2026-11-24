# Legacy-prefix NASM backend

`*.legacy.asm` modules use NASM 3.02 with a narrow source change to prefix
emission in 32-bit mode. When operand-size and segment prefixes are both
present, the operand-size prefix precedes the segment prefix, matching the
original Watcom output. Parsing, instruction selection and generated instruction
lengths use NASM's normal paths. No generated game bytes are patched.

The bundled Windows x86 executable has SHA-256
`c98d2571b4a168bb8fbdd78558dff0f924f67f35754bf1153238aa0a999c384f`.
`tools/legacy_nasm.py` checks it and the NASM license against
`tools/inputs/nasm-legacy.sha256`. Ordinary `.asm` sources still use stock NASM;
`.s` sources use GNU. On other platforms, build NASM from the pinned source with
the same patch and set `POWERSLAVE_NASM_LEGACY` to that executable. The source
span hashes and relocation checks apply regardless of the selected backend.

The encoder and patch are under the [NASM BSD-2-Clause license](../tools/inputs/nasm-legacy/LICENSE).
The rebuild uses the pinned Open Watcom C compiler and its runtime under the
[Sybase Open Watcom Public License](../licenses/SYBASE-OPEN-WATCOM.txt).
This compiler builds the assembler tool; it is not a pin for phase-two game C.

## Rebuild the assembler

| Build input | SHA-256 |
| --- | --- |
| `nasm-3.02.tar.xz` | `87336eba53b4acfe917424ab5d500d2b0054d9f5148d35c2273ccf2cfb712f0d` |
| `nasm-3.02-prefix-order.patch` | `a6bb85084b8f166200122deab4ce6757f784f9951f9bcc31c522d89e24502115` |
| `open-watcom-2_0-c-win-x64.exe` | `d4e496c593ef2acbc54d1eaeb31b31d9c62f86e39a09e61ada411ef34feaa01a` |
| `binnt64/wcc386.exe` | `593d8963a93e544fa60b45b4f2138e5cdb17fc0039c2024cfee0fc0f5894c9d9` |
| `binnt64/wccd386.dll` | `df25bd91f5ed763ce3b8ffb6621db087056546af0000f8d3b18d957deb40303e` |
| `binnt64/wlink.exe` | `6a369145ad66069691dd01a7fae45e44223d030fbf8597cbc7d22dde9f7bf50d` |
| `binnt64/wlinkd.dll` | `6cb1d7fb7ee85ba0a65416c6c68295be35bc3098ba3b6d56d8481d3d1a6e547f` |
| Open Watcom public license | `b5e6676779126951c3bf84547b577ec7370b073791ca6072aa5568c62a2d7aef` |
| NASM BSD-2-Clause license | `7436a7c46b6e4d969b41e1ce387885ae4ced25710662189ff2983665253729ac` |

The pinned compiler is Open Watcom 2.0 beta, November 1 2026 07:00:40 (64-bit),
from the `2026-11-01-Build` release at commit
`7fc05beace33da698a26e252e02c639c6e470620`. It targets Windows x86.
[NASM source archive](https://www.nasm.us/pub/nasm/releasebuilds/3.02/nasm-3.02.tar.xz)
[Open Watcom release](https://github.com/open-watcom/open-watcom-v2/releases/tag/2026-11-01-Build)
[Corresponding Open Watcom source](https://github.com/open-watcom/open-watcom-v2/tree/7fc05beace33da698a26e252e02c639c6e470620)

Download the two pinned archives into `work/word-prefix-backend/`, retaining
the filenames shown above. With PowerShell 7, Git, tar and Python 3.11 or later,
run from the repository root:

```powershell
New-Item -ItemType Directory -Force work/legacy-nasm-build | Out-Null
Copy-Item tools/legacy-nasm-build/* work/legacy-nasm-build/
python -B work/legacy-nasm-build/prepare-watcom.py
pwsh -NoProfile -File work/legacy-nasm-build/build-watcom.ps1
python -B work/legacy-nasm-build/verify.py
```

The scripts verify both archive hashes, extract only into the work directory,
apply the source patch, compile NASM's published Windows source list and run
11 symbolic fixtures. The script creates a compatibility header including Watcom's `windows.h`
for `MultiByteToWideChar`. The Windows PE header and version string contain
build timestamps, so the hash above pins the distributed replay artifact;
rebuild verification compares the encoding fixtures rather than claiming
byte-identical tool executables.

## Prefix controls

| Source, 32-bit mode | Stock | Patched |
| --- | --- | --- |
| `mov word [gs:eax], 0x1234` | `6566c7003412` | `6665c7003412` |
| `mov word [gs:eax+0x12], 5` | `6566c740120500` | `6665c740120500` |
| `repne stosw` | `66f2ab` | `66f2ab` |
| `repne` then `stosw` on the next line | `f266ab` | `f266ab` |

The source keeps standalone `repne` prefixes adjacent to word stores to retain
the original repeat/operand-size order. The fixture also checks no-segment and
single-prefix controls, FS plus address-size, and unchanged 16/64-bit cases.
The production regression calls the backend through `build_powerslave.assemble`
using a temporary symbolic source with no game reference input.
