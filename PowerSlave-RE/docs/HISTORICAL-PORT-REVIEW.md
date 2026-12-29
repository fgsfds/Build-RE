# Historical binaries and source-port review

Review date: 2026-11-26. Assembly baseline: `8a7231aa21b97c0d036b860a6a0216af5c4d5792`.

This review adds **zero accepted restoration bytes**. It checks older binaries,
complete selected source trees, and relevant source history for evidence about
the remaining fields and retained data. No target bytes were copied into source,
and no third-party game code was executed.

## Historical DOS builds

All eight local executables were freshly verified by size, CRC32 and SHA-256
against the existing inventory. The five historical builds supplement the three
restoration targets; their values do not automatically establish retail declarations.

| Build | Bytes | CRC32 | SHA-256 |
| --- | ---: | --- | --- |
| Beta 0.90 | 774614 | 934A9E23 | `bf0bdf29cf45c7c7f03342470c29c6a0a878e30edecacda8723cbc372b9d18da` |
| Demo 1996-01-05 | 839528 | 97FDB8F3 | `44c76f522456b7eae988b2efe5d502af0bdc4f21c5bf467969c344d6a3c09851` |
| Demo 1996-08-22 | 804358 | 13440E63 | `0fcf4fb0d8c15896a00d920811c05aa4934e0a98a62277f70c5155f9ac38ba25` |
| Demo 1996-12-12 | 784019 | 1BA4FF0B | `9ad34c278dfd777dfd80d388e67e39dc640163637d9695a51e4da056871fe728` |
| Exhumed demo 1997-04-11 | 790810 | F63DEA9C | `2ddf686f920738099994d675422f98a589da2e1fbcd2729ce371b60aabdb0143` |
| US retail | 818966 | BEBF9963 | `208a361e339369cc04a57e8c1a0358a688e797231a2be06fba7fb94d526ef718` |
| EU retail | 825341 | 08B4E9A2 | `83ed7fb7a440e5364409516c9ff1798e29e00aa438a9de0348e1277c73e6691a` |
| September modified | 812009 | D5E90245 | `1d4cd21ac8b37f6208584ff01d455cf75295268d962f2e1872c1a00ebbee7ac2` |

Demand-information availability was rechecked for fourteen modules owning relevant
gaps. The beta has type information in `ruins.c` and `input.c`; the January demo
also has it in `paul.c`. The later six files have no type blocks in these watched
modules. A named global without a local/type record supplies an address, not a
declaration or width. Earlier type and consumer investigations remain applicable:
the old twenty-short pre-scene declaration does not prove the retail final word,
and no earlier typed declaration was found for `ScorpSprite` or `bSyncNet`.

