# Runtime records, FDIV data and the final LE operand

`src/runtime_initializers.asm` declares Watcom near-procedure initialization and
finalization records as a state byte, priority byte and relocated object-1
routine offset. The restored `inirt386` walkers advance by six bytes, skip state
2, compare priorities, call the dword at byte two, then mark the state as 2.
The source preserves physical record order, including ties. Initializers run
in increasing priority and finalizers in decreasing priority; equal priorities
select the last eligible record found by the walkers.

| Release | Object-3 origin | Stored bytes | Records | SHA-256 |
| --- | --- | ---: | ---: | --- |
| US retail | `0xd074` | 59 | 10 | `ba2ab5d31871503224ebff0a8deb2a183c3a959c895be07f75687dc530b0e15e` |
| EU retail | `0xcf24` | 66 | 11 | `ffff82213372017900a8e55670f6a1c2ddded18d83c0b38cc29b2f9a0ee51977` |
| September 24 | `0xd260` | 59 | 10 | `2c28fd23ed5809001cc41e1cec82969fc0f57719f430e16433f581a638b46c6b` |

Each list registers argument initialization, the clock, float formatting,
emulator/8087 setup, files, the stack selector and environment, then emulator
and file cleanup. EU additionally registers `verify_pentium_fdiv_bug_` with
priority 3. All 31 relocation records were checked against the independently
fingerprinted references and source routine bindings. The layout agrees with
[Watcom initrtns.c](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/startup/c/initrtns.c).

## EU FDIV contribution

`src/chipd32_data.asm` restores the 283 physically stored bytes beginning at
object-3 `0xcf68`. Its first 16 bytes contain risk indices 1, 4, 7, 10 and 13
in those slots, with zeros elsewhere. The next three binary32 fields are
0.9375, 1.0625 and 2^63. The remaining logical 256 bytes contain 64 named code
pointers in upstream case order. `__fdiv_fpr` uses a four-byte indexed jump
through this table. The code bank is already restored in `src/chipd32.s`.

The typed fields and dispatch order agree with the
[pinned Watcom source](https://github.com/open-watcom/open-watcom-v2/blob/ea9d6d3f47b163555dc12174dd367316c18a168b/bld/clib/fpu/a/chipd32.asm#L182-L255).
Its license and Intel notice are preserved in the assembly source. The complete
stored span has SHA-256
`dad083a53323388fba322530d8d1fb64f11e9330367e81c381e2c2f37dda94e4`.
All 64 pointer sites, targets, flags and record pages match the reference.

## One missing high zero at physical payload EOF

Each target's final offset operand is a logical four-byte code pointer with
only three physical bytes. The LE page supplies the zero high byte. The next
physical file byte belongs to the debug trailer and is never an operand byte.
US and September end in the `__full_io_exit_` finalizer pointer. EU stores its
init/fini table in full and instead ends in FDIV dispatch case 63.

Source declarations emit the low word and third byte directly from a named
symbol expression. They do not emit a fourth byte and then trim the payload.
The explicit `terminal_implicit_high_zero` registration requires object 3 and
the exact stored extent. The source-span validator derives its stored-size
context from the release registration; manifests cannot supply that derived
context themselves. The relocation checker requires exactly one three-byte
EOF operand, kind 7, flags 16, object-1 target and a zero high target byte.
Reference-backed validation also checks the actual physical payload end.

Ordinary relocation checks still require complete operands. A separate
`terminal_dispatch_targets` data kind permits only the final partial pointer
slot; ordinary dispatch tables retain their complete-slot rules. Tests reject
missing context, misplaced spans, selectors, other target objects, other flags,
nonzero high bytes, one/two-byte reads, emitted fourth bytes, unused annotations
and false physical EOF. No loader target is patched to satisfy a declaration.

## Game PRNG state

`src/game_prng_state.asm` declares `_randA`, `_randB`, and `_randC` as dwords
initialized to 0, `0x11111111`, and `0x01010101`. The restored `InitRandom`
routine writes these same values. All three 12-byte initialized ranges match
SHA-256 `3b6bb01142ef960bbc3ec109c209769a7915a12b5b3f286d3ba228969d8deb98`.
These fields have no relocation operands. This is separate from the
[MACT random table](APOGEE-RANDOM.md).

All contributions on this page are data. They earn no instruction-restoration
credit. The complete build still uses unrestored reference payload and a raw
DOS stub; C code conversion has not begun.
