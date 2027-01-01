# Shared source references

Use historical source for algorithms/types/compiler idioms, then verify EPB's complete bytes and relocations. Preserve donor notices and licenses. Source similarity alone grants no C credit.

## Build engine

[gamesrc-ver-recreation/build](https://github.com/gamesrc-ver-recreation/build/tree/88ffca1bdb8d93c731f6d02e62ae5119393bc73b)
reproduces three EPB C modules from different revisions. Use the per-module
`LIBVER_BUILDREV` below with Watcom 10.5, `/4r /s /or /bt=dos` and the original
headers. These are matching source profiles, not proven dates of EPB's build.

| Source | Revision | CODE bytes | OMF fixups | LE sites per release |
| --- | --- | ---: | ---: | ---: |
| `MMULTI.C` | `19960904` | 2,320 | 172 | 155 |
| `CACHE1D.C` | `19961207` | 5,518 | 367 | 292 |
| `ENGINE.C` | `19961112` | 119,771 | 6,367 | 5,788 |

All three match the complete loaded sections, public and local definitions,
externals, typed fixups and both releases' linked bytes and ordered LE records.
The [network](../src/build/mmulti.c) and [cache](../src/build/cache1d.c)
modules adapt those revisions and their `PRAGMAS.H` primitives under the
[Build license](../BUILDLIC.TXT).
Both releases replace the CODE in `mmulti.c-35ad545dcfd3.obj`. The similarly named
`MMULTI.OBJ-de0761db5789.obj` supplies only 17 bytes of initialized data.
The four leading bytes in network CODE are a delimiter initializer.
In CACHE1D, `initgroupfile` returns through the epilogue of `suckcache`.
Trace the shared return when checking instruction ranges. The engine match
remains a research result pending the C and inline audits.

### Local Build library

The [WMAKE stage](reconstruction.md#native-core-link) builds the three
members above without a Watcom header tree or reference objects. The
[engine trial](../experiments/conventional/engine/engine.c) selects the
November paths in `ENGINE.C`, `BUILD.H`, `PRAGMAS.H` and `VES2.H` from
the pinned gamesrc revision. Each adapted file retains Ken Silverman's
notice and the [Build license](../BUILDLIC.TXT) applies.

Keep both operands of Watcom's `:>` operator parenthesized in
[builddos.h](../experiments/conventional/engine/builddos.h). Otherwise
`VBE_callESDI` loses both selector fixups. Matching-decomp's 10.5 BSS
model placed the first 57 Build globals at phase 6 modulo 25. The
`outpw` declaration and two ABI checks before those globals restore
all 285 BSS offsets. This applies the [declaration-order approach](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/BSS_LAYOUT.md)
with the page size measured for 10.5.

The trial includes the 148 [arithmetic reviews](../tools/shared_engine_safety.py)
and a compiler intrinsic for the 15 word-port writes. In this revision
the mirror fill argument is `-1L`. Production keeps the pinned engine
object while the remaining arithmetic, capacity and caller contracts
are reviewed.

### Sector queue and geometry

Each of the six sector walks appends a nonnegative neighbor only after
checking for duplicates. A valid 1,024-sector map can require 1,024
words. The original BSS puts 512 words of `clipsectorlist` immediately
before 256 DWORDs of `colnext`. The latter now has a second view of
512 words. `queued_sector` computes the flat DOS byte address **before**
converting it to a pointer to a word in either object. This relies on
the verified Watcom memory model, alignment and BSS order. It preserves
the observed overwrite of palette links. Reinitialize the palette graph
before relying on the conditional color lookup proof after such a walk.

The separate clip-line and owner arrays hold 512 entries each. One
nearby blocking wall contributes five lines. With room boundaries outside
the search radius, 256 blocking face sprites contribute exactly 512.
The next sprite writes two lines over `hitwalls` and the start of
`permfifo`, and two owner words over `colhead`. The isolated CPU check
reproduces this limit in both releases. The C contract requires at most
512 lines and a trace count of 1 through 3. The engine does not enforce
either bound. The overflow case is a binary observation outside that
contract.

The local trial also makes low-32-bit arithmetic explicit in `hitscan`,
`neartag`, `pushmove`, `getzrange` and `clipmove`. Operands are converted
to unsigned long before potentially wrapping sums, products, differences,
negations and left shifts. Results use the verified Watcom signed conversion.
The remaining tile span and repeat products fit a signed long because
the tile dimensions are shorts and repeats are bytes. Angle indices
are masked or require the original 0 through 2047 angle range. The
assembly helpers retain their original divide faults and absolute value
of INT_MIN.

With Unicorn 2.1.4, the [geometry check](../tools/check_engine_geometry.py)
first qualifies the whole object and both placements. It then exercises
171 calls across 26 functions per release. Synthetic corridors cover every
word of the 1,024-sector walk, translated coordinates across the signed
boundary, truncated intersection fractions and the register and stack ABI.
Projection checks cover both clipping planes, sloped ceilings and floors,
wall ordering and one to nine columns of texture interpolation in both
directions. Keep the perspective denominator nonzero at each interpolation
anchor in `prepwall`. A zero denominator can leave a sample unset.

[PowerSlave-RE's board and tile checks](https://github.com/fgsfds/PowerSlave-RE/blob/6dd1289238a835f162b8b47dc07e61a8cf6dfac0/experiments/conventional/btest.c)
informed the in-memory fixtures. EPB uses version 7 maps with 40-byte
sectors, 32-byte walls and 44-byte sprites. Saving walks the status lists.
Loading rebuilds both lists and corrects the player's sector. The four
tile views share one backup of the clipping columns and restore the
screen pitch on each pop. The file and pitch callbacks are simulated.
Use a completed WMAKE stage or the unmarked object from the inline audit.

```text
python tools/check_engine_geometry.py work/core-a/engine.obj --dependencies work/analysis-deps
```

### Local inline inventory

The [engine audit](../tools/audit_build_inline.py) recompiles the local
trial and checks the clean object at both placements. Two diagnostic
passes then identify 1,008 expansions from 103 of the 200 active pragma
bodies. The alternative copy routine in the block comment emits nothing.
The 11,953 inline bytes break down as 1,935 in the engine, 8,593 in the
arithmetic and memory header and 1,425 in the video header.

The comparison pairs 33,175 instructions, including 29 branches widened
across the two diagnostics. It checks all labels, ordered fixups, targets
of the three drawvox switch tables and all other section contents. The
104 table bytes and two alignment bytes stay outside instruction counts.
These findings apply only to the local trial. The older independent
engine review below has its own source and partial attribution.

Use Capstone 5 and matching-decomp 2.5.255 with Python 3.12. The script
writes both the manifest and ordered ranges to a fresh directory under
`work/`. It checks the range digest. Never run marked objects.

```text
python tools/audit_build_inline.py --marker-script <plugin>/scripts/mark_watcom_aux.py
```

### Comparing the upstream sources

To recheck all three, place the pinned upstream files under
`work/build-source` with their original bytes. The script checks the Git
blob IDs, runs one hidden compiler batch, then compares each module with
its own EPB object. It writes `inputs.json` and `comparison.json` in a fresh
`work/shared-engine` subdirectory. The report itself earns no C credit.

```text
python tools/qualify_shared_engine.py --build-revisions --sources work/build-source --headers <Watcom-10.5-H-directory>
```

### Writable rasterizer

The [NASM source](../src/build/raster.asm) adapts
[A_MASM/A.ASM](https://github.com/gamesrc-ver-recreation/build/blob/88ffca1bdb8d93c731f6d02e62ae5119393bc73b/A_MASM/A.ASM)
with both the March 19 and April 19, 1996 paths enabled. The
[Deer port](https://github.com/fgsfds/Deer-RE/blob/7923e4acf54de6a0ea4d12aff8dae40e0c8fa4e8/src/enginera/raster.asm)
provides the NASM import conventions. EPB needs the earlier 44-entry interface
and a writable paragraph-aligned `CODE` segment. Setup functions modify the
loop operands by label. Changing operand widths can break those stores.

The `rr` macro selects the register-destination encoding of register pairs.
Five shortened forward jumps leave three bytes of padding each. Keep the
wait before `ffree` and the short carry branch inside `tvlineasm2_`.
Turbo Assembler 3.1 in its default single pass produced 5,957 bytes from the
same upstream revision. This trial does not establish the original assembler.

NASM resolves 45 local branches at assembly time. The remaining 402 symbolic
operands must match their original sites, symbols and addends. The
[binding check](../tools/build_raster.py) compares the full 6,037-byte
section and LE records at both placements. Inspect them with
`python tools/restore.py context raster --details`. The production link takes
the new OMF payload. The old library member supplies verification evidence.

### Independent engine reconstruction

[Redneck-Rampage-RE](https://github.com/NBlood/Redneck-Rampage-RE/tree/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/enginerr), revision `4109fb04260eaaddf9ccfcd5ef42bcd355b5f353`, is the main lead. Its published ENGINE.OBJ and EPB's `engine.c-2d2fe0814835.obj` share the complete 119,771-byte CODE, SHA-256 `ee5a1046f35c42d7982a2662f8f0d37de043960005ede39acf9280495acc638b`; whole objects differ. The donor makefile specifies `/4r /s /or`.

The accompanying source reproduces all five sections, 473 global/private definitions, 480 externals, 6,367 fixups, owned storage and both linked placements (5,788 LE sites each). The latest research profile has **148 scoped rewrites in 22 functions**, plus 15 compiler word-output sites. It remains **unregistered, with zero production C credit**. Arithmetic, memory, callers/initialization, public returns and complete emitted-assembly inventory are still integration gates.

The qualifier pins six upstream files via `SOURCE_BLOBS` in [qualify_shared_engine.py](../tools/qualify_shared_engine.py), retains untouched seeds and verifies every adapted source/header/tool input. Use original Watcom headers, supplied separately. A connector can transcode Latin-1 comments to UTF-8: reverse that only if the recovered original bytes reproduce the pinned Git blob SHA-1.

```text
python tools/qualify_shared_engine.py --sources work/shared-engine/upstream --headers <Watcom-10.5-H-directory> --defined-arithmetic --word-output-intrinsic --line-info --preprocess
python tools/audit_shared_engine.py --preprocessed <build>/engpp.obj --input-manifest <build>/inputs.json --line-object <build>/engine.obj --output <scratch-inventory.json>
python tools/review_engine_lookups.py --build <build> --output <scratch-lookup-review.json>
python tools/probe_visibility_capacity.py --dependencies work/analysis-deps --output <scratch-capacity.json>
```

Latest local profile: `work/shared-engine/compile-20261202T230654222520Z`. Scratch may be absent in another checkout; regenerate it. pycparser 3.12 and Unicorn 2.1.4 are optional research dependencies, not production dependencies. Never compile the parser's syntax-adapted analysis view. `/d1` line candidates are not authored boundaries; missing records/calls do not prove non-emission. `/d1+` changes CODE and is stopped.

| Evidence | Keep/use |
| --- | --- |
| [Review](SHARED-ENGINE-REVIEW.json) | Current profile, qualification, remaining gates and regeneration references. |
| [Sites](SHARED-ENGINE-SITES.json) | 53 manually identified spans /652 authored bytes in 14 functions; five additional zero-authored bodies. Still partial. |
| [Intrinsics](SHARED-ENGINE-INTRINSICS.json) | Fifteen `outpw` sites; 30 candidate authored bytes removed per release, no production credit. |
| [Lookups](SHARED-ENGINE-LOOKUPS.json) | All 4,096 root inputs, 4,352 initialized shifts and all 2^32 downstream lookup words locally bounded. API ordering remains open. |
| [Capacity](SHARED-ENGINE-CAPACITY.json) | Native cansee returns success for 513 sectors after index512 overwrites colnext[0] low16. Preserve this continuation; do not cap or enlarge the worklist. |
| [Colors](SHARED-ENGINE-COLORS.json) | Conditional 6-bit palette/query and unchanged-graph proof. The capacity witness can invalidate that graph condition. |

Integer/address conversion modules establish the pinned flat32 representation only, not bounds/effective-type exemptions. Preserve native IDIV faults, INT_MIN absolute-value behavior, possible nontermination and ordered aliases. See [stopped engine probes](C-RESTORATION-ATTEMPTS.md#engine).

## TekWar and Witchaven

[willtate/tekwar](https://github.com/willtate/tekwar/tree/6fc2e2b6832dba70a2688254aa7608336182915f/SRC)
and [willtate/whaven](https://github.com/willtate/whaven/tree/a2f1c658733d8f0e650bd7f2feed52a06cb5afa5/SRC)
mirror [Les Bird's Capstone releases](https://lesbird.github.io/capstone/index.html).
Use `TEKGAME.C` and `GAME.C` for the 14 common Watcom pragmas and their
callers. Both releases carry identical `BUILD.H`, `ENGINE.OBJ`,
`CACHE1D.OBJ` and `A.OBJ` files. They supply compiled engine routines
alongside game source. Check the two `MULTI.OBJ` revisions separately.

The [two-release comparison](../tools/data/capstone-build.json) locates
twelve ranges with 1,097 bytes and 19 ordered fields per image. Nine
`ENGINE.OBJ` entries cover 908 bytes. Start with the two box tests
(460 bytes), then animation offsets, sprite insertion and removal,
the previous wall, the mouse pair and 2D screen clearing. The older `A.OBJ` entry
`SPRITEVLINE_` matches the 28-byte tail of EPB's [masked column](../src/build/raster.asm)
at `MSPRITEVLINE_` (A.OBJ offset 2816). The two backward branches reach
the preceding masked loop. EPB's ordinary `SPRITEVLINE_` at offset 2700
uses different branch displacements. Exclude the four alignment bytes
after the masked return. The [object checks](../tools/tests/test_capstone_build.py)
also compare the preceding 32 bytes, including the test for color 255,
so the entire 60-byte loop agrees.

Witchaven's `MULTI.OBJ` corroborates the 89-byte table initializer and
72-byte reverse scan in [mmulti.c](../src/build/mmulti.c).
The store at `initcrc_+72` has addend −4. The load at `getcrc_+50`
has addend zero. Both resolve to one table in LE object 3, at offset
0x260a68 for retail and 0x2f2178 for the update. TekWar's network
revision gives no additional match. Keep the 1996 module controls above
for the surrounding code and storage.

## Watcom runtime

[Deer's CRT sources](https://github.com/fgsfds/Deer-RE/tree/7923e4acf54de6a0ea4d12aff8dae40e0c8fa4e8/src/runtime)
and [per-member flags](https://github.com/fgsfds/Deer-RE/blob/7923e4acf54de6a0ea4d12aff8dae40e0c8fa4e8/src/conventional/runtime.mak)
reproduce the 10.5 CLIB3R stream allocation, file opening, line input,
environment and token routines and the MATH387R decimal conversions.
Use the final `/5r` switch with `/ms /r /zp1`. The object member names
and flags live in the [registry](../tools/data/restoration-units.json).

Use the full 26-byte [BufferedStream](../src/runtime/crtfile.h) for table
arithmetic, allocation and initialization. Only the first 20 bytes belong
to the [Stream prefix](../src/runtime/crtstrm.h). The two linked `fgets`
call sites in SoundScape and GUS MIDI pass 81 and 80 respectively.
The historical routine requires a size of at least two.

The same donor supplies the formatted-input scanner, near heap, DOS file
and memory services, error mapping, string copy and case-insensitive
comparison. The copy loop reads the second byte only when the first is
nonzero. Its 28 authored bytes count as inline assembly. Put the forwarding functions
before their implementations to let Watcom fold the public aliases at
offset zero. Preserve the order in `nexpand.c`. Its first 56 bytes jump
past the manager to a shared continuation.

The [scanner](../src/runtime/scnf.c) uses the [reader state](../src/runtime/scanctx.h)
with width at offset 12 and flags at 16. Its string and float paths share
the tail at `0x419`. The 80-byte floating token buffer requires input
that fits with the terminator. At early EOF or zero width the native
integer reader checks a residual stack word. Neither sign changes the
zero accumulator or writes a result. Check both paths when changing it.

## Gravis UltraSound

The GF1 modules in [src/audio](../src/audio) adapt
[Deer-RE's Gravis reconstruction](https://github.com/fgsfds/Deer-RE/tree/7923e4acf54de6a0ea4d12aff8dae40e0c8fa4e8/src/audio).
Use [its module flags](https://github.com/fgsfds/Deer-RE/blob/7923e4acf54de6a0ea4d12aff8dae40e0c8fa4e8/src/conventional/audio.mak)
as a starting point with Watcom 10.5. Omit `/zq` so EPB can verify the diagnostic
summary. Check complete CODE, private definitions, storage and symbolic fixups
against EPB's `AUDIO_WF.LIB` members. Derive the final bindings for each EPB
release independently.

## Duke and AudioLib

- Additional MACT aids at Duke revision `69037cb710a2017f55da983754fc72e225789cc0`: [utilities](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/util_lib.c) and [Pentium timing](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/penttime/penttime.c). The [EPB utility](../src/game/mactutil.c), [fixed-math](../src/math/mactmath.c), [Pentium timing](../src/game/penttime.c) and [keyboard](../src/game/keyboard.c) adaptations are accepted. See [attempts](C-RESTORATION-ATTEMPTS.md) for remaining gates.
- [MACT vector counterpart](https://github.com/abedegno/duke3d-1.3d/blob/69037cb710a2017f55da983754fc72e225789cc0/src/mact/vector/vector-counterpart.c.txt), Git blob `3ee0423da1c94ebeedbeba8e3d0cd6ddeb223b2f`: modern GPL reconstruction, not historical VECTOR.C. Its documented optimization profile enabled ordinary C inlining for EPB; the accepted adaptation and ABI contracts are in [vector.c](../src/math/vector.c).
- [vanilla_duke3D](https://github.com/fabiensanglard/vanilla_duke3D/tree/05ba48edb2da5b3256736039b03a853e1ea0ceef), revision `05ba48edb2da5b3256736039b03a853e1ea0ceef`: eight compared Build bodies (including getangle, inside, updatesector, slope queries and sprite insertion/deletion) match Redneck after comment/whitespace removal. No EPB whole-file equivalence is implied.
- [Preserved Duke source](https://github.com/videogamepreservation/dukenukem3d/tree/ef609159bd352985a0c63734a11241d86c873fe5), revision `ef609159bd352985a0c63734a11241d86c873fe5`: MPU401.C and DPMI.C informed accepted modules. Exact donor identities, notices and GPL attribution live in [src/audio/SOURCE.md](../src/audio/SOURCE.md).
- [LameDuke AudioLib](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/AUDIOLIB.md) supplied the GPL baseline for LL_MAN, DMA and DEBUGIO. The [source pins and EPB changes](../src/audio/SOURCE.md) cover all three. Both Watcom 10.0a and 10.0b reproduced the three CODE sections with the AudioLib optimization profile and local declarations. The pinned 10.5 build reproduces them with explicit integer promotion in DEBUGIO. These results establish compatible configurations. The original compiler revision remains open.
- [Deer-RE AudioLib](https://github.com/fgsfds/Deer-RE/tree/e76de06fa3f7fe843dc22d96234d06680244b874/src/audio) uses an `AUDIO_WF.LIB` with SHA-256 `47d3f7d479eea7b68cc98a3d54fec35522f35f078b4a54b0ad86e00c06dc1a9a` containing all 67 EPB inputs from that archive. Its 1.1 profile is a better starting point for PITCH and SNDSRC. [Declaration ordering](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/BSS_LAYOUT.md) also matters on 10.5. Adding or removing one prototype before the SNDSRC globals changes the BSS order while preserving CODE. Verify the actual linked layout for each version.
- [Literal padding](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/CONST_RESIDUE.md) can vary even when all string offsets match. Compare the whole pool, its consumers and each referenced offset. The [link controls](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/LINK2_REPORT.md) also distinguish per-contribution alignment from global order and stack size. Recheck those properties with EPB's own OMF records before changing WLINK options.
- Same revision, `source/GAME.C` coords: blob `154460e100c45c464a88ba229bd80a1261070783`. Eleven rows, x=250 and multiplayer guard match EPB better than Redneck's seven-row version. `AM` means ammo_amount[GROW_WEAPON=11] in the donor, not aim_mode. Donor player stride911 differs from EPB1014; never import that layout wholesale. Short-color prototype trial emits777 versus713; current EPB caller ABI remains authoritative.
- [Duke 3D GAME.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/source/GAME.C)
  (GPL-2.0-or-later) supplied the starting point for
  [quotes.c](../src/game/quotes.c) and [netsync.c](../src/game/netsync.c).
  EPB uses four chat slots, a packed 1,014-byte player record and one
  transition screen. Keeping the three display routines together lets
  Watcom share their epilogue. The two network help messages have identical
  text at distinct addresses. Each release retains its own bindings.
  The same source also informed [session.c](../src/game/session.c) and
  [clouds.c](../src/game/clouds.c). EPB's exit path restores text mode
  with the same two-byte BIOS interrupt as CACHE1D. The text editor uses
  the keyboard queue and the upper-case helper. The intervening chat
  dispatcher still differs in register allocation and remains in NASM.
  [player.h](../src/game/player.h) shares the verified offsets for the
  angle, quote fields, mode and palette across these units.
  The Enhanced Duke 1.5 `GAME.C` (GPL-2.0-or-later, source SHA-256
  `0f0bc4a665173c784d3bca8ed8bde5f6c119868a47febcd63aaccaec35c1c9b1`)
  supplied the 13 functions from `cameratext` to `CenterRudder` in
  [effects.c](../src/game/effects.c). The camera passes the full flags
  expression. The five glass routines preserve Watcom's random draw
  order. The [Build sign](../src/game/actsign.h) and
  [absolute value](../src/game/actabs.h) helpers account for 28 assembly
  bytes in each image. Command setup installs the clock and five joystick
  callbacks through LE references. No direct call or LE reference to
  `vglass` was found in either image.
  The same Enhanced Duke source supplied `displayrest` in
  [frame.c](../src/game/frame.c). EPB draws the team strip between the
  weapon and panel calls. The panel Y coordinate stays in EDX across
  both earlier calls. Escape on a help screen calls `gameexit` with an
  empty string. The map interpolates player coordinates and angles with
  six [Build multiplies](../src/game/actmul.h), accounting for 36 bytes
  of inline assembly per release.
  The same source supplied the six functions from `updatesectorz`
  through `displayrooms` in [camera.c](../src/game/camera.c),
  [fof.c](../src/game/fof.c) and [rooms.c](../src/game/rooms.c).
  EPB keeps all three conditional `scale` calls in `drawbackground`
  while dropping the artwork. The palette changes before the first
  page flip and again after `palto` when no menu is active.
  The camera checks the original sector before validating its index.
  Stacked sectors use the first pair of matching 40/41 effectors,
  translate only the room coordinates, then rescan all 4,096 slots
  to restore the shifted planes. Player interpolation uses the EPB
  1,014-byte stride, including the old horizon offset at 552 and
  true ceiling at 608. The three extra fixed-point operations in
  [viewmath.h](../src/game/viewmath.h) and [roomdiv.h](../src/game/roomdiv.h)
  follow the same Build pragma conventions as the existing multiplies.
  All 35 retained helper sites count as 212 bytes of inline assembly
  per release.
  [create.c](../src/game/create.c) adapts `LocateTheLocator`, `EGS`
  and `wallswitchcheck` from the same Enhanced Duke source. Retail
  follows the status 7 list. The update scans the entire sprite array
  for the first palette-zero locator and adds a nearest-marker lookup
  for palettes 1 and 2. Its only caller passes -1 as the source.
  The lookup computes the flat address one record before the sprite
  array, narrows each distance to a signed word and compares the final
  minimum to 20,001 despite initializing it to 200,001. With no match,
  the unassigned local returns the low word of the incoming EDI on
  this Watcom build. That outcome is compiler-specific.
  Allocation retains the special size for tile 17 and the different
  player dimensions in each release. The script can replace tile 17's
  initial strength. The map bit uses the sector from the new sprite.
  [spawn.c](../src/game/spawn.c) adapts the complete `spawn` routine
  from the same Enhanced Duke source. The inherited names describe
  code paths. No art or game data is needed. EPB uses player tile 532.
  Tiles 570, 572, 826 and 828 join the actor path. Tiles 3744 and 3747
  join the pickups. Tiles 13, 569 and 571 take the default path.
  The water-drip test guards only status 10 with a nonnegative parent
  check. Its second test reads status 1 from the preceding sprite for
  a map spawn. The flat DOS address preserves that behavior.
  Moving sectors store each wall offset before checking the count.
  Status 15 receives effectors 40, 41, 43, 44 and 45. Tag 42 goes to
  status 3 even though `se40code` recognizes it.
  The sector-effector dispatch and two inline `klabs` calls account
  for 148 table bytes and 12 retained assembly bytes per release.
  [render.c](../src/game/render.c) adapts both passes of
  `animatesprites` from the same Enhanced Duke `GAME.C`. Lighting and
  marker rules precede interpolation, actor views and temporary copies.
  EPB applies the bright projectile branch to tiles 637 and 2605.
  The visibility flash still depends on the displayed tile being 1890.
  The update shares weapon icons across slots 1 and 2, 5 and 6, and
  7 and 8. Separate case assignments let Watcom reuse the same stores.
  An unlisted positive weapon retains the copied tile. The small icon
  uses slot 10 in retail and 13 in the update. Shadow copies alone
  reserve the last two sorted slots. Both types of copy have status 99.
- [gamedef.c](../src/game/gamedef.c) adapts five routines from the
  Enhanced Duke release of `GAMEDEF.C` under its retained GPL notice.
  `getincangle` preserves the half-turn tie. `ispecial` counts line feeds
  and `isaltok` uses the Watcom class table with an eight-bit index.
  `getglobalz` uses EPB player tile 532 and the projectile owner exception.
  `makeitfall` reads the gravity variable, tests speed before adding
  gravity and uses 256 units of clearance. The older sound-slot names
  `sprite_action_a` and `sprite_action_b` resolve to `makeitfall` and
  `getglobalz` respectively.
- [tokens.c](../src/game/tokens.c) and [parser.c](../src/game/parser.c)
  adapt the non-EDuke paths of the Enhanced Duke `GAMEDEF.C`
  (GPL-2.0-or-later, SHA-256
  `0448c4284b32915195dcf293fcf5593252dc99beedb3a9e43466fd816791f17e`).
  EPB supplies the token table, diagnostics, command numbers and settings.
  Both images scan 118 slots. Entry 113 contains five joined words and
  the final four pointers start at zero. `transword` compares the address
  of its temporary buffer to a separate `incfscore` literal. The comparison
  cannot succeed with these bindings. The restored parser preserves the
  original filename terminator in the level-name table, the extra write
  after a full quote and the signed interpretation of diagnostic lines.
- [condefs.c](../src/game/condefs.c) and [condefsu.c](../src/game/condefsu.c)
  select the retail and update variants of eight further `GAMEDEF.C`
  routines under the same Enhanced Duke GPL notice.
  [conload.h](../src/game/conload.h) preserves the original stream
  failure tests and the different warning and error key waits. Retail
  calls `gameexit` after formatting the internal script error. The
  update returns with the message in the buffer. Its `clearbuf` contract
  matches [mapcopy.h](../src/game/mapcopy.h) and it uses
  [mapclear.h](../src/game/mapclear.h) for the actor-type bytes.
  [aimove.h](../src/game/aimove.h) retains the signed angle tests,
  native movement flags, ray order and script branch tail calls. Retail
  uses the player and decoy steering code. The update checks two tile
  families, follows a sprite pointer for the second and clears the actor
  flag before the movement and shading tests. Keep the inactive branches
  in the update object. The numerical helpers follow the existing Build
  `klabs`, `ksgn` and `mulscale` register declarations.
- [execute.c](../src/game/execute.c) and [conparse.c](../src/game/conparse.c)
  adapt the same Enhanced Duke `GAMEDEF.C` under its GPL notice.
  Both releases skip four words of actor metadata, update animation,
  and treat kill flag 2 differently from flag 1. The retail interpreter
  dispatches opcodes 2 through 117 with separate inventory tables.
  EPB removed the original fall logic in retail and added the two
  100-point score increments. Opcode 115 leaves the cursor in place.
  These slots can be checked directly with synthetic words despite
  the joined spelling and empty keyword slots in the compiler.
  The update retains its distinct team and locator paths in assembly.
  The Build absolute value and sign helpers follow
  [actabs.h](../src/game/actabs.h) and [actsign.h](../src/game/actsign.h).
- [overhead.c](../src/game/overhead.c) adapts `palto` and `drawoverheadmap`
  from Duke 1.3D's GPL-2.0-or-later `src/game/menues.c` (Git blob
  `1425724abe3f3ca400f97361d6b6c0c37e571876`). The two bodies also
  match the Enhanced Duke `MENUES.C` after removing comments and
  whitespace. The [map helpers](../src/game/mapmath.h) follow that
  tree's Build `PRAGMAS.H` (SHA-256
  `f314037a6069fbb38fed91d0510fabe40b872bf6910fa88c0acb3719b84a1de8`).
  Its multiplies take the second operand in EDX. The retrace loop
  reads VGA status twice or more. These helpers and the existing
  `klabs` and `mulscale16` account for 501 assembly bytes per release.
  EPB uses tile 2567 for the laser and starts the player icon at 1400.
- [menutext.c](../src/game/menutext.c) adapts six Enhanced Duke 1.5
  `MENUES.C` routines under GPL-2.0-or-later, SHA-256
  `1dfa05b4c4a19ff7c13eb613f3f8c19e835dff7abbe9cea72d5f81b30cb12b48`.
  EPB starts the large letters at tile 1025 and the centered set at 1280.
  The second renderer uses 1326 for the colon in retail and 1327 in the
  update. It jumps to the first renderer's eleven-byte return. The slider
  uses the arrow and keypad states without the original sound calls.
  Ten saved names occupy 22 bytes each. Directory search and sorting
  share a separate 256-entry table with 17 bytes per row.
- [teammenu.c](../src/game/teammenu.c) adapts the player-angle display
  and saved-game header reader from the same GPL-2.0-or-later
  `MENUES.C`. Both EPB images use version 117, a 19-byte text field
  and tile 6141 for the 160-by-100 preview. The menu switch, file
  helper and team routines follow the EPB instructions and object 3
  strings. The [packed roster](../src/game/plyrteam.h) shared with premap
  holds 504 bytes. A purchase checks the balance before the nine-gun
  limit. The displayed gun names use a four-entry table in CODE.
  The two member adjustments use the source columns and cap at 100.
- [savegame.c](../src/game/savegame.c) adapts `loadplayer` and
  `saveplayer` from Enhanced Duke 1.5's GPL-2.0-or-later `MENUES.C`
  (SHA-256
  `1dfa05b4c4a19ff7c13eb613f3f8c19e835dff7abbe9cea72d5f81b30cb12b48`).
  The images agree on all 75 blocks in each direction. The 20,460-word
  script uses byte offsets. Separate masks mark script words and three
  actor temporaries. Animated sector pointers use the sector array as
  their base. A two-digit remote slot has different names on write
  and read. The writer adds the full player number to the character
  `0` in the last position, while the reader uses its last digit.
- [probe.c](../src/game/probe.c) keeps the Enhanced Duke 1.5 menu
  interface from GPL-2.0-or-later `MENUES.C` (SHA-256
  `1dfa05b4c4a19ff7c13eb613f3f8c19e835dff7abbe9cea72d5f81b30cb12b48`).
  EPB uses inclusive mouse rectangles. The last matching label wins
  and a left click takes priority over the right button. Both images
  supply the ranges, zero-based main menu, later one-based selections,
  and button order. [tagnum.c](../src/game/tagnum.c) follows the EPB
  digit renderer. Retail draws zero for nonpositive values. The update
  adds tile 1335 for a minus sign and takes the absolute value of each
  signed remainder. All four caller sources now declare the returned
  horizontal position, which is 1 on the single zero-glyph path.
- [animplay.c](../src/game/animplay.c) adapts the Enhanced Duke 1.5
  `MENUES.C` driver and eight event handlers (GPL-2.0-or-later, SHA-256
  `1dfa05b4c4a19ff7c13eb613f3f8c19e835dff7abbe9cea72d5f81b30cb12b48`).
  The donor names describe the cues. EPB supplies the numeric identifiers
  and uses the primary [LPF decoder](../src/mact/ANIMLIB.md). Watcom
  shares a return across two handlers and emits a conditional tail jump
  to `FX_StopAllSounds`. The five short arrays after the driver match
  `aimstats`, knee positions, knuckle frames and the tip and access
  offsets in Enhanced Duke's `PLAYER.C` (SHA-256
  `fb81176351f0dea1cf6c572908c55cd04e86c155593117a4da4ef0d47e391706`).
  The player routines reference each array separately.
- [player.c](../src/game/player.c) adapts the same GPL-2.0-or-later
  `PLAYER.C` for the 1,014-byte EPB player record. The panel and two
  tile searches come from EPB. Retail includes shield damage and
  `quickkill`. In the update, `display_panel` runs through eight bytes
  of alignment into the return at `setpal`. Both releases copy the
  four aim priorities from the existing short table. Build's
  [absolute value](../src/game/actabs.h),
  [variable shift](../src/game/actshift.h) and
  [scale](../src/game/actscale.h) total 32 inline bytes per release.
  The variable shift is shared with the map, and scale with the HUD.
  The [NASM control](../src/game_player_command.asm) spells out the
  two `movsd` instructions and the indexed `movsx` reads that were
  previously counted as data. Alignment remains outside the C count.
- [overlays.c](../src/game/overlays.c) adapts eight first-person display
  routines from the same Enhanced Duke `PLAYER.C`. Their counters and
  coordinates live in [player.h](../src/game/player.h). The transporter
  and overlays share the packed ten-byte [input](../src/game/gameio.h).
  Four indexed sequences use separate addresses. Two of those sequences
  have equal values. EPB resets the knuckle phase immediately before
  testing it, leaving the original drawing branch in the compiled code.
  The weapon display keeps the original view bob and small-player fists.
  EPB's two images supply the slot order, art, counter positions and
  refill logic. The switch table directly follows the seventh routine.
  The [NASM control](../src/game_playback_handlers.asm) now spells out
  five indexed `movsx` reads per release and marks the update's four
  bytes of alignment. This corrects the measured instruction totals by
  40 retail and 36 update bytes. The ten `klabs` sites contribute
  60 inline bytes per release.
- [pickup.c](../src/game/pickup.c) adapts `getspritescore` from the same
  GPL-2.0-or-later `PLAYER.C`. Retail tests ammo slots 7 through 12
  and 14. The update adds three to each slot. Both images score tile
  40 against the same slot as shotgun ammo.
- [sndplay.c](../src/game/sndplay.c) and [sndpan.c](../src/game/sndpan.c)
  adapt Enhanced Duke's GPL-2.0-or-later `SOUNDS.C` (SHA-256
  `8dab9bea8c0c19e7b1b03d15f737719d43e8973d181d6182d1fa6998cb3dcc49`).
  The volatile sample lock follows `DUKE3D.H` (SHA-256
  `36be6b0e36f3b5aeaaaee343d59d4b71b9f422d6ee9447b965255949626803d1`).
  Both images reuse the pitch range as the listener X coordinate for
  visibility and angle checks when starting a sound. They use the
  actual listener or camera position when updating a voice. Panning
  writes a 32-bit ambient counter. The actor code
  compares just its low byte. [divscale14](../src/game/snddiv.h) comes
  from the same Build `PRAGMAS.H` as the map helpers. The two sound
  groups retain 20 bytes of division and 12 bytes of absolute value per
  image. Spelling out the indexed instructions and separating alignment
  in the [player](../src/game_final_player_state.asm) and
  [session](../src/game_final_session_handlers.asm) controls adds a net
  49 bytes to each measured instruction total.
- [precache.c](../src/game/precache.c) adapts the opening eight routines
  in Enhanced Duke's GPL-2.0-or-later `PREMAP.C` (SHA-256
  `7ca8f9189087fad3f0358b91850101bc7b1ec4cf873b9e72d7f071f863226bd1`).
  Tile names follow the accompanying `NAMES.H` (SHA-256
  `88d8056086026747535b140c82fbf32052c61f158fcf74a9bd184366840b5f13`).
  Both EPB images use player tile 532, a multiplayer range starting at
  523, font tiles 1025 through 1118 and sky tile 88. The repeated wall
  test and the sky comparison against a cache address survive in both.
  The [assembly control](../src/game_final_player_state.asm) preserves
  the pre-split player section as part 2. Spelling out indexed loads
  and string stores while excluding the alignment adds five bytes to
  each measured instruction total.
- [premap.c](../src/game/premap.c) adapts spawn, reset and backdrop
  routines from Enhanced Duke's GPL-2.0-or-later `PREMAP.C` (SHA-256
  `7ca8f9189087fad3f0358b91850101bc7b1ec4cf873b9e72d7f071f863226bd1`).
  Both EPB images supply the initial roster, the weapon grants and
  the magazine switch. Roster members occupy 46 bytes each. The first
  eight keep the sixth field intact, while the ten reserves receive
  all six fields. Column numbers follow the source tables. Their
  meanings remain uncertain. The [NASM control](../src/game_premap.asm)
  retains the original switch position and excludes 45 retail and
  52 update bytes of alignment from the measured instruction totals.
- [prelevel.c](../src/game/prelevel.c) follows the same `PREMAP.C`
  through sector initialization, both sprite passes, switch activation,
  animated walls and mirrors. The city sky starts at tile 88 in EPB.
  The fan path changes the flags of wall zero. The tech and broken
  screen cases have no effect. The [map clear](../src/game/mapclear.h)
  comes from Build's `clearbufbyte` in Enhanced Duke's `PRAGMAS.H`
  (SHA-256 `f314037a6069fbb38fed91d0510fabe40b872bf6910fa88c0acb3719b84a1de8`).
  Four copies contribute 244 retained inline bytes in each release.
  The [assembly control](../src/game_final_player_updates.asm) spells
  out the string stores and the indexed mirror-sector read, restoring
  44 bytes to each measured instruction total.
  The same source supplies `newgame`, `resetpspritevars`, `clearfrags`,
  `resettimevars`, `genspriteremaps` and `waitforeverybody`. The saved
  inventory layout follows Enhanced Duke's `DUKE3D.H` with EPB's 17 slots.
  Both games copy a 1,014-byte player record to each of the other 15
  slots. The [start records](../src/game/starts.h) immediately precede
  the players. Retail grants weapon 9 and the update grants weapon 12.
  Both set its ammo to 32,000. The update's slot 18 aliases the first
  palette pointer byte. The expanded control identifies 28 additional
  bytes of instructions and separates 54 bytes of alignment.
- [entry.c](../src/game/entry.c) adapts the last four routines of
  Enhanced Duke's `PREMAP.C`. The update animates a loading wheel, adds
  a tick per frame to its deadline and waits for a key on a board error.
  Retail displays its loading message only during demo playback. Both
  prepare a marked level name on the stack and pass a separate global
  map pointer to the board loader. Both strip the pistol on hazardous
  floors, using slot 6 in retail and slot 9 in the update.
  [Map copy](../src/game/mapcopy.h) adapts `clearbuf` and shares
  [copybufbyte](../src/game/copybyte.h) with the game loop. Both come
  from the same Build `PRAGMAS.H` as the map clear. Six byte clears,
  one byte copy and three doubleword clears account for 433 retained
  inline bytes. The assembly control identifies 98 more instruction
  bytes and separates 27 retail and 37 update alignment bytes.
- [gameloop.c](../src/game/gameloop.c) adapts ten routines from
  Enhanced Duke's GPL-2.0-or-later `GAME.C` (SHA-256
  `0f0bc4a665173c784d3bca8ed8bde5f6c119868a47febcd63aaccaec35c1c9b1`).
  Both releases use demo version 117 and buffer 2,520 ten-byte inputs.
  The player-name and aim-mode reads also pass 1 in ECX to `kread`.
  During prediction the tripbomb locks movement for weapon 13 in
  retail and 16 in the update. When a peer leaves, the update calls
  the shared `setpal` return stub in place of retail's `quickkill`.
  The full-register `sgn` follows Enhanced Duke's `DUKE3D.H` (SHA-256
  `36be6b0e36f3b5aeaaaee343d59d4b71b9f422d6ee9447b965255949626803d1`).
  Quote positioning uses Build's [ksgn](../src/game/actsign.h), which
  adds the carry to AL. Both helpers and the existing Build copy,
  absolute value and multiply instructions account for 287 retained
  bytes per image. The [assembly control](../src/game_menu_flow.asm)
  spells out the string instructions. The four ordering screens in
  `doorders` share the final return of `domovethings`. The order screens
  follow 60 internal alignment bytes across the full object. The final
  three alignment bytes remain outside it.
- [startup.c](../src/game/startup.c) follows the same `GAME.C` for
  `Logo`, `loadtmb`, shutdown, CON initialization, startup and score
  reporting. The [command control](../src/game_command_dispatch.asm)
  supplies EPB's default values and the order of startup calls. Startup
  passes zero to the [file loader](../src/game/matchio.c). Its ignored
  parameter documents that register argument. The shutdown routine
  tail-calls `KB_Shutdown` after saving the launcher results.
- The command-line parser and text writer in [keys.c](../src/game/keys.c)
  follow `checkcommandline` and `printstr` from the same `GAME.C`.
  The EPB parser dispatches 74 options from `1` to `z` through a table
  following the help text. Options `/1` through `/5` return immediately.
  The DOS launcher supplies writable arguments and sufficient room for
  the optional extensions. Build's [printchrasm](../src/game/printchr.h)
  from Enhanced Duke's `PRAGMAS.H` (SHA-256
  `f314037a6069fbb38fed91d0510fabe40b872bf6910fa88c0acb3719b84a1de8`)
  accounts for three retained assembly bytes. The control spells out
  REP before the word-size prefix to preserve Watcom's order.
- [gameinfo.c](../src/game/gameinfo.c) adapts four more functions from
  the same GPL `GAME.C`. The [command control](../src/game_command_dispatch.asm)
  confirms the three outgoing player packets, diagnostic arguments and
  original DOS media checks. The instruction-free segment constraint
  follows the Watcom 10.5 386 register convention.
- [sndmenu.c](../src/game/sndmenu.c) follows the two EPB
  [session controls](../src/game_final_session_handlers.asm). The cursor
  starts at zero and wraps modulo 17. The table has only 16 words, one
  fewer than the local Duke `SOUNDS.C` reference. The last position
  reads the signed low word of the saved caller EBP. The address
  calculation uses an integer DOS byte address and a volatile read.
  This relies on Watcom 10.5, 32-bit flat SS and DS with the same base,
  a 32-byte local copy immediately below EBP and a little-endian saved
  EBP at its upper edge. This is a native DOS implementation. A portable
  build would need to model the caller state explicitly.
- [sndstart.c](../src/game/sndstart.c) reconstructs the error path,
  effects startup and shutdown and music startup from the
  [session control](../src/game_final_session_handlers.asm) and the
  [AudioLib interface](../src/audio/fx_man.h). The DOS binding
  `dos_release_sound_` names the same entry as `release_sound_` in
  [sndpan.c](../src/game/sndpan.c). AudioLib supplies an unsigned
  32-bit word in EAX. The native handler uses the signed interpretation
  for RTS slots. The alias is specific to this binary interface.
  A portable port needs a callback with a matching C type.
- [rts.c](../src/game/rts.c) reconstructs the archive manager from the
  [session control](../src/game_final_session_handlers.asm), file and
  error strings, and the existing cache and MACT interfaces. The reader
  keeps the file open, adds the handle to each 16-byte directory entry
  and numbers the first sound at slot one. The checked allocation uses
  Watcom 10.5's 386 stack convention. The two-byte stack subtraction
  is audited as inline assembly.
- [cfgname.c](../src/game/cfgname.c), [cfginput.c](../src/game/cfginput.c)
  and [cfgfile.c](../src/game/cfgfile.c) reconstruct setup from the
  session and [setup](../src/game_final_setup.asm) controls, release
  strings, [script parser](../src/mact/scriplib.c) and
  [control library](../src/mact/control.c). Both releases keep the
  15-byte macro key template in CODE. A missing scale entry leaves the
  output untouched. The two explicit seven-byte reads in the mouse and
  joystick paths preserve that stack value without evaluating an
  uninitialized C variable. Both reads count as inline assembly.
- [cfgdef.c](../src/game/cfgdef.c) reconstructs the 17 defaults from
  the [session control](../src/game_final_session_handlers.asm). The
  local Duke `CONFIG.C` helped identify the assignment order. Watcom
  schedules the multiplayer stores before the detail store even though
  the multiplayer assignments come last in C. The aiming reset always
  writes the first player. Only the first byte of the password changes.
- [netrecv.c](../src/game/netrecv.c), [nettick.c](../src/game/nettick.c),
  [chat.c](../src/game/chat.c) and [checkfta.c](../src/game/checkfta.c)
  adapt five functions from the same GPL-2.0-or-later `GAME.C`.
  The enemy tile IDs follow its companion `NAMES.H` (SHA-256
  `88d8056086026747535b140c82fbf32052c61f158fcf74a9bd184366840b5f13`).
  Only the bosses retain recognition calls. Both releases accept version
  117 names, copy the custom map name from byte 10 and use a logical
  OR in the chat recipient test. The receive and keyboard calls keep
  the register views of the game code via Watcom symbol aliases.
  The existing Build byte copy, absolute value and sign helpers occupy
  528 retained bytes. The assembly controls spell out the REP prefixes
  and classify all timer and packet alignment, reducing the measured
  instruction total by 23 bytes per release.
- [keys.c](../src/game/keys.c), [cheats.c](../src/game/cheats.c) and
  the status bar in [hudindic.c](../src/game/hudindic.c) adapt four
  functions from Enhanced Duke's GPL-2.0-or-later `GAME.C` (SHA-256
  `0f0bc4a665173c784d3bca8ed8bde5f6c119868a47febcd63aaccaec35c1c9b1`).
  EPB cycles a label through 44 names while passing a fixed argument to
  `playmusic`. Inventory and weapon drawing now share the packed
  [player](../src/game/player.h) record. The update moves the first
  grant from slot 6 to 9, the alternate count from 16 to 19 and the
  remote weapon and bomb counters from 15 and 10 to 18 and 13.
  The status bar follows the three indicators in one Watcom object.
  This places the four inventory tables and eight alignment bytes
  immediately before `coolgaugetext`. Its panel clipping uses Build's
  [scale](../src/game/actscale.h) at 31 sites, including a shared
  final edge calculation. The assembly controls now distinguish 47
  more alignment bytes from instructions per image.
- [bonus.c](../src/game/bonus.c) adapts `dobonus` from the same
  GPL-2.0-or-later Enhanced Duke `GAME.C`. Three switch tables precede
  the entry point. Two fixed animation arrays at code offsets 0x100 and
  0x150 remain separate. The original tests seven motion records after
  copying only six. A packed sequence of 50 words exposes the first
  breathing record as the seventh motion record in both releases.
  A linked Watcom writer handles a trailing percent in the temporary
  secret percentage. Its [scanner](../src/stream_formatter.asm) exits
  at the NUL after the percent, before reading a new argument. The next
  write replaces that temporary result with the missed count.
- [moveactu.c](../src/game/moveactu.c) follows the EPB update's
  [world loop](../src/game_world_variant_handlers.asm). Every one
  of the 4,096 slots reaches `findplayer` and `execute`, including
  slots just passed to `deletesprite`. The retail implementation stays
  in assembly. Explicit alignment in the bonus and actor controls
  reduces the measured instruction totals by eight bytes in retail
  and sixteen in the update.
- [getinput.c](../src/game/getinput.c) and [incr.c](../src/game/incr.c)
  adapt `getinput`, `doincrements` and `checkweapons` from
  Enhanced Duke's `PLAYER.C` (SHA-256
  `fb81176351f0dea1cf6c572908c55cd04e86c155593117a4da4ef0d47e391706`).
  The release notice in `eduke 2.0.txt` points to the GNU license in
  `GNU.txt`. Both EPB releases switch members or weapons immediately.
  The update limits team changes to seven keys but accepts eight
  weapons outside team mode. The directional products use Build's
  [mulscale9](../src/game/mul9.h) at four sites in each release. The
  update inlines its empty `setpal` after the heat counter expires,
  preserving the player argument in EAX. Its seven-way `checkweapons`
  table selects weapon 7 instead of 2 for a paint splat. Reclassifying
  alignment and the repeated word store in these controls reduces the
  measured instruction totals by 104 bytes in retail and 107 in the update.
- [swaprec.c](../src/game/swaprec.c) reconstructs a separate update
  helper at `0x477b0` from the [playback control](../src/game_playback_handlers.asm).
  It takes three pointers in EAX, EDX and EBX. Each of its three assignments
  moves eleven DWORDs. Neither a direct transfer nor an LE pointer to this
  range was found. The source uses opaque 44-byte records because their
  size alone cannot identify their fields. The neighboring four-byte
  exchange still relies on the original DOS scratch address in ECX.
- [swplayer.c](../src/game/swplayer.c) follows the two EPB team
  changes. The replacement flag also stays in ECX during all seven
  four-byte exchanges. The [original helper](../src/game_playback_handlers.asm)
  treats this register as a DOS scratch address, including offset zero
  for a manual change. That helper stays in assembly. The update resets
  weapons, exchanges the sprite Z coordinate and sets the player's Z to
  10,000. The controls identify 20 fewer instruction bytes in retail
  and 14 fewer in the update after separating alignment and spelling
  out the repeated and indexed instructions.
- [sector.c](../src/game/sector.c) adapts 31 routines from the GPL
  release of Enhanced Duke's `SECTOR.C` (SHA-256
  `21deb87be73eb07ce55cf510483aca946e4eca7fc5642a54708c5dc080f71f39`).
  The source keeps the original credits and notice. The local Duke
  1.3D reconstruction (`src/game/sector.c`, SHA-256
  `66fb5619844fca364ffa913448ecb853cb851bfd0439f3642c82edf3949e9709`)
  also supplied a comparison. EPB returns the sound tag, accepts door
  tile 4391 and adds one to the horizontal distance. Only masked
  force fields animate. [Animated wall records](../src/game/wallanim.h)
  share their six-byte layout with prelevel. A clamped floor still moves
  riders and sprites by a full step. The interpolation count is 32-bit,
  though `enterlevel` narrows its loop index to a signed short.
  The door operators require the effectors, neighbors and matching
  panel vertices supplied by the map. A moving type 21 tests the
  sector index but updates the animation index. A type 26 calls the
  type 22 and type 9 handlers recursively. The force field scan starts
  at the count itself. The respawn loop saves its successor before
  spawning and returns through the final five bytes of `animatewalls`.
  Its `badguypic` call reads AX from [picture_actor](../src/game/picclass.c).
  Switches store a wall index at byte 816 of the [player record](../src/game/player.h)
  or a sprite index at 818. A wrong DIP combination still changes the
  picture. The exit switch updates the local player even on remote use.
  Of the original primary wall tiles, only vending machines 1212 and
  1215 retain the break action. The inactive Duke labels reproduce EPB's
  comparison tree. Their exact list is inferred because Watcom discards
  comparisons that cannot change the result. The masked surface path
  still handles mirrors, glass, fans and force fields. Only the smaller
  fields signal wall animation. The ceiling handler shares its final
  six bytes with the warp elevator loop that follows the sprite hits.
  A sprite hit masks the target to twelve bits. Its source, owner and
  script references must be valid for the selected path. The actor test
  reads AX from [sprite_actor](../src/game/sprclass.c). Retail compares
  the player's weapon to 7. The update compares it to 10 and also
  emits five extra hydrant fragments. The hit record takes damage
  before the higher difficulty levels scale the projectile. Warp
  effectors with shade above 16 copy both heights in list order,
  including to other potential sources in the group.
  The final two routines read the packed ten-byte [input record](../src/game/gameio.h).
  The pause and inventory latch occupies a word at player offset 894.
  A zero weapon request wraps the unsigned slot to the byte immediately
  before the ownership array. The [player layout](../src/game/player.h)
  exposes this byte and all 20 slots together so the addition wraps
  before indexing. Weapon cycling still uses ten positions in both games.
  The update shifts most weapon numbers by three. The grow flag tests
  a sign-extended short, even though its bit lies above the stored word.
  Sector interactions check tags before the use key. The camera queries
  its saved position once. Local use retries at two greater heights
  before testing high tags. These handlers read four bytes of
  `max_player_health`, while the actor and start routines read its low word.
  The [assembly control](../src/game_sector.asm) preserves six tables
  (288 retail and 300 update bytes) and 247 and 254 alignment bytes.
  The sections contain 27,991 and 28,263 bytes respectively. Of the
  27,456 and 27,709 instruction bytes, thirteen copies of
  [Build's absolute value](../src/game/actabs.h) account for 78 retained
  inline bytes per release.
- [matchio.c](../src/game/matchio.c) comes from EPB's own file routines,
  their call sites and the file names in object 3. Each `game.dat` roster
  has eight 71-byte records. Both versions write 20 bytes to `return.dat`
  on a complete write. The update first adds 250 to the first result,
  scales the second match value and masks the last one with `krand`.
  The two releases bind the same eleven palette names to different buffers.
- [teams.c](../src/game/teams.c) comes from EPB's player selection, counter
  reset and team setup routines. The [roster](../src/game/roster.h) shares
  the file layout with `matchio.c`. Both games select uniforms from the
  first name character and the first numeric field, then assign a weapon
  from the last field. Retail visits status lists 0 through 14. The update
  scans all 4,096 sprites and excludes the current player from replacement.
  Its final array clear calls Watcom's [__STOSD](../src/runtime/__stos.inc).
  The [team display](../src/game/flags.c) reads the same
  [slots](../src/game/team.h). An owner index identifies the tile, while
  the stored pointer supplies the sprite position. For the home team
  the update reads the tile directly from the slot. Retail invokes
  `gameexit` on capture. The update reports a win or loss and sets the
  low byte of the local player's game mode.
- [Duke 3D ACTORS.C](https://github.com/videogamepreservation/dukenukem3d/blob/ef609159bd352985a0c63734a11241d86c873fe5/source/ACTORS.C)
  and the Enhanced Duke 1.5 version (GPL-2.0-or-later, source SHA-256
  `fcab91038d874bf73a62a2bfcf60c6805c75f179bb989d23ec7bce1870554fc8`)
  supplied the 18 routines from `ssp` through `movefallers` in
  [actors.c](../src/game/actors.c). EPB compares player sprites with tile
  532 and uses a 71-byte hit record alongside its packed player records.
  [world.h](../src/game/world.h) shares Build's 44-byte sprite, 32-byte wall
  and 40-byte sector declarations with the cloud and sound code.
  Watcom shares the return from `movedummyplayers` with `moveplayers`.
  The empty faller list jumps to the return in `movefx`. The faller
  and standable code share Duke's `RANDOM_SCRAP` in
  [actors.h](../src/game/actors.h), including Watcom's call order.
  The [boundary test](../tools/tests/test_actor_helpers.py) reassembles
  each original block separately and pins the ordered loader records.
  The same Duke source supplied `movestandables` and `bounce` in
  [stand.c](../src/game/stand.c). EPB keeps the last laser segment at
  its spawned width and only reduces the height of a burning box.
  Side bolts use a saved phase bit. A state-7 crane releasing a player
  uses a valid prior player index for the grunt before finding the rider.
  The [CPU check](../tools/check_stand.py) seeds those native stack slots
  and calls `bounce` directly. No direct caller of `bounce` was found in
  either release. Six [Build arithmetic helpers](../src/game/actmath.h)
  from `PRAGMAS.H` contribute 88 retained assembly bytes in each image.
  Duke's `moveweapons` supplied the projectile loop and collision checks in
  [weapons.c](../src/game/weapons.c). EPB adds paint, team scoring and
  player handoff. Both builds put the owner four bytes after the active
  flag. The [owner lookups](../src/game/sound_owner.c) step by 16 bytes in
  retail and 44 in the update. The B path in both games and retail's A
  path can use index -1, so each view includes the preceding record.
  Retail shares the return in `ms` with the projectile loop. Both builds
  compile all 21 actor routines together.
  The first 14 Duke routines, from `updateinterpolations` to `movesprite`,
  supplied [combat.c](../src/game/combat.c). Both releases use the seven
  status lists preceding this code. Retail also stores eight slime animation
  frames there. The [boundary test](../tools/tests/test_combat.py) checks
  both tables and the original split inside the first function. Build's
  [mulscale16](../src/game/actmul.h) and six `klabs` calls contribute 42
  retained assembly bytes per image.
  EPB permits a requested weapon at -20 rounds and shifts several slots
  by three in the update. The packed player record exposes overlapping
  fields. Ammo slot 17 shares `wackedbyactor`, and the update's paired
  weapon grant writes byte 1 of the palette pointer. The update uses
  both map tile classifiers in `movesprite`. Retail uses the actor flag
  and tile classifier.
  Duke's `movetransports` supplied [transprt.c](../src/game/transprt.c).
  EPB floor pads change a player's sector and angle while preserving XYZ.
  Other sprites use the offset between the two gates. The three distance
  checks share Build's [absolute value helper](../src/game/actabs.h) with
  `stand.c`. The [player record](../src/game/player.h) exposes the measured
  jump, jetpack, hold and vertical velocity fields without changing its size.
- The earlier Duke AWE32.C omits InitMPU and starts lBankSizes at zero.
  EPB uses the [AudioLib 1.1 adaptation](../src/audio/SOURCE.md) with
  InitMPU and a starting value of 4050.

Other starting points: [Blood-RE](https://github.com/NBlood/Blood-RE) and [commercial Duke sources](https://github.com/commercial-game-sources/duke_nukem_3d). They are references, not build dependencies. No unverified revision is treated as an EPB match.