The public demo list was checked against the existing versions. The May and
September 1996 prototypes in the
[Saturn prototype inventory](https://hiddenpalace.org/Project_Deluge_-_Sega_Saturn_%28List%29)
belong to another engine/platform. This search did not locate an additional
verified DOS alpha; it does not establish that none survives privately.

## Pinned source scope

The first pass covered 1,107 game/common-engine source files across seven
snapshots. A second pass expanded NBlood to all selected source/text files and
added four repositories. Together the passes contain **2,988 distinct files in
eleven repositories**, after removing the overlapping 132-file NBlood game set.
Every selected file was checked against its Git tree blob SHA-1 before scanning.
Archives were read as data without running their contents.

| Repository | Commit | Files in final scope |
| --- | --- | ---: |
| [NBlood / PCExhumed](https://github.com/NBlood/NBlood/tree/6f382f31050dcfe5b8337f70a1c4095468e0034b) | `6f382f31050dcfe5b8337f70a1c4095468e0034b` | 1419 |
| [PowerslaveGDX](https://gitlab.com/m210/PowerslaveGDX/-/tree/d5e16962a40b312586c02e1bdfde2922bd24f0f4) | `d5e16962a40b312586c02e1bdfde2922bd24f0f4` | 143 |
| [BuildGDX common engine](https://gitlab.com/m210/BuildGDX/-/tree/f196295065b80995931d5bce4e02de1024b7dcb5) | `f196295065b80995931d5bce4e02de1024b7dcb5` | 369 |
| [NuBuildGDX Powerslave](https://github.com/atsb/NuBuildGDX/tree/5cbf4d17e41cf0887885925b64259b2fc0592968) | `5cbf4d17e41cf0887885925b64259b2fc0592968` | 129 |
| [Raze Exhumed](https://github.com/ZDoom/Raze/tree/fa99ac62924d5b2cbb67f46b932bd6acf8952b63) | `fa99ac62924d5b2cbb67f46b932bd6acf8952b63` | 65 |
| [PCExhumed Amiga](https://github.com/BSzili/PCExhumed-Amiga/tree/d0017c2bcd248b2afdbfa4abbfc900da2178a982) | `d0017c2bcd248b2afdbfa4abbfc900da2178a982` | 136 |
| [vitaExhumed](https://github.com/Rinnegatamante/vitaExhumed/tree/82e628c739fa2caf36b62847ebe42de362c68d9a) | `82e628c739fa2caf36b62847ebe42de362c68d9a` | 133 |
| [JFMACT](https://github.com/jonof/jfmact/tree/731c0cc4aabd3cc0f510c9322825f1b61b2e47b3) | `731c0cc4aabd3cc0f510c9322825f1b61b2e47b3` | 20 |
| [JFBuild](https://github.com/jonof/jfbuild/tree/2847112eab9fd20606f5dd9f168c89a40e46df46) | `2847112eab9fd20606f5dd9f168c89a40e46df46` | 127 |
| [Blood alpha source](https://github.com/videogamepreservation/blood/tree/c11a67fbd5d10604c89a8ec3b1b206ac64779105) | `c11a67fbd5d10604c89a8ec3b1b206ac64779105` | 129 |
| [SlaveDriver Saturn source](https://github.com/Lobotomy-Software/SlaveDriver-Engine/tree/a8986591557b6e680550d3c23970284d3b38ff8f) | `a8986591557b6e680550d3c23970284d3b38ff8f` | 318 |

The game-only scopes include C/C++/headers, Java or ZScript as appropriate.
The expanded scopes select `.c`, `.cpp`, `.cc`, `.h`, `.hpp`, `.asm`, `.inc`,
`.java`, `.txt`, `.md` and `.mak`. File counts describe these precise scopes,
not every file in each repository. The
[official PCExhumed page](https://pcex.retrohost.net/) identifies the DOS port;
the [SlaveDriver README](https://github.com/Lobotomy-Software/SlaveDriver-Engine/blob/a8986591557b6e680550d3c23970284d3b38ff8f/README.md)
identifies the Saturn engine. These are separate lineages.

## Build version comparison

A separate check used [gamesrc-ver-recreation/build at 88ffca1b](https://github.com/gamesrc-ver-recreation/build/tree/88ffca1bdb8d93c731f6d02e62ae5119393bc73b).
Its [target list](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/README.md)
covers other games and editors. The revision labels identify the snapshots
compared here. They do not establish PowerSlave's engine date.

For each release, pair same-named functions in the engine debug records
and the upstream OMF symbol table. Compare the extent up to the next
symbol or the end of CODE. For equal lengths, set aside only the bytes
occupied by the upstream OMF fixups. All three releases give the same counts.

| Upstream ENGINE.OBJ | Equal length | Equal bytes outside fixups |
| --- | ---: | ---: |
| 19960320 | 23 | 18 |
| 19961006 | 15 | 12 |
| 19961012 | 15 | 12 |

The March snapshot shares 109 names with PowerSlave. It has 126,145
CODE bytes against PowerSlave's 105,565. Only a [fresh compile from C](C-RESTORATION-PROGRESS.md#timing-square-root-and-mode-x)
with a full byte, symbol and relocation check earns credit. No upstream
object enters the build. The [cache module](C-RESTORATION-PROGRESS.md#cache-and-group-files)
already matches in full.

The [overhead map](C-RESTORATION-PROGRESS.md#overhead-map) adapts the wall
visibility tests from [Build GAME.C](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/GAME.C#L5647)
and the player arrow and height shading from [PCExhumed map.cpp](https://github.com/NBlood/NBlood/blob/6f382f31050dcfe5b8337f70a1c4095468e0034b/source/exhumed/src/map.cpp#L120).
The DOS versions use separate [mulscale](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/PRAGMAS.H#L16)
products, ascending sectors and different sprite lists. See
[BUILDLIC.TXT](../BUILDLIC.TXT) and [GPL-2.0.TXT](../GPL-2.0.TXT).

## LameDuke

[LameDuke's Build reconstruction](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/STATUS.md#L9)
reports 103 C functions over 80,995 CODE bytes. Comparing its
[final engine manifest](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/config/units.json)
with the PowerSlave debug publics, ignoring case and outside underscores,
gives 89 common names. Its [earlier engine log](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/units/engine.md)
predates the last five registrations. Names alone say little about ABI.
The [1994 sprite](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/BUILD.H#L108)
occupies 38 bytes, compared with 43 here. Both sectors occupy 37.
Its [compiler measurements](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/TOOLCHAIN.md#L6)
support the same engine switches, but the compiler is Watcom 9.5 GA.
PowerSlave still uses the measured 10.0 GA profile.

The [vertical column](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L2405)
retains the shifted texture coordinate, signed remainder, shade limits
and six-register rasterizer calls. PowerSlave clips to the window,
uses an x87-assisted table reciprocal and takes the destination from
the scan-line table. Declaring the two short bounds after the long
temporaries reduced the candidate from 559 to 549 bytes and matched
all three releases. See the [column checks](C-RESTORATION-PROGRESS.md#masked-wall-columns)
and [Build license](../licenses/BUILDLIC.TXT).

The [plane loop](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L2016)
and [tile marker](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L277)
combine with the paired columns in the
[March scan](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/ENGINE.C#L2964).
PowerSlave falls back to opaque walls when the translucency table is
absent. It also loads missing tiles and calls the timer after scanning.
Declaring the marker argument as a short selects the original word
load and sign extension. A long gives the right length but changes that
instruction pair.

The [tile font](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L3281)
retains its eight-pixel glyphs, 64-pixel column stride and transparent
color. PowerSlave selects linear or planar addressing from the page
count and uses a scan-line table. A single expression for the glyph
address gave the correct size but six different register bytes in
the earlier planar setup. Promoting the glyph to a long and adding its
row offset separately matched all 701 bytes in each release.

[Lot7P's adaptation of LameDuke movement](https://github.com/fgsfds/Lot7P-RE/blob/0278ac41c727dfc23246ac086f2158653593999f/src/c/clip_move.c)
retains three traces, a corner check and the first hit. Its projection uses
a square-root table and two seven-bit shifts. PowerSlave's `clipmove`
instead divides by the squared length and slides with 20 fractional bits.
The four-argument `raytrace` updates a proposed endpoint. The
[matching movement code](C-RESTORATION-PROGRESS.md#sliding-movement-and-view-calculations)
keeps the three-trace limit and the original flat-height fallback.

[VGA timing](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L7408)
and [ART indexing](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L2804)
carry over with changes to port calls, archive reads and cache sizing.
The [VESA routine](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L7337)
uses the same 16-paragraph mode buffer. The
[old mode selector](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L2259)
only requests VESA 101h. PowerSlave tests six dimension pairs and
clears through `clearallviews`. The [four matches](C-RESTORATION-PROGRESS.md#art-indexing-and-display-modes)
cover 2,222 bytes in each release, including 28 bytes of inline assembly.

The [December 1994 rasterizer](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/A.ASM)
shares 17 of PowerSlave's 25 public names. The placement of its four
`EXTRN` declarations matters in TASM 3.1 with `/m2 /ml`. Outside a USE32
segment, 39 references are only 16 bits wide. Declaring the globals in
the code segment makes them 32 bits wide but uses a code frame. That
3,547-byte trial also emits CS overrides on data accesses. Giving the
externals their own USE32 data segment and marking the accesses with
`ds:` produced 3,508 bytes and 247 dword fixups.

The second comparison matches eight full spans outside the operands.
Check each fixup against the referenced public and its instruction field,
including data symbols. Four spans agree across all three releases.

| Routine | Bytes including padding | Distinct fixup sites |
| --- | ---: | ---: |
| `mvlineasm1` | 57 | 2 |
| `tvlineasm1` | 67 | 2 |
| `vlineasm4` | 308 | 18 |
| `mvlineasm4` | 839 | 21 |

The 1,271 bytes include 128 bytes between masked store paths. All seven
writes in `setpalookupaddress`, four of six in each horizontal shift setup
and nine of thirteen references in `thline` still select different targets.
The [native PowerSlave build](../experiments/conventional/README.md#build-rasterizer)
uses the project's own assembly throughout.

[Deer's later rasterizer](https://github.com/fgsfds/Deer-RE/blob/74c20855eea094432d4840cee5d59e46a960ae22/src/build/a.asm)
shares 24 names. Its 6,995-byte object has four matching prefixes after
excluding operands. Each has at least one different target. Retain the
original rasterizer as assembly. Compare both the target label and
the instruction field it modifies before sharing a helper.

Three techniques transfer to the remaining work.

- **Shared returns.** Compare the branch target and the containing
  routine before changing source. The [sprite-list example](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/units/engine.md#L32)
  points to a different owner in this build. See the [measured ranges](C-RESTORATION-ATTEMPTS.md#build-returns).
  A matching destination alone earns no credit.
- **Switch tables.** The [table check](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/tools/match.py#L78)
  looks for a run of pointers before the following public and checks
  ownership against the original. Check all the loader targets and the
  dispatch instruction before assigning trailing bytes to a function.
  The [PowerSlave verifier](../tools/c_restoration.py) applies this to
  September's [serial module](C-RESTORATION-PROGRESS.md#serial-communications).
  The jump operand is 39 bytes into `SendSerialMove`. It names a table
  aligned within the OMF contribution, even though its final address
  is unaligned. All four entries point into that same function.
  Separating them requires a declared table, minimal alignment, a complete
  preceding return, the authenticated loader entries and a unique
  CS-relative indexed jump in the next function. The comparison still
  checks every instruction and fixup in the preceding body.
  The [block comparison](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/tools/blockdiff.py)
  is useful for locating divergence. Neither comparison replaces the
  full byte and fixup checks.
- **Uninitialized data.** The [audio investigation](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/units/audfix.md#L10)
  led to a successful Watcom 10.0 GA calibration. Use the
  [folded identifier calculation](https://github.com/open-watcom/open-watcom-v2/blob/76d41b61c3d4cc3186dcd25f1fdf86b86e5ef18e/bld/cc/c/cscan.c#L158)
  modulo 241, starting at slot 20 in a bare file. Sort by the
  [size classes](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/BSS_LAYOUT.md#L9),
  then by descending 25-slot page, ascending bucket and descending
  slot. Count declarations of external symbols even when they allocate
  no space. The 9.5 page width and bucket calculation differ.

With both the engine and game flags, this rule predicted every public
offset in two synthetic byte-array contributions, 165 arrays in 7,485
bytes and 144 arrays in 6,928 bytes with 25 interleaved externs.
The prediction helps order declarations. Keep the original debug and
OMF layout checks as the authority for real modules.

The [six converted modules](WATCOM-IDIOMS.md#keeping-public-bss-variables-in-order)
now use the default Watcom BSS for 300,537 bytes in each retail release
and 288,537 in September. The difference is the flash pool. These bytes
are zero-filled at load time and earn no instruction credit.

The wall test also exposed a Watcom 10.0 GA array declaration hazard.
Two four-element short arrays and two four-element long arrays occupy
48 bytes. A later unsized `extern` declaration for each reduced this to
12 bytes under both `/or` and `/ox`. Putting the declarations first or
repeating the explicit bounds restored 48 bytes. Check the contribution
extent before trying alternate symbol orderings.

## TekWar and Witchaven

[willtate/tekwar](https://github.com/willtate/tekwar/tree/6fc2e2b6832dba70a2688254aa7608336182915f/SRC)
and [willtate/whaven](https://github.com/willtate/whaven/tree/a2f1c658733d8f0e650bd7f2feed52a06cb5afa5/SRC)
mirror [Les Bird's Capstone releases](https://lesbird.github.io/capstone/index.html).
Use `TEKGAME.C` and `GAME.C` for the 14 common Watcom pragmas and their
callers. Both releases carry identical `BUILD.H`, `ENGINE.OBJ`,
`CACHE1D.OBJ` and `A.OBJ` files. They supply compiled engine routines
alongside game source. Check the two `MULTI.OBJ` revisions separately.

The [three-release comparison](../tools/capstone_build.json) finds 73
ranges covering 18,220 bytes and 701 ordered fields in each image.
The shared `ENGINE.OBJ` contributes 46 ranges (14,579 bytes), `CACHE1D.OBJ`
four (280 bytes) and `A.OBJ` 23 (3,361 bytes). This is a closer reference
for the DOS renderer than the 1996 editor objects above. Compare
[wall ordering and clipping](../src/c/engine.c) and the writable
[rasterizer](../src/a.s) first.

Use the packed 37-byte sector, 32-byte wall and 43-byte sprite in
[build95.h](../src/c/build95.h). In the shared header `nextsector` comes
before `nextwall`. The two 80-byte sprite list changes each have two
possible placements. The `_sprite` addends +33 and +35 select the sector
and status fields. Require the same sprite base as `setsprite_` and
the corresponding deletion and insertion callees from the wrappers.
For the US image this selects 0x4da93 for sector and 0x4dae3 for status.
The EU and September bindings are checked independently.

The [source comparison](../tools/check_capstone_build.py) resolves all
73 entries against Watcom symbols for each release. It checks 471 named
operands, including 125 module-local references. The private `_cachesize`
in `cache1d.c` has a different address from its namesake in `engine.c`.
The other 230 operands refer to segments. The 593 absolute operands
require 594 loader records because one crosses a page. The 108 relative
operands need no LE records.

The shared `A.OBJ` matches the first 3,361 bytes of [a.s](../src/a.s)
after accounting for every operand. The assembler keeps displacements
in FIXUPP records where WCC uses LEDATA. The later module adds
`setupslopevlin_` and `slopevlin_` in the remaining 96 bytes. The
earlier comparison stops at that boundary.

## Findings at the remaining gaps

| Candidate | Evidence checked | Result |
| --- | --- | --- |
| Final pre-scene word | Current declarations and indexing in PCExhumed/Amiga and GDX; original January type | PCExhumed's 20 entries include a dummy level-zero entry. GDX's corresponding zero-based table has 19. This does not establish a twentieth zero-based DOS word. |
| Retained title suffix | `skullDurations` / `loc_10010` declarations, complete suffix search and GDX history | Published title initializers have 13 entries. No seven-word retained suffix initializer was found. Raze also changes the final duration, demonstrating port-specific behavior. |
| `ScorpSprite` | Whole selected corpora, GDX Scorp/Globals history, historical debug availability | No declaration found. Neighbor spacing alone cannot establish the missing field. |
| `bSyncNet` | Whole selected corpora, GDX Globals/Input/Network history, historical debug availability | Occurs in PCExhumed-family commented original-symbol inventories, without a declaration. No new width/default evidence. |
| Retained network formats | `NET_SYNC`, `Syncing...`, `Weird net packet`, `Attempting to Locate` searches | No matching diagnostic text in the selected corpora/history. Existing August binary copies retain the previously documented consumer ABI mismatch. |
| Keyboard/utility tails | JFMACT keyboard, control, script and utility implementations; JFBuild; broader NBlood | JFMACT keyboard explicitly describes replacement glue written without the original MACT source. Ported utility/script implementations do not establish target object endings or compiler-buffer residue. |
| Alternate engine / alpha source | Blood alpha and released Saturn engine source | No searched missing-symbol/diagnostic/title-suffix hits. These sources do not establish DOS PowerSlave declarations or Watcom allocation chronology. |

Searches also covered `MonoOut`, scene-table names, socket constants and pause
sequence names in the initial seven corpora. Commented `MonoOut` diagnostics
are not evidence for the excluded network fields. Literal/symbol searches are
bounded: they cannot rule out renamed or transformed equivalents. Hits were
reviewed for declarations, indexing and consumer roles before drawing the
conclusions above; an absent text match is not a global proof of absence.

## GDX history

The official repository was cloned as a bare history checkout after its file API
was rate-limited. `git log --follow` was run separately for these paths up to
`d5e16962a40b312586c02e1bdfde2922bd24f0f4`. Each historical file was read with
`git show`, and its bytes independently checked against the Git blob identifier.

| Path below `core/src/ru/m210projects/Powerslave/` | Revisions |
| --- | ---: |
| `Cinema.java` | 7 |
| `Enemies/Scorp.java` | 14 |
| `Factory/PSInput.java` | 24 |
| `Factory/PSNetwork.java` | 3 |
| `Globals.java` | 53 |
| `Screens/LogoScreen2.java` | 8 |

This is 109 file revisions, comprising 108 distinct blobs. Every parsed historical
pre-scene initializer has 19 entries; every parsed historical title initializer
has 13. No searched missing symbol, network diagnostic or full title suffix was
found in these revisions. This is the complete followed history of these six
paths at the pinned ref, not an exhaustive search of every repository's history.

## Reproduction evidence and unchanged acceptance

Ignored local evidence is under `work/port-review/`: pinned archive reports,
Git tree manifests, decoded source corpora preserving original encodings,
`github-source-scan.json`, `gitlab-source-scan.json`, `extended-source-scan.json`,
`port-array-declarations.json`, `historical-build-matrix.json`, and
`gdx-local-history-review.json`. The accompanying scripts define the selections
and patterns. The partial API history report is superseded by the complete local
Git history report. No third-party source was added to production.

Production source and tooling are unchanged, so this documentation-only review
does not rerun the assembly gate or claim a fresh executable build. The accepted
baseline remains 818,693 / 818,966 (99.9667%) US, 825,070 / 825,341 (99.9672%) EU,
and 811,549 / 812,009 (99.9434%) September source/generated whole-file bytes.
Unproved extents remain 273 / 271 / 460 bytes; the diagnostic independent images
still differ at 77 / 77 / 261 byte positions. Unproved zero placeholders do not
earn source credit. No independent complete-file hash matches, and no C rewrite
has begun.
