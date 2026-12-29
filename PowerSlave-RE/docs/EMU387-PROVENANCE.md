# Watcom emulator restoration

The symbolic source reconstructs the 12,838-byte DOS emulator contribution in
all three releases. It does not read a game executable while assembling.

Historical source is pinned to Open Watcom commit
[ea9d6d3f47b163555dc12174dd367316c18a168b](https://github.com/open-watcom/open-watcom-v2/tree/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/fpuemu).
Its Sybase/Open Watcom notices are retained in the derived source and generator;
the [Sybase Open Watcom Public License 1.0](../licenses/SYBASE-OPEN-WATCOM.txt)
applies to those portions. Symbolic source syntax, layout checks and release
bindings adapt the historical behavior for this repository's assembler.

## Instruction and relocation evidence

The three 48/64/64-entry prefix tables and nine eight-entry body tables hold
248 symbolic code pointers. One indexed call, indexed jumps and relocated
writes to the saved continuation slot identify their consumers and targets.
The historical `ldi4386.asm` and `386poly.inc` identify retained `__RLDU4`,
`__RLDI4` and `__EvalPoly` routines without incoming branches. Original calling
sequences, shared returns, segment prefixes and partial-register writes remain.
The save-area binding uses upstream's semantic name `my87` in each release.
All 400 LE records match pinned reference sites, kinds, flags, targets and pages.

## Typed data

| Layout | Bytes | Meaning |
| --- | ---: | --- |
| prefix | 182 | Extended zero, eight five-word stack records, eight five-word tag masks, condition and quotient bits |
| masks | 128 | Thirty-two unsigned rounding masks, `0x7fffffff >> bit` |
| atan | 90 | Nine extended-real arctangent coefficients |
| log | 70 | Three numerator and four denominator extended-real coefficients |
| sincos | 180 | Nine sine and nine cosine extended-real coefficients |
| degree | 18 | Nine polynomial-degree lookup words |
| exponential | 40 | Four extended-real roots of two |

The 38 coefficients are original source decimal literals, emitted with `.tfloat`.
`tools/emu387_data.py` independently converts exact rational values to 64-bit
significands and 16-bit sign/exponents with nearest-even rounding. Layout hashes
were independently fingerprinted from all three verified game images. The other
tables use named field formulas and masks; no opaque instruction/data dump is
used. A `data_ranges` record validates each typed block and excludes its bytes
from instruction credit. Relocations cannot intersect these immutable fields.

The 14 alignment bytes are NOPs and same-register XCHGs. The validator accepts
XCHG only when both operands are the same register and rejects memory forms.
Alignment and all 1,700 data bytes are excluded from instruction coverage.
The full executable builder remains reference-assisted for other contributions,
loader/debug fields and the DOS stub; these checks do not prove independence.

## Pinned coefficient source fingerprints

The files below are under `bld/fpuemu/386/inc/` in the pinned commit.

| File | SHA-256 |
| --- | --- |
| 386atan.inc | `3bdadc952ceee46d8541f84c6f0ddc6ce3092279e46ba8a4f2f50c234cc09168` |
| 386f2xm1.inc | `e1667fa75648accfa60f0d1eb514e1d7044c9ef0e6b8db8d9899a6b092a4ece5` |
| 386log.inc | `09fbeb2614df1efd3a8bc608695e04b65a61b56f49448e0ea1cb2dc240c049f0` |
| 386round.inc | `acc0c67492cf1260097ba617af6ed31e2af8eb37d5190205ac8abfab164cd805` |
| 386sind.inc | `4c838c5d086690428d062ebf08f2cc71105cf6e2fd3143d3d4e6a0846144ae71` |
| 386trig.inc | `44c78af754117a6866cf07309f94fd73f55fec8921e6d6c68d939409fc86d79f` |
