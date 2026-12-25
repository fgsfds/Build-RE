# Deer-RE

Reconstruction of Redneck Deer Huntin’ 1.06 for DOS.

AI assisted with the restoration. The original game and engine are the work of their credited authors.

## Restoration

**100% binary match.** The rebuilt DOS executable matches all 833,363 bytes
of the original, including 25,058 LE relocation records at 25,035 distinct
sites. Matching C restoration continues on `c-rewrite`.

<!-- code-attribution:start -->
![Deer-RE source restoration and Build object coverage](docs/restoration-progress.svg)

<details>
<summary>CODE attribution and precompiled libraries</summary>

**C generated at least 166,153 instruction bytes (32.331%).**
Verified inline assembly accounts for 3,868 bytes (0.753%).
Assembly sources cover up to 6,719 bytes (1.307%).

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 166,153 | 32.331% |
| Guarded replacements | 57,035 | 11.098% |
| Verified inline ASM | 3,868 | 0.753% |
| Assembly source | 6,719 | 1.307% |
| Unclassified mixed code | 56 | 0.011% |
| Precompiled code | 280,089 | 54.501% |
| **Total** | **513,920** | **100%** |

The conservative upper bound on all remaining assembly is **67.669%**.
It includes 57,035 bytes of guarded replacements, 56 unclassified
mixed bytes and 280,089 bytes of precompiled code. Of the latter,
98,219 come from Build objects and 181,870 from libraries.
Some spans contain embedded data or alignment. The total excludes 2,229
declared data bytes and separate alignment ranges.

Within the 233,831 local bytes alone, the assembly upper bound is
28.943%. The chart's lower panel counts each Build
object's replaced bytes once, including replacements that still contain
assembly. See the [measurement rules](docs/EXACT-BUILD.md#assembly-attribution).

</details>

<details>
<summary>How to read the Build object percentages</summary>

Each row uses the size of that object's original CODE section. Local
sources include hand-written assembly, guarded instructions and inline assembly. The last
column counts only bytes verified as compiler-generated C.

| Module | Purpose | Local bytes / original bytes | Verified C |
| --- | --- | ---: | ---: |
| CACHE1D.OBJ | Asset cache, group files and compression | 5,754 / 5,754 (100.000%) | 1,899 (33.003%) |
| ENGINE.OBJ | Rendering, geometry, collision and video | 29,107 / 127,326 (22.860%) | 6,974 (5.477%) |
| A.OBJ | Hand-written x86 drawing routines | 6,995 / 6,995 (100.000%) | 1,567 (22.402%) |

The [Rides Again link script](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFIL2.LNK#L52-L55)
links the existing Build objects. Deer assembles the entire
[rasterizer](src/enginera/raster.asm) and checks it against A.OBJ.
The existing C replacements take priority, leaving
4,189 bytes of rasterizer assembly and padding.
CACHE1D still supplies initialized data. The original Redneck Rampage
[links BUILD.LIB](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFILE.LNK#L13).

</details>
<!-- code-attribution:end -->

The optional [Watcom 11.0c build](docs/ENGINE11.md) replaces another
8,220 bytes of ENGINE.OBJ from source. This adds 7,186 compiler-generated
bytes and 1,034 inline assembly bytes to the bundled build shown above.

## Project goals

Recover readable C while preserving original hand-written assembly. Replace
precompiled code only when the source and its bindings can be verified.
Develop a [conventional Watcom build](docs/RESTORATION-WORKFLOW.md#historical-linking)
alongside the exact build. The current Python linker places the objects and
generates the LE loader. The original executable is used only for verification.

## Build and documentation

- [Build and verify](docs/EXACT-BUILD.md)
- [Restoration status](docs/C-RESTORATION-PROGRESS.md) and [compiler attempts](docs/C-REWRITE-ATTEMPTS.md)
- [Executable reconstruction](docs/RDH.md) and [restoration workflow](docs/RESTORATION-WORKFLOW.md)
- [Binary dependencies](docs/EXACT-BUILD.md#binary-dependencies) and [pinned inputs](tools/inputs.sha256)

Running the game requires the original game assets. See [BUILDLIC.TXT](BUILDLIC.TXT),
[GPL-2.0](GPL-2.0.TXT), the [NASM license](tools/inputs/nasm/LICENSE) and
the [DOSBox license](tools/inputs/dosbox/COPYING.txt).
