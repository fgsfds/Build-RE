# Deer-RE

Reconstruction of Redneck Deer Huntin’ 1.06 for DOS.

AI assisted with the restoration. The original game and engine are the work of their credited authors.

## Restoration

**100% binary match.** The rebuilt DOS executable matches all 833,363 bytes
of the original, including 25,058 LE relocation records at 25,035 distinct
sites. Matching C restoration continues on `c-rewrite`.

<!-- code-attribution:start -->
The [Watcom 11.0 source build](docs/BUILD110.md) compiles all of
[ENGINE.C](src/build/engine.c) and [CACHE1D.C](src/build/cache1d.c).
The [rasterizer](src/enginera/raster.asm) builds from assembly with C
replacements. The [audio build](docs/CONVENTIONAL.md) adds 21 C modules
and three assembly modules from the Apogee Sound System. The full profile
also restores [all 12 MACT modules](src/mact/README.md) with Watcom 10.0 GA and 10.5.
All builds compile
[79 Watcom runtime code members](src/runtime/README.md) and
the [standard stream table](src/runtime/iob.c) from source.

![Deer-RE source restoration, WMAKE and WLINK coverage](docs/restoration-progress.svg)

<details>
<summary>How the WMAKE and WLINK trials were counted</summary>

WMAKE built **250,088 bytes (48.663%)** in 229 source units.
WLINK placed **257,083 bytes (50.024%)** in an isolated DOS/4G image.
The extra 6,995 bytes are the rasterizer, assembled separately by NASM.

The linker map and the emitted code and relocations were checked for the
engine, cache, rasterizer, 24 Apogee audio modules, 12 MACT modules,
79 Watcom runtime code members and
[112 Deer game units](docs/CONVENTIONAL.md#game-code).
The byte counts exclude 140 bytes of switch data.
Together the verified ranges
contain **12,105 of 24,141 unique LE sites (50.143%)** in
Deer's three code-bearing objects, including the five references in the
[joystick routine](src/mact/joystick.asm). Cross-page records count once per site.
WLINK places `fmemcpy` once. Only the first of Deer's two placements counts here.
The test caller and precompiled dependencies receive no credit.

The complete executable uses the same game, engine, cache, audio, MACT and
runtime objects with the Python linker. CI checks the [measured ranges](tools/data/wlink-trial.json)
against Deer's module sizes and original relocation order. The
[WLINK verifier](tools/conventional.py) checks each provider and relocation
when the historical compilers are available.

</details>

<details>
<summary>CODE attribution and precompiled libraries</summary>

**C generated at least 394,774 instruction bytes (76.816%).**
Source assembly covers up to **24,768 bytes (4.819%)**.
This includes 15,938 verified inline bytes (3.101%) and
8,830 bytes from assembly files (1.718%).

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 394,774 | 76.816% |
| Guarded replacements | 10,632 | 2.069% |
| Verified inline ASM | 15,938 | 3.101% |
| Assembly source | 8,830 | 1.718% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 83,746 | 16.296% |
| **Total** | **513,920** | **100%** |

The conservative upper bound on all remaining assembly is **23.184%**.
This includes 10,632 bytes of guarded replacements and 83,746
bytes from precompiled libraries whose source language is unclassified.
Some spans contain embedded data or alignment. The total excludes 2,229
declared data bytes and separate alignment ranges.

Within the 430,174 local bytes alone, the assembly upper bound is
8.229%. The separate WLINK trial does not change these counts.
See the [measurement rules](docs/EXACT-BUILD.md#assembly-attribution).

Source builds cover the three Build objects and all 22,292 bytes of MACT386.LIB
used by Deer. They also replace 68,007 bytes of AUDIO_WF.LIB and 7,861
bytes of CLIB3R.LIB. The table counts only CODE still supplied by binary dependencies.

| Remaining library code | Bytes | Share of CODE |
| --- | ---: | ---: |
| AUDIO_WF.LIB | 45,378 | 8.830% |
| CLIB3R.LIB | 21,212 | 4.127% |
| EMU387.LIB | 12,838 | 2.498% |
| MATH387R.LIB | 4,318 | 0.840% |
| **Total** | **83,746** | **16.296%** |

</details>

<details>
<summary>How to read the Build object percentages</summary>

Each row uses the size of that object's original CODE section. Local
sources include hand-written assembly, guarded instructions and inline assembly. The last
column counts only bytes verified as compiler-generated C.

| Module | Purpose | Local bytes / original bytes | Verified C |
| --- | --- | ---: | ---: |
| CACHE1D.OBJ | Asset cache, group files and compression | 5,754 / 5,754 (100.000%) | 5,498 (95.551%) |
| ENGINE.OBJ | Rendering, geometry, collision and video | 127,326 / 127,326 (100.000%) | 115,393 (90.628%) |
| A.OBJ | Hand-written x86 drawing routines | 6,995 / 6,995 (100.000%) | 1,567 (22.402%) |

The [Rides Again link script](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFIL2.LNK#L52-L55)
links the existing Build objects. Deer assembles the entire
[rasterizer](src/enginera/raster.asm) and checks it against A.OBJ.
The existing C replacements take priority, leaving
4,189 bytes of rasterizer assembly and padding.
The full engine and cache objects supply their own initialized data.
The original Redneck Rampage
[links BUILD.LIB](https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/MAKEFILE.LNK#L13).

</details>

<details>
<summary>Bundled compiler and CI coverage</summary>

The [bundled build](docs/EXACT-BUILD.md) needs only this checkout.
It uses Watcom 10.5 replacements for parts of ENGINE and CACHE1D
and links the precompiled sound and MACT libraries.
Its assembly upper bound is **61.977%**.
Both builds reproduce the same executable.

| Category | Bytes | Share |
| --- | ---: | ---: |
| Compiler-generated C | 195,406 | 38.023% |
| Guarded replacements | 34,811 | 6.774% |
| Verified inline ASM | 4,725 | 0.919% |
| Assembly source | 6,714 | 1.306% |
| Unclassified mixed code | 0 | 0.000% |
| Precompiled code | 272,264 | 52.978% |
| **Total** | **513,920** | **100%** |

</details>
<!-- code-attribution:end -->

A local [Watcom 11.0 installation](docs/BUILD110.md) reproduces the full
engine and cache. The [11.0c build](docs/ENGINE11.md) supports a subset
when only that later compiler is available.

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
