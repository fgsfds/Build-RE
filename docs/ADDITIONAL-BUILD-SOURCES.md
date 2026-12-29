# Additional Build source references

These repositories were reviewed at the commits below, including the commercial
repository's nested Build archive. This is a pinned-tree comparison, not an
exhaustive search of their histories. References are not production link inputs
and never override Fate's exact machine code or LE relocations.

| Repository | Reviewed commit | Useful engine contents |
| --- | --- | --- |
| [NBlood/Redneck-Rampage-RE](https://github.com/NBlood/Redneck-Rampage-RE/) | `4109fb04260eaaddf9ccfcd5ef42bcd355b5f353` | `enginera/ENGINE.C`, `enginerr/ENGINE.C`, and `makemap/rr/engine/ENGINE.C`, with headers and assembly. Three distinct engine variants, not just game code. |
| [videogamepreservation/dukenukem3d](https://github.com/videogamepreservation/dukenukem3d) | `ef609159bd352985a0c63734a11241d86c873fe5` | `SRC/ENGINE.C` and `SRC/PRAGMAS.H`; engine C matches the pinned vanilla reference after CRLF/LF normalization. |
| [commercial-game-sources/duke_nukem_3d](https://github.com/commercial-game-sources/duke_nukem_3d) | `e75bb067c0d3eba8f716b7781a5c5b6ec93cc2d4` | `BuildEngine.zip` contains `SRC.ZIP`, which contains `ENGINE.C` and headers. Engine C is byte-identical to the pinned vanilla reference. |
| [NBlood/Blood-RE](https://github.com/NBlood/Blood-RE) | `4d4869a695a8799c2c564b53f8ef429dc3816599` | `3dfx/ENGINE.C` and headers; software engine is supplied as `build/ENGINE.LIB`, not corresponding software engine C in this tree. |

## LameDuke reconstruction

[missingno7/lameduke_recon](https://github.com/missingno7/lameduke_recon/tree/c5e398ba1df143079191ee95f732b01f1dc3414e)
reconstructs an earlier Build revision. Its [toolchain notes](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/TOOLCHAIN.md#L3-L9)
distinguish the compiler patch level from the installation directory.
They identify 9.5 GA for most units, different flags by subsystem and
10.0 for audio. Test each compiler against complete Fate objects before
changing the build. No source or binaries from that project are linked here.

- Use the [first differing operation](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/SYMPTOM_GUIDE.md#L3-L9)
  to pick [small source experiments](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/tools/msearch/README.md#L13-L20).
  Group identical outputs and protect adjacent matching functions.
  In [Fate's palette unit](BUILD-SOURCE-REFERENCES.md#palette-initialization-search-and-brightness)
  the first register moves and the width of a bit test mattered.
  Both compilers now reproduce all 968 bytes and 45 ordered fixups.
- The [IPX declarations](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/multi/multi.c#L117-L123) corroborate
  the four-register interrupt ABI and the AX path for restoring ES.
  Six declaration variants reproduced [Fate's socket routine](../src/fate/network_socket.c)
  with all 214 bytes and 17 bindings on both compilers. None of three
  simpler control-flow variants did. This evidence cannot identify the
  original declaration. Keep the behavior tests and the C-generated
  final move in [simulateint](../src/network/simulateint.c).
- The [serial template](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/multi/realcom.asm#L11-L16) also occupies
  384 bytes, but uses 4,096-byte rings. [Fate](../src/network/realcom.asm)
  uses 16,384-byte rings and different escape values. Comparing the full
  initialized templates, including zero fill, gives 200 differing bytes.
- For [uninitialized globals](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/BSS_LAYOUT.md#L3-L12), begin with
  the first declaration, including declarations in headers. Effective
  symbol pages change from 22 slots starting at 18 in the tested 9.5b
  kit to 25 starting at 20 in 10.0a and 10.5. The name ordering also
  changes. Check public offsets in the actual OMF contribution before
  relying on a prediction. See [cache declarations](../src/cache/cache.h)
  and the [first file declarations](../src/cache/initgroupfile.c).

### Comparing early pragma helpers

Supply the [reviewed PRAGMAS.H](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/PRAGMAS.H)
in scratch. With the [build dependencies](RESTORATION-WORKFLOW.md#discover-and-probe)
available and DOSBox idle, run the [comparison](../experiments/probe_build_pragmas.py).
Omit `--watcom100a` to use only the bundled compiler.

```powershell
python experiments/probe_build_pragmas.py work/lameduke/PRAGMAS.H work/restoration-build/FATE.EXE --watcom100a work/historical-kit
```

The probe compares ordinary and marked calls against the nonoverlapping
sites in the [October 1995 helper ledger](BUILD-SOURCE-REFERENCES.md#original-inline-helpers).
It maps `doublemulscale` names to `dmulscale` for comparison and compiles
the original declarations. Both compilers agree on the same 54 of 75
helpers, covering 713 sites in 61 routines. The other ten ledger names
have no counterpart under this mapping.

| Example | LameDuke bytes | Fate bytes | Exact sites |
| --- | ---: | ---: | ---: |
| `mulscale16` | 6 | 6 | 82 |
| `doublemulscale16` | 15 | 15 | 14 |
| `clearbufbyte` | 17 | 61 | 0 |
| `copybufbyte` | 17 | 15 | 0 |
| `divscale16` | 14 | 10 | 0 |

A matching body can still change the caller. For example, LameDuke's
[`mulscale16`](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/PRAGMAS.H#L108-L112)
uses EBX for the multiplier and declares EDX modified. [Fate's renderer](../src/engine/drawrooms.c)
also uses EBX but explicitly specifies memory effects and the return
register. All eight combinations of the two declarations for each of
`mulscale8`, `mulscale16` and `mulscale24` preserve the full 1,088-byte
renderer, its 121 ordered fixups and all 14 marked expansions on each
compiler. Check each new caller separately.

All 4,598 matching bytes already have owners in the bundled build.
C generates 690, inline assembly supplies 3,653 and standalone assembly
supplies 255 in [the slope renderer](BUILD-SOURCE-REFERENCES.md#whole-slope-renderer).
The comparison gives no additional restoration credit.

### Cache declaration order

With the flags of [cacheunit.c](../src/cache/cacheunit.c), compile separate
prefixes ending just before the first declarations in `initgroupfile.c`
and `uninitgroupfile.c`. Append 51 uniquely named uninitialized dwords
(`cue_00` through `cue_50`) to each. Their public offsets identify the
number of preceding slots modulo the page size without consulting the
cache layout. The respective remainders are 3 and 22 for both 10.x kits
and 9 and 6 for 9.5b.

These measurements predict all eight cache globals in both the layout
probe and the full unit. In 10.0a and 10.5, `groupfilpos` starts at
`_BSS + 49416` and `fileoffs` at `+49420`. Moving the declaration of
`fileoffs` below the line declaring `groupfil`, `groupfilpos` and
`numfiles` exchanges the two offsets. With 9.5b, `fileoffs` stays at
`+49412` and `groupfilpos` at `+49420` in both arrangements. Use the
confirmed 10.x order for this 2,273-byte unit.

## TekWar and Witchaven

[willtate/tekwar](https://github.com/willtate/tekwar/tree/6fc2e2b6832dba70a2688254aa7608336182915f/SRC)
and [willtate/whaven](https://github.com/willtate/whaven/tree/a2f1c658733d8f0e650bd7f2feed52a06cb5afa5/SRC)
mirror [Les Bird's Capstone releases](https://lesbird.github.io/capstone/index.html).
Use `TEKGAME.C` and `GAME.C` for the 14 common Watcom pragmas and their
callers. Both releases carry identical `BUILD.H`, `ENGINE.OBJ`,
`CACHE1D.OBJ` and `A.OBJ` files. They supply compiled engine routines
alongside game source. Check the two `MULTI.OBJ` revisions separately.

The [comparison](../tools/data/capstone-build.json) finds 51 distinct ranges
covering 13,366 bytes and 712 ordered OMF fields. The common engine yields
18 ranges. Use the clock and frame counter operands in `showengineinfo`
and the private timer lock in `animateoffs` to select `resettiming` at
0x4c0b0. The other placement at 0x366c6 binds different variables.

Witchaven's `MULTI.OBJ` matches all 16,495 bytes of the
[October 1995 member](BINARY-DEPENDENCIES.md). Its 25 public intervals
cover 8,904 bytes following the 24-byte switch table. TekWar's shorter
network object agrees on `comoff` and `convalloc32`. Count those 188 bytes
once. TekWar's `TEKGAME.OBJ` also locates the animation lookup and two
keyboard entries. Compare the three-coordinate sprite copy in
[TEKGAME.C](https://github.com/willtate/tekwar/blob/6fc2e2b6832dba70a2688254aa7608336182915f/SRC/TEKGAME.C#L1601)
and the [Witchaven spawn macro](https://github.com/willtate/whaven/blob/a2f1c658733d8f0e650bd7f2feed52a06cb5afa5/SRC/GAME.C#L379-L397)
against Fate's own 44-byte sprite. The packed 1995 sprite is 43 bytes.

The older `SPRITEVLINE_` starts at Fate's [masked column](../src/engine/msprcol.asm)
entry `mspritevline_` at 0x749a0. Both short branches reach code before
the 28-byte interval. Inspect the transparent-pixel skip there before
adapting the loop.

The [Witchaven retrace and DAC routines](https://github.com/willtate/whaven/blob/a2f1c658733d8f0e650bd7f2feed52a06cb5afa5/SRC/WHASM.ASM#L45-L98)
match both Fate entries. [TekWar](https://github.com/willtate/tekwar/blob/6fc2e2b6832dba70a2688254aa7608336182915f/SRC/TEKASM.ASM#L42-L97)
loads ECX for the DAC loop. Witchaven and Fate load CX and depend on
the preceding retrace wait to clear the high word.

Reassembling WHASM.ASM with Watcom 10.5 at the recorded DOS source
path reproduces the full 212-byte object. Both functions occupy 50 bytes
at 0x40b82 with no LE fields. The [audit](../tools/capstone_helpers.py)
credits just 13 retrace bytes and nine DAC bytes as original inline
assembly. Watcom already emits the other 28 bytes from C. The preceding
alignment byte is outside the object. WHASM requests word alignment
for `_TEXT`. The same 50 bytes in `vgapal.obj` permit byte alignment.
The [linker controls](HISTORICAL-LINKING.md#zero-fill-between-code-contributions)
explain why these identical bodies can start at different addresses.

The identical `kinp` in the two games and in Build's `MULTI.C` also
reproduces all five [network objects](RECONSTRUCTION.md#serial-transmission-and-shutdown).
The audit checks the full Witchaven network module, including the local
interrupt handler, before identifying its 16 inline port reads.

The [position copy](../src/fate/copybuf.h) shares one declaration across
the projectile, board and sprite updates. The two games leave the register
changes implicit. Build's [PRAGMAS.H](BUILD-SOURCE-REFERENCES.md#original-inline-helpers)
names ECX, ESI and EDI. The spawn and board-depth builds need the implicit
form. This also explains the earlier EAX constraint. REP MOVSD leaves EAX
unchanged. Fate copies only x, y and z, a total of three doublewords.

The [caller check](../tools/capstone_callers.py) substitutes the published
pragmas in 30 complete Watcom objects. In the 10.5 build, the
[video unit](../src/engine/video_unit.c) supplies the two wall clears
alongside the art loader and screen capture. The 10.0a build checks those
two clears in its separate wall object. Five other fills belong to the
[viewport group](../src/engine/view_clear_unit.c). The check compares OMF content
including labels, DATA and ordered fields. A second compilation replaces only the
instruction bodies with same-length markers and checks every changed
byte against the linked placements. For the two BIOS mode callers and
Print Screen, using Watcom's default convention on both sides avoids
the extra GS save and restore. The copy at offset 3,133 in the board setup
object is checked separately because the board-depth object supplies that
part of the image.

The 114 linked sites account for 173 inline bytes. Four 10.0a replacement
objects independently reproduce nine of those sites. The cache calculation
uses the full `divscale4` expression from `CACHE1D.C`. C already generates
the first eight bytes, leaving just the final IDIV in assembly. The
encounter's signed product uses the earlier EBX version of `mulscale7`.
These checks identify historical helpers without changing C coverage.

## Concrete findings

- None of the six inspected engine C files contains Fate's 2,048-entry
  seed-128 Newton/correction square-root initializer. All use the later
  4,096-entry `msqrtasm`/`shlookup` algorithm. The separate
  [version reconstruction](BUILD-SOURCE-REFERENCES.md#early-square-root-initializer)
  includes the correct earlier path. Its adaptation matches both compilers.
- The Duke and Redneck `loadtables` bodies corroborate one-time initialization,
  2,048 `divscale30` reciprocal entries, optional file loading, font/brightness
  reads, and setting `tablesloaded` even if opening fails. Their radar-angle
  layout is different: Fate reads 320 shorts after a 4,096-byte seek and sets
  entry 320 to 16,384; do not substitute their 640-short mirrored table.
  Blood's 3DFX variant omits the reciprocal initialization loop.
- The reviewed `PRAGMAS.H` files retain `klabs` as `TEST/JNS/NEG`, supporting
  the historical origin of Fate's inline absolute-value primitive. They also
  retain the sign primitive used by `keepaway`. These are assembly definitions,
  not proof that ordinary C absolute value will emit the same instructions.
- The Duke and Redneck `keepaway` loops use a byte axis toggle and a
  cross-product stopping condition. Fate's variant uses split coordinate
  arrays, a short clip index, and a shared collision exit.
- `raytrace`, `prepwall`, `wallmost`, and `owallmost` offer related expression
  and loop-order references. Larger remaining assembly has named C counterparts
  including `scansector`, `wallscan`, `maskwallscan`, `hitscan`, `getzrange`,
  `clippoly`, and `fillpolygon`. These remain version-sensitive leads, not
  already-qualified replacements.

## Reproducibility and hashes

Downloaded sources, full trees, pinned raw URLs, nested archive listings,
acquisition scripts, and manifests are under ignored
`work/additional-source-references/`. All **75 manifest file hashes** and the
six engine hashes below were rechecked. Preserve each source's attribution and
applicable license; inclusion in these repositories is not a new license grant.

| Engine file | SHA-256 |
| --- | --- |
| Commercial nested `ENGINE.C` | `73deb68fc2dc07dc668febbf70ab55441c8b9221cd541fb49792688b1de09760` |
| Preservation `SRC/ENGINE.C` | `6cfcd84a321af76063eeda911d11df494abde4347239c195e4f70a73553d9933` |
| Redneck `enginera/ENGINE.C` | `4b38ab7cf6e06bf1b82fcf6fd0671fbfaf85aca70c5ae85d46d08ad3b0b6f6de` |
| Redneck `enginerr/ENGINE.C` | `0dac4eeaa4c792aeac626877e1815cdd899a3e66c9e5900c4d9558570229ec2c` |
| Redneck `makemap/rr/engine/ENGINE.C` | `b84684e8be46b21a32ebab4d57e15d785c4e5203a287df734b4d848b6b5c1a82` |
| Blood `3dfx/ENGINE.C` | `5c720cca820de0eb18a277157e2c400c774457db52c1ebf46c2309ca2038babc` |
