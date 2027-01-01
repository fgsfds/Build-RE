# Restoration research notes

This retry index records reusable findings and unresolved constraints.
Source and [verifier metadata](../tools/verify_control.py) define current flags,
bindings and guards; scratch paths refer to ignored local evidence. Follow the
[documentation rules](../../AGENTS.md#documentation-rules) and keep current coverage
and ETA in [restoration status](C-RESTORATION-PROGRESS.md).

## Reusable compiler and verifier findings

- Watcom 10.0b reproduces Apogee 1.1 with the
  [per-file options](../src/conventional/audio.mak). GUS and GUSMIDI
  need default packing with `/d2`. A 32-bit DMA buffer size argument
  shortens GUSMIDI by one byte. Preserve the unsigned 16-bit width.
  Compare resolved external symbols in GUS. Debug names can reorder
  EXTDEF records. The [link trial](CONVENTIONAL.md) separates confirmed
  DATA gaps from instructions and operands.

- The original Watcom C32 11.0 with `/5r /s /orb /bt=dos` reproduces
  both complete [Build C objects](BUILD110.md), including the shared
  returns. The ENGINE and CACHE1D constraints below apply to the bundled
  compiler or the separate 11.0c profile.
- With the bundled compiler, `mc_validate_heap` matches using a packed 14-byte
  heap entry with a 16:32 far block pointer and `/of+ /os /zp1`. The compiler
  supplies DS for the near allocation address. For `mc_checked_format`,
  use `/of+ /zp1 /5r /oxs` to reproduce the original scheduling.

- `B` means Watcom 10.5 `/4r /s /or`; `P` adds `/of+ /5r /otexan /zp1`.
  Check production overrides: ENGINE often prefers B; `/os` helps MemCheck
  and prevents constant hoisting in A's mode setters.
  For the checked formatter use the stack cdecl signature and keep the
  checked length in ESI across the slow-mode predicate. The bootstrap
  reset uses the default frame choice with `/os /zp1 /zgp`.
- For MemCheck, also try `/4r /s /of /os /zp1`
  with instruction reordering omitted. Use `C_NO_REORDER` for whole units
  that verify this way. `/zgp` keeps GS fixed across calls and avoids extra
  PUSH/POP pairs. For `mc_log_summary`, `/ol` produces the separate loop
  counter for the bit index. The caller preserves EBX. An assignment in
  the short-circuit test materializes the intermediate integer in
  `mc_is_active` and `mc_is_logging`. In `mc_is_checking` place the
  zero assignment after the success return and rejoin the test.
- Pinned Watcom rejects `long long`, `__int64`, `__inline`, `_inline`, `/ob`,
  `/or-` and `/ol-`. Static helpers can remain out of line even with `/oe=100`.
  Ordinary 32-bit decompositions can model bounded wide arithmetic; qualify
  their generated code separately.
- Plain `char` is unsigned; `long`/`int` are 32-bit, but swapping their source
  declarations can still change output. B return-only int variants in getangle,
  drawmasks and loadpics leave CODE/fixups/externals identical
  (`work/engine-return-type-probe/`). Match narrow formals/results: AX-only
  results must not become full-EAX Boolean values. E1121 can indicate a result
  type/register mismatch. Bare `#pragma aux` can reset cdecl/Pascal conventions;
  preserve them explicitly. ES in the attempted clobber list was rejected.
- Derive clobbers from native save/restore paths, including shared epilogues.
  Do not infer them from argument count. Empty register identities emit no
  instructions but still need accurate widths/clobbers. Extra constraints or
  blanket volatility often worsen allocation; retain only measured benefits.
- Short reads can use DWORD `field-2` plus SAR 16; a narrow load changes LE
  targets. Wide views also recover stack parameters (`rotatepoint`); compare
  ordinary/volatile forms in the full routine, since tiny probes do not predict
  allocation. Preserve native short stores.
- The level and network buffers use Build's `clearbufbyte` for byte counts
  and `clearbuf` for dword counts. See [bufclear.h](../src/bufclear.h) and
  the [Build definitions](../src/build/pragmas.h). Preserve the full fill
  word, including `0x01010101` for player flags. Keep the two final FIFO
  clears as dword operations. The byte helper contains its own REP STOSD.
  Measure the entire expansion once. For copies, preserve the original
  direction and padded counts when the ranges can overlap.
- `/or` shares returns across functions. Keep shared compilation units or use
  verified discarded context with frozen hashes/public placements/fixups.
  Never move reachable interior entries or label the whole source span pure C
  merely because its remaining assembly is held in guards.
- Guard preimages must remain unique after replacements: use
  `find(pattern, first+1)`, not `bytes.count`. Count frame permutations exactly
  and retain full operand-copy/fold identities; follow the
  [exact checks](RESTORATION-WORKFLOW.md#project-checks).
- Object-1 offsets use base `0x10000`; cross-object E8 has a zero disk
  displacement and kind-8 LE target. NASM fixup bytes can look like labels:
  verify jump-table targets/alignment. Confirm imported CODE registration and
  pinned-byte transfer; a hash pass can still use an old object.
- Guards do not validate algorithms or names: audit Deer behavior, debug
  metadata, callback order and fatal-helper continuations independently.
  Avoid generic whitespace formatting over C literals/comments.

## ABI and layout reference

| Interface/layout | Confirmed detail |
| --- | --- |
| Native read/lseek/write | Modify EAX/EBX/EDX; preserve ECX/ESI/EDI/EBP. Narrow declarations can reuse stale outgoing arguments (two-call probe: 25 vs correct 29 bytes). |
| Native open/close/strlen; printer `0x5ac04`; formatter `0x5d8cc` | EAX-only clobber. Preserve stack cdecl for open/variadic calls. Do not apply this to unrelated debug wrappers or stdio helpers. |
| Native strcpy `0x61e18` | EAX return and EDX clobber; restores destination EAX and saves ECX, leaving other general registers unchanged. |
| Checked memcpy `0x61e3b` | EAX-only clobber: restores source/size after tracing; raw backend preserves EDX/EBX, trace leave restores other registers. |
| Engine containment/sector update | inside/updatesector modify EAX/EBX/EDX; setsprite also ECX. kopen4load modifies EAX/EDX; keepaway only EAX/EBX. |
| Renderer palette setters | setpalookupaddress/fixtransluscence preserve all general registers; object 4 offsets 320/1344. |
| Deer records | Player 1,571 (`0x623`), sprite 44, sector 40, wall 32, hit state 71, input 10 bytes. Check actual member offsets in production types. |
| Packed metadata | Sound record 13 bytes (count +9); score slot 15 bytes although copy writes four score bytes plus three initials. |
| DPMI | Registers 28, segments 12, memory info 48 bytes. FP_SEG uses original far-pointer pragma, not direct __segment casts. |
| MemCheck | Descriptor 22 bytes, stack reservation 24; filename/line +14/+18. Register snapshot 48 bytes; volatile EFLAGS member only. |

## Game, configuration and sound

- **Gravis patch loading**. Watcom 10.5 with `/5r /s /of+ /otxan /zl /d1`
  matches the [three surrounding procedures](../src/audio/gf1patch.c).
  In the 1,172-byte `gf1_load_patch`, clearing each waveform address
  with `(wave++)->address = 0` puts the DRAM address at `[ebp-0x10]`.
  Preserve the word comparison and the packed 47-byte layer and 96-byte
  sample headers. Following [LameDuke's stack layout analysis](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/docs/CG95.md),
  replay the Watcom 10.5 temporary sort before trying declaration orders.
  The waveform cursor is a compiler temporary. Adding or removing one
  temporary cannot exchange just the cursor and the layer limit. The
  compiler still swaps EBP-3Ch and EBP-34h at 15 accesses. The exact
  linker checks both layouts in [GF1FRAME](../src/audio/gf1frame.asm)
  before selecting 15 complete MOVs. All 1,555 bytes and 41 ordered
  fields match. The 45 guarded bytes remain outside the C total.
  WLINK still uses the original GF1PATCH member.

- **Gravis note-on**. Watcom 10.5 now matches the complete
  [GF1NOTE member](../src/audio/gf1note.c) for the exact build and
  WLINK. Keep the four-element voice array and reuse the layer counter
  for both passes. For each balance choice and the first envelope rate,
  clear a dword and store the low byte through an unsigned character
  pointer. The detune product has already been consumed when channel
  balance reuses its accumulator. These lifetimes and the declaration
  order remove the frame differences. All 9,268 CODE bytes and 522
  ordered fields match. The 16-byte vibrato table remains data.

- **MemCheck stack diagnostics** now compile without guards. The stack base
  uses a far pointer to `main` for the `%Fp` conversion. Pass the format, context
  and stack metric separately to `mc_report` for the shared 12-byte cleanup.
  `mc_bootstrap_reset` starts after a 16-byte data prefix. Binding nheapwal as
  an absolute offset added an erroneous `0x10000`.
- **Interpolation/configuration**: upstream assignment order and P removed
  early registration/sector-predicate guards. Config defaults needed the
  measured packed aggregate. For mouse, joystick and gamepad setup bind
  the fill byte in EDX. A local player index in ECX preserves the writer's
  aim-byte load. The reader needs LOAD_SCRIPT EAX-only and destination/source
  append-extension order. Constraining the name option index in EDX can
  shift the map option register allocation and the switch table. Check
  both calls and all six dispatch targets together.
- **Angle differences** use the short return type from the Rides Again
  callers and the shared Build `klabs`. Changing the return type alone leaves
  an incompatible explicit EAX result contract. Use the default short ABI
  with `/of+`. The six inline bytes begin at offset 21.
- **Sound panning**. Empty BX and EDX constraints on the sprite index
  test and the divider input can reproduce all instructions and LE
  operands. With the locals ordered as distance, cy, sz, sy, sx, cz, cx,
  nine stack displacements still differ. Check the lifetimes of cy,
  the line-of-sight Z adjustment and sz together. Keep the existing
  divider guard until the whole routine matches.
- **Playback sound**. Preserve the promoted start pitch in an int for both
  the `klabs` difference and the ascending case. Keep the FX callback
  unsigned long. The DX, DI and EBX constraints emit no instructions.
  Two marker builds locate the six inline bytes at offset 167.
  The ambient switch consumes the zone in ECX after the EDX remainder
  expires. Keep the next sprite index in an ordinary int during footstep
  playback. Volatile changes the scheduling of the trace arguments.
- **Positional sound**: explicit EAX-only klabs contract avoids GS saves and
  restores frame size; pointer/volatile pitch probes were worse. Remaining
  targets are AX/DX pitch loads, EDX index and single owner-count read. Preserve
  original CX pitch reuse before visibility/angle work. Test the owner count
  against `SOUND_VOICES - 1` to retain the original signed branch. The
  shared sector record places lotag at offset 34 from the Build base.
- **Level and player reset**. Keep the signed player index in ESI for
  prelevel setup and pass the mode parameter directly. In `reset_pre_stats`,
  test `spriteqamount` directly in the loop. Watcom supplies both extra
  stores. Set the camera sprite and earthquake time before clearing the
  temporary wall pointer, then reset the other camera and parallax type.
  Use volatile `totalclock` with ordinary `ototalclock` and `lockclock` for
  both timer resets. In the separate player reset function the zero
  locals and empty AH, BL and ECX constraints still affect allocation.
- **Entry/cache helpers**. For sprite tiles 6658 through 6836, keep the
  bit index in CL so the byte offset shifts first. For level tiles keep
  the short tile argument in AX and preserve the repeated wall tile
  check. `enter_level` needs nested conditions and the connection index
  in EBX. The normal and error paths use filename strides of 7 and 8.
  `work/level-cache-probe/`, `work/entry-state-probe/`, `work/fifo-probe/`.
- **Remaps/player spawn**: read_game_file modifies three caller registers,
  make_lookup four. debug_copy must allow ECX modification; narrower exact
  lists broke resetpspritevars allocation. `work/entry-helpers-probe/`,
  `work/player-spawn-probe/`.
- **Display/view**: fog needs signed-char RGB; text shade stays plain char.
  Inventory returns short. get_zs_of_slope's first formal is full-width.
  The three diagnostic displays use the same MemCheck, sprintf and Build
  calls. Pass both colors in full registers. In tics keep the frame slot
  in EAX and the tick difference in EBX before loading ECX for the
  background color. The cache display shares Build's 12-byte record,
  including the handle pointer before the length.
  In the chase camera, declare Build's getangle with its full integer
  return type and assign the result to a local short. The narrowing
  changes Watcom's temporary allocation and restores all 15 stack
  operands. The complete routine uses the shared player, sprite and
  wall declarations.
- **EGS/spawn/animation**: EGS caller is int insert_sprite(int,int), modify
  EAX/ECX/EDX. Spawn's local short j=source declared last fixes stack slots;
  SI/self-ABI hints regress. Animation needs separate short daang, cstat's sign
  bit and slope-based shadow filter; remaining guards are frame displacements.
  `work/spawn-probe/`, `work/animation-probe/`.
- **Startup/main/playback**: retain unused argc/argv formals in defaults,
  three CONTROL_Startup arguments and original readiness loop. Main needs
  volatile clock/keys and only argv-in-ESI identity. Playback's foundemo=0
  belongs inside RECHECK after pub/pus setup; outside it loop optimization
  deletes demo branches. A void copy interface changes allocation.
  `work/startup-probe/`, `work/main-probe/`, `work/playback-probe/`.
- **Prediction and replay**. Keep the floor ahead and the floor difference
  at function scope. Compute the difference before comparing sectors.
  During landing, compute the target Z first and halve its difference
  from the predicted Z in a second statement. Together these reproduce
  the entry registers and slope temporaries across all 4,528 bytes.
  Correction uses the same player record and prediction history.
  `work/dec25/gtest857`. For `do_move_things` preserve the toggle byte,
  hunting callbacks and `process_input` at `0x2a0f0`. The copy helper
  preserves EAX. `work/tick-probe/`.
- **Lexer/vertical movement**: P resolved old get_global_z draft failures;
  its two extra historical bytes were alignment. translate_number needs long
  i/l. In get_label, accumulate the final byte index before constraining the
  table base to EAX. All 160 bytes and eight LE sites now match directly.
  `work/lexer-probe/`.
- **Steering/movement/collision**: WindDir is long; unsigned division is an
  invalid negative-velocity shortcut. wall_normal requires X/Y snapshot order;
  random_spot uses volatile pointer locals to preserve all three homes.
  Preserve original pointer
  comparisons and sector-as-Z call. `work/actor-move-probe/`,
  `work/actor-move-final/`, `work/diagnostics-probe/`.
- **Hunting audio/input**: keep gunfire fallthrough, sound-99's read of
  sound_sizes[98] and ambient bound >500. AX/DX/BX identities must be narrow;
  full-width constraints add extensions. Static footstep classifiers stay
  out of line; volatile saved-next index and separate aliases improve lifetime.
  Sound loader needs count-before-list and list_si(list)+1. Hidden key action
  is not population randomization. Sprite initialization keeps the deletion
  zero across calls and saves the repeat in a volatile byte. For tiles 4260
  and 6658 keep the first range in EAX and the second percentage in EDX.
  This leaves EDI available for the width reload while ESI holds tile area.
  An ordinary signed width gives the exact 1,450 bytes and 87 LE fields.
  `work/hunt-audio-probe/`.
- **Exit/text/overlay**: shutdown needs volatile final text read, not ESI-only
  hints. Text entry needs volatile keys and keypad Enter index 104. Overlay
  consumes display_weapon(short view_player), not a pointer. Invented clobbers
  were worse. `work/exit-overlay-probe/`.

## Networking, menus and script execution

- **Shared networking returns**: quit_wait owns `0x11fa5`, also reached by
  get_packets and game_input_timer. Keep gametext/gametext2 together for
  the same optimizer sharing reason. `work/packet-probe/`, `work/text-probe/`.
- **Input timer**. Compile the actual quit loop, packet receiver and
  input timer in that order. Watcom places their entries at offsets
  0, 140 and 4,056. The original 7,931-byte unit preserves both short
  receiver returns and all nine near timer returns to `0x11fa5`.
  Keep the signed packet length and Build copy, absolute-value and sign
  helpers. The artificial prefix and return fixups are retired.
  `work/dec25/gtest487/`.
- **Packet receiver**. Include the actual quit loop and its alignment byte.
  The link check fixes both short branches at `0x11fa5`. Following
  [Fate's receiver](https://github.com/fgsfds/Fate-RE/blob/41e01fd28bf5d28f2117b3dfdebde5ec299627f7/src/fate/receive_packets.c),
  a compiler barrier keeps the master checksum byte store before the head
  increment. The transport returns a short in AX. Model the register
  result at the call site and narrow immediately to signed short. Using
  a short-returning declaration directly in the receiver moved its stack
  slots and changed register allocation in several switch cases. The
  complete 3,915-byte body now matches without guards. Check all seven
  inline Build copies in the raw object. `work/dec25/gtest486/`.
- **Menu dispatcher**. The caller consumes the signed low word of the
  integer returned by probe. Keep volume at function scope and the second
  stage choice local to menu 115. Preserve the order of the two stage
  resets (stage then clear, on then stage). Promoting the brightness
  argument and sharing the player and user records recover the original
  loads and all four switch tables. Bind the multiplayer count to EDI
  before the clock reset. In menu 110 only the two choices with angle 16
  need the banner and angle constraints. Watcom then preserves both menu
  centers and the volume slot across the full dispatcher.
- **Cursor and menu animation**. Compute both clip bounds for the first
  full-size marker together. Reload them after drawing it. This recovers
  the complete cursor routine. Keep the shared 40-byte actor, volatile
  clock and separate angle and offset locals. Keep the starting scale and
  angle live in EBX and ECX while loading the scale adjustment in EAX.
  This places both constants and all five actor fields in the original order.
- **Script loading/parser**: preserve warning/error polling's opposite polarity,
  diagnostic source lines, RRRA copy tests, no-op opcode 122 and 147-keyword/
  34-startup-setting selection. The translator returns a full int even though
  the dispatcher uses only its low byte. Keep the shared declaration in
  [lexer.h](../src/lexer.h) to reproduce the startup loop.
- **Runtime interpreter**. A 56-byte helper precedes six tables. Extraction
  rebases 185 internal operands (179 cases and six table bases). The linker
  adjusts the compiler's case destinations as handlers change size. Keep
  corrections inside handlers and check every destination against the LE
  records. In opcode 136 only step 2 spawns a minion. Steps 1 and 3 go to
  the shared exit and step 4 activates tag 666. Keeping both random turns
  in EAX in opcode 133 also reproduces the inventory store in opcode 48.
  Volatile pointer aliases can disable conditional-helper inlining.
  `/oe=100` does not restore it. Explicit identity-checked copies recover CSE'd
  loads. Keep the sector in 90 at function scope. All four corner probes
  share one address. Keep the space key volatile.
  In opcode 2 a volatile read of the weapon argument makes Watcom load
  the signed short before computing the player address. The player index
  and base relocations now arrive in place. Only the three-byte MOVSX
  still needs a different source register at that call.
  In opcode 42 read the Y coordinate through a volatile pointer. Watcom
  then loads X, calls updatesector and reloads the player index in order,
  with no duplicate or copied operand. The sector address and Y load
  still need a 27-to-26-byte register change. Keep the switch targets
  after that sequence in sync with the one-byte shift.
  Opcode 51 uses EDX
  first for the actor height test and later for the player's sprite index.
  Reading the actor's X through a volatile pointer preserves the two angle
  calls and the jump to their common tail. The remaining
  [register choices](../src/script_facing.asm) keep both signed
  bounds exclusive and preserve all nine player operands. Try changing the
  lifetime of the two player offsets without changing the angle arguments.
  In 75 compare the script operand first for
  steroids, holoduke and first aid. Keep separate corrections on either
  side of the return before 23. In 45, scope the hit sprite index to the
  distance checks after choosing the clip distance and angle. In 115,
  declare the marker sprite index before the tags. Keep the sector index
  immediately after the low tag. Together these lifetimes put all five
  accesses in their original slots. Both signed sector loads begin two
  bytes before the low word of the sector index.
  In 14 the volatile color store keeps the first script load in place.
  An extra register constraint there also changes earlier handlers.
  Preserve the width of `sphit` in 16. Pass the full operand to the mail
  and paper helpers, and a short to the money helper. In 48 advance
  `insptr` before reading the previous operand. Retain the promoted
  sector argument for `changespritesect`. A short prototype changes
  allocation in 17 handlers. With the 56-byte helper removed the body
  has its original size, so branches to the shared exit need fewer
  corrections.
- **Actor movement**. Keep `hitag` signed through its -1 test in `move_actor`.
  The projected x coordinate lives in EBX across the second division by 768.
  Constrain the final classification test in DI, leave the AX return from
  `badguy` alone, and read the collision result through the short `movflag`
  assignment. This matches all stack offsets. As in
  [Fate's dispatcher](https://github.com/fgsfds/Fate-RE/blob/12db1f84935f9427df704fd35df48f1f8578b3f6/src/fate/actor_dispatch.c),
  use shared sprite records. Deer needs signed sprite and sector shades.
  Keep the player sprite in ESI through the ceiling clamp. Passing a typed
  sector pointer to the shared trace tail keeps the original velocity and
  recovery paths in C. Two choices remain in
  [the layout guards](../src/move_actor_layout.asm). The 7280 jump indexes
  the sine table through EAX. Player damping spills Y to the bottom of the
  active frame. Both paths retain all five FLAT operands. The twelve branches
  crossing these blocks keep their original widths. Look for a lifetime
  change that preserves both register choices and the shared trace tail.
- **Sprite animation**. Shared movement and settings records reproduce
  the control flow and the entire seven-way switch. The short sector
  index, frame calculation and shadow height still participate in two
  three-slot cycles. Test stack lifetimes before changing instruction
  selection. The verifier counts all 22 affected instructions.
  `work/dec25/gtest683/v0.c`.
- **Spawning**. Keep the low word of the incoming actor in ESI before
  saving the tile. Declare the ejected shell angle before its player index
  and reuse the integer scratch local for the palette index and random bit.
  This lets Watcom emit all 2,132 bytes, including the two incoming moves.
- **Actor steering**. Use the shared hit and sprite records. Calculate Y
  before X for the player's last visible position. As in
  [Fate's actor update](https://github.com/fgsfds/Fate-RE/blob/44ba3023061464d2ef8d377a65731e6a9ed88320/src/fate/actor_common.c),
  constrain the live coordinate values individually. Keep the word returned
  by the angle search in AX for the full register copy to EDX. Only DX is
  stored. Both six-byte absolute-value operations remain inline assembly.
- **Actor helpers/map**. The rotation helper receives EAX/EDX/EBX/ECX
  and a promoted stack angle. Read X from `0xbac90` and Y from `0xb8c90`
  for the original independent loads.
- **Overhead map**. Keep the declaration order from Rides Again's
  `menus3.c` and the same projection coordinates in each pass. Deer
  adds a separate short status-1 index. Initialize its next link inside
  the loop before reusing the index for the tile. Seed the shared scale
  with one before adding the sprite repeat. Folding that one into the
  expression changes register allocation even in the earlier wall pass.
  With these lifetimes Watcom emits all 4,191 bytes directly, including
  416 bytes of inline helpers. The two user settings share the `_ud`
  symbol at offsets 6 and `0x5db`.
- **Player input and movement**. Input now compiles without corrections.
  Preserve the volatile keyboard array and the boolean key macro. A direct
  zero test loses the original `SETE`. Compare the player height to the last
  height in that order. The button declarations determine which values
  spill when Watcom shares the sine index. All 1,786 bytes and 146 sites
  match, including four inline `mulscale9` operations.
  Movement shares the packet, user settings and player records. Keep the
  traced pointer in ECX, the standing height in the outer scope, both sector
  checks and the discarded wall comparison. The sprite and player indices
  stay live across the sound and bait calls. All 61 relocation sites and
  instruction choices match. Keep the signed turn sample local to the
  sign test. Assign the coordinate pointers on the first clipmove call
  and reuse them when the sector hitag is 2002. Move all three coordinate
  pointer declarations to the function scope. Declare X before the loop
  variables, Z before the sector tags and Y after the floor hit code.
  The declarations restore the standing height and clipmove spills and
  place both sector values in their original slots. All 4,907 bytes now
  compile without frame corrections, with 61 relocation sites and 32
  relative calls. Use unsigned products for
  wrapped velocity and squared distance, and double the signed turn
  by multiplication to avoid shifting a negative value.

## Hunting and runtime support

- **Trophies and scores**. The 91-byte file contains four 32-bit best
  scores followed by five 15-byte records. Copy only the score and the
  three initials in each record. Keep separate close calls on read error
  and success, a volatile clock in the ranking code and independent
  returns for the summary messages. The key translator needs volatile
  `last_scan`. Index sprites directly to preserve field relocation targets.
  Multiply the two repeat fields before dispatch and divide by 40 only
  for tiles 5635 and 4260. The sprite index is a short. Recording a hit
  and computing a random fraction both clobber EDX. See `src/trophy.h`.
- **Scope and arrows**. Update the shared dimensions and offset directly.
  Check the mask and framebuffer before caching their pointers. Add the row
  pitch before the inner index when sampling the framebuffer. For arrow
  velocity store the horizon difference in a short before adding one and
  shifting by nine. The sprite insertion call at `0x40d50` preserves EBX.
- **Weapons/tracks**. Reload writes frame.next (+16), not duration. Keep
  unsigned rifle vs signed shotgun sector backups, all nine pellet cases,
  pistol RNG mask 0x2000 and bow equal-state return. Pistol, bow and
  shotgun drawing match with frame coordinates loaded before adding
  the bob offsets and converting to 16.16. Keep a local frame index for
  the rifle and read its tile before the two offsets. The rifle and
  shotgun state setters return the requested state on equality and read
  the current state directly. The pistol returns the current state on
  equality and switches on a saved copy after checking the clock. See
  `src/weapons.h` and `src/hunt.h` for the shared layouts and calls.
  In `fire_hunt_rifle` and `fire_hunt_pistol` check the player pointer before
  assigning the local. Keep the sector loops separate. For the rifle, declare
  the hit wall before the sprite and sector, group only dz and dx, and
  compare the restore count in ECX. Watcom places dx at EBP-28h and dz at
  EBP-30h and emits the complete 722-byte routine. The pistol compares
  both signed sector counts in ECX. Join the spread paths with the
  vertical offset in EBX, add two to the horizontal angle in EDX, then
  move the vertical offset to EAX. Keeping the origin and hit coordinates
  in separate triples lets Watcom emit all 800 bytes directly.
  For `fire_hunt_shotgun`, keep the pellet counter in the outer loop and
  bind the switch index to ECX. The nine table entries, CS dispatch and
  all nine spread paths now compile at their original offsets. The table
  contributes 36 data bytes. The two ceiling loops use signed indices.
  Group the long-lived locals as in
  [Fate's Watcom notes](https://github.com/fgsfds/Fate-RE/blob/44d8dad39728b8d4d833581ecb2d16896b86dff4/docs/WATCOM-IDIOMS.md#stack-layout-across-a-whole-routine).
  Load the player height offset before posy and use a separate index
  to restore the ceilings. Pair the two horizontal spreads and keep
  fromx with dz. Watcom then uses EDX for the offset and emits the
  entire 1,412-byte routine, including the table.
  Snow starts at status 801. Give `inside` the full sector index in EBX
  and allow EAX, EBX and EDX to change. Keep the next link, index, Z
  and viewed player together and the new X and Y in EDI and ESI across
  the sector search. A short sector argument changes the loop body.
  Both track aging loops test the first index before entering a do/while
  loop. Both slope checks take a short index and expand Build klabs
  once. Track creation and deer
  droppings use ordinary sprite pointers with the tile branch before the
  remaining stores. For deer droppings declare the drop index before the
  four range outputs and the angle after them to match the stack frame.
  `work/hunt-actions-probe/`, `work/hunt-weapons-probe/`, `work/hunt-tracks-probe/`.
  For boar droppings keep both short locals ahead of the four range
  outputs. The redundant level check selects tile 983 in both cases.
  Keep the level in EBX and the incremented drop count in ECX.
- **Range movement**. Keep the signed remainder as an integer and narrow
  the sum to a short. Watcom then emits the move and add for the speed
  helper and both inlined uses. Group the saved position in one structure,
  write X, Y and Z in order, and put the velocity before the sine table
  lookup in the product to recover the original stack and register order.
- **Range scoring**. Handle tile 1076 with its own scoring calls and return.
  Keep separate 7110 and 7111 cases. These choices let Watcom reproduce
  both the score increments and the byte stores to the sprite flags.
  The two adjacent five-entry tables precede one public. Matching-decomp
  2.5.225 does not infer both with automatic switch detection. As in
  [Fate's renderer checks](https://github.com/fgsfds/Fate-RE/blob/0469d1eebf97b7ba834a68067f9d66738e719351/experiments/conventional/check_render.py),
  verify the indexed jumps and local destinations before linking. Deer
  uses table bases 0 and 20 and starts the function at byte 40.
- **World/projectiles/map**. Keep unwrapped wind tests and unsigned timers.
  Wide or pointer formals change original targets. Direct updates to the
  clock counters and range score globals match. For moving arrows save
  the next link first. Sign-extend the sprite index in EAX. Carry the
  masked hit index through the trophy call in EBX and pass it in EAX
  to the range target. The arrow notice target is `0x5a250`. Keep direct wall
  coordinates in the hunting map. Reuse the two wall X endpoints as the
  projected X and Y of each marker, in both the sprite and player passes.
  Declare width before height and compute the local vertical center inside
  the sprite match. These choices recover the original stack offsets without
  register hints. Keep the two `mulscale16` and eight `dmulscale16`
  expansions separate from the C count. Signed short abs must preserve -32768.
  `work/hunt-world-probe/`,
  `work/hunt-map-scope-probe/`,
  `work/hunt-projectiles-probe/`, `work/hunt-map-hit-probe/`.
- **Hunting status and wind**. The score flash and status word both use
  `status_flags` at object 3 offset 0xab08. Kill registration, display
  and reset share an ordinary short `kill_icon`. Pass the previous frame
  count to `store_slot(3, status_frames++)` in EDX. Keep a short wind angle
  and mask it with 2047 after the random adjustment. Both wind tests use
  short indices and Build klabs. The sprite test takes the standard Watcom
  two-register convention. A preserve-EDX declaration adds a push and pop.
  In the decoy display use a level switch and initialize the X coordinate
  inside the positive-count path.
- **Interpolation**. In the removal loop keep the target in EAX until the
  count load, then spill it. Read the fixed count again in the loop setup.
  Constrain the final count store to ECX. Introducing a volatile fixed
  count or forcing the entry count into ECX changes the instruction order.
- **Feedback/bait/mirrors**. Feedback uses seven distinct aliases for nine
  source calls to retain seven emitted calls. One or nine aliases merge or
  add calls. Test the high bits directly on the flags word. Compile the
  update and flag entries together at offsets 0 and 548 to preserve the
  internal alignment. In bait selection, keep the scent and fallback distances
  local to their own branches. Compute the selected angle as a short.
  All six Build klabs expansions are measured separately from compiled C.
  In the bait update, use separate links for the two status lists. Keep
  the grounded sprite pointer local to the first pass. Test the bobbing
  phase against 32 before advancing it. Save the floor result before
  changing sprite status and retain the original landing threshold.
  For throws, check the player pointer before assigning the local, keep
  each velocity in its own block and expand the factor of five as a
  fourfold term plus the original value. An empty EDX constraint keeps
  the single original spill on the Y velocity.
  Deer mirrors floor tile 7059. Keep the visibility test as
  `(gotpic[7059 >> 3] & 8) <= 0`. Testing equality changes the load and
  the frame. Declare `bottom` before the distance locals. In the
  [mirror renderer](../src/render_hunt_mirrors.c), local pointers to
  volatile longs preserve both reads of `frameplace` and both samples
  of Build's `numframes`. [nextpage](../src/build/engine.c) increments
  that counter at object three offset `0x216f64`. The game clock
  `lockclock` is a separate variable at `0xbd764`.
  Use ordinary globals for mirror_count and numsectors in initialization
  and clear the count before both tile dimensions. `work/hunt-status-probe/`,
  `work/hunt-bait-probe/`.
- **CD and DPMI**. Follow [Fate's FP_SEG convention](https://github.com/fgsfds/Fate-RE/blob/b71c1dcd8af8b49cbbb0dbd6dcaab8533cb1babd/src/fate/cd_audio.c)
  from Watcom's I86.H. The far pointer arrives in EAX and DX. Preserve
  the DX result and use `/zgp` in the CD interrupt unit to keep GS fixed.
  Explicit `modify exact []` folds the store into a DS operand. Both sets of
  callers now use [dpmireg.h](../src/dpmireg.h). The CD code preserves ECX
  across int386. Keep size+16 rounding, the EDX free selector and the
  MSCDEX drive in ECX. Callback offset `0x4a2f0` means logical `0x5a2f0`.
- **MemCheck string copy**. The entry at `0x5a6fa` follows the CD code
  and calls Watcom's strcpy at `0x62682`. The setup arguments are the
  source file, line and destination capacity. Check the source role and
  include the terminating byte in the buffer length. Use `/of+ /os /zgp`
  to recover the two memory pushes and the original prologue.
- **Handle store/tree**. Use `/4r /s /of+ /os /ol /oa /zp1` without `/or`
  for the node and record pools. See `src/handles.h` for the packed layouts.
  Compiling all seven node entries together recovers the shared failure
  path at `0x8a98e` and both returns. The free-list scan needs a pre-test
  loop to keep the node in EBX. A local 16-bit free offset and the source
  pointer in the load path let Watcom match the record copies.
  The nine record entries share the allocation failure at `0x8a3f9`
  and three return paths. Initialize the empty ring's upper and lower
  bounds with one chained assignment. Separate stores swap EAX and EDX
  for the lifetime of the allocated block.
  The four traversal entries share returns at `0x89f74` and `0x89f78`.
  Include the descending path shift in the insertion unit. Without it
  Watcom chooses the opposite owner for the shared return at `0x8637e`.
  The five insertion entries match with the split depth passed as an
  int and accessed as a short. The declaration order controls the stack
  positions of the incoming slot, word width and promoted fields.
  Preserve negative search slots, split 54 and 24/30, widths 2/3 and
  the context tail at `0x8a1d1`. The search matches with short width,
  limit and depth in that order after the other short locals. Separate
  the two status tests and step through the selected half with a `for`
  loop. Word copies match with a post-decrement count.
  The four deletion entries compile together in 1,213 bytes. Preserve
  the separate right and left word counts and the order of the six
  spilled shorts. Reuse the current slot for the right count after
  removal. Prefer the right sibling and restore the parent slot on a
  left merge. Both cases remove the separator at the parent level.
  The final jump from the root shrink at 0x869e5 targets the shared
  return at 0x86949.
  `work/handle-runtime-probe/`, `work/handle-storage-probe/`,
  `work/handle-mutation-probe/`.
- **MemCheck diagnostics/heap/tree**: use Pascal auxiliary convention, original
  far pointers and zero-argument context builder `0x6398f`; preceding pushes
  belong to the enclosing variadic call. Preserve unsigned range/overflow,
  signed overlap, zero-length exceptions, -6 sentinel and callback order.
  Search Heap/Permit Code Writes are DATA `0xd430`/`0x14860`; reversing their
  names hid a semantic error. Whole-snapshot volatility adds MOV/PUSH pairs;
  only EFLAGS needs it. Byte operation locals and volatile operation-name
  parameters regress. `work/memcheck-settings-probe/`,
  `work/memcheck-trace-probe/`, `work/memcheck-heap-probe/`,
  `work/memcheck-tree-probe/`, `work/memcheck-register-probe/`.
- **MemCheck runtime**. The Pascal start routine ends in `ret 12` at
  `0x73cb1`. The exit callback calls `mc_stop_runtime` at `0x73cb4`.
  Use separate flag updates in startup and integer temporaries in the
  shutdown tests. The environment and initializer entries share the return
  at `0x738c4`. Switches preserve the distinction between zero, a sentinel
  and a positive override. The trace setting alone uses 27 instead of 26.
  The stack scan loads its frequency before incrementing the tick. Its
  normal exits reach `0x737dd` and its low-stack path falls through to the
  separately callable dispatcher at `0x73847`. The settings logger needs
  `/ol`, independent loop indices and the checked formatter's EAX clobber.
- **MemCheck shared entries**. Compile both [checking entries](../src/mc_is_checking.c)
  with two static helpers under `/os`. Watcom folds the calls into jumps to
  the common false return at `0x6211c` and suppression check at `0x620fa`.
  Writing out the test twice duplicates 35 bytes. Keep the successful path
  last in the slow entry so all three failures reach the same zero return.
  The log indent and detail entries share a call
  at `0x81745`. Compile printf, write and flush together with `/of /os /zp1`.
  The two local calls target `0x81e58` and the fast exits reuse the return
  at `0x81e04`. The tree read and pointer pairs share short jumps to their
  first member. Three explicit `frame` attributes in the operation unit
  let both preserved wrappers return through the initializer at `0x62158`
  while `mc_leave` stays frameless. Both heap units need `/oa`. Use
  `/zgp` as well on `mc_allocate` and preserve the original overflow
  cleanup path. The `uint8 *` address in `mcblock.h` matters
  for both record lookup and guard adjustment. The range check uses
  pointer subtraction and preserves unsigned end offsets. For the buffer
  validator, keep the signed overlap distance inside the short-circuited
  expression. Its stack overlap helper takes signed -1. The insert and
  remove paths use the default Pascal convention for `mc_raise`. In the
  register allocator a narrower call declaration changes where the
  status survives the callback. For `mc_stack_metric`, an
  explicit local disabled Boolean preserves SETE/MOVZX/TEST and table targets;
  combined flag test shifts targets eight bytes. The operation name has a
  far ABI and a 19-character cap.
- **MemCheck allocation and tracing**. Use `/of+ /os /zp1` without `/or`.
  Add `/zgp` except on `mc_heap_trace`. The null-word tests use a separate
  integer for each first-report check. Keep event zero beside the default
  case in `mc_trace_event` to preserve the unsigned lower bound. In
  `mc_calloc`, keep the 32-bit wrapping product for diagnostics before
  adding both guards. Select the operation as a byte. Both allocation
  wrappers increment the sequence before computing the guarded size.
  Compatibility realloc at `0x827f2` leaves a foreign pointer unhandled.
  Keep its pointer parameter ordinary and the failure flag byte-sized.
  `work/memcheck-report-probe/`, `work/memcheck-compat-probe/`,
  `work/memcheck-metric-probe/`.
- **MemCheck guard lookup**. The range from `0x63b59` through `0x63d5e`
  shares the return at `0x63c17`. With `while (++i != 3)`, separate
  before/after tests, a branch for the lookup key and the invalid-pointer
  case first, both entries have the right size and fixups. The 22-byte
  far copy still loads both selectors before taking the local address.
  Preserve the original order of LEA EBX, MOV ECX,DS and MOV EDX,DS.
  `work/dec25/gtest190/v0.c`.
- **Config reader**. The nine consumers share one verified C string block.
  In `read_setup` the first argument lookup holds the NAME index in EDX
  while MAP keeps it in EAX. Constrain the NAME index and MAP destination.
  Constraining both indices changes the load order. The compiler now
  emits the six switch addends directly.
- **Config chooser**: `/of+ /5r /otexan` matches directly where
  `/of+ /os` needs 315 guarded bytes. Keep
  numfiles=0 and unentered menu/cleanup paths. `work/config-select-probe/`.

## CACHE1D and ENGINE

- **drawalls**: pinned Redneck C and Ghidra decompile cover the 5,197-byte
  Deer span. A standalone candidate is 4,623 bytes; aligned wide_short
  reads fix the first two relocation sites, but code and later fixups diverge.
  Keep original bytes; probe: work/engine-drawalls-probe/.
- **wallmost**: Ghidra shows ordinary narrow loads for heinum; fixed-address
  reads let the 2,459-byte candidate match all 104 LE sites, but 2,528/2,549
  bytes still require guards. Keep original; retry only with Deer-specific
  control-flow/lifetime recovery: work/engine-drawalls-probe/.
- **ceilspritescan**: its Deer entry is 0x4092f, found by matching the pinned
  OMF entry bytes; the reference OMF public offset does not map directly here.
  The candidate is 228/232 bytes and later relocation sites differ. Tune
  register allocation before retrying; same probe directory.
- **VGA modes** and **clear2dscreen** match as one 470-byte unit in the
  [11.0c profile](ENGINE11.md). The bundled compiler emits a different
  branch order, even when the clear body is exactly 98 bytes.
- **setvisualpage**: pinned VES2.H source compiles to 1,918/1,977 bytes, but
  only 494 target bytes align; 75% would need guards. Ghidra raw-span import
  used the recorded base and 61 LE relocations. Probe: work/engine-setvisualpage-probe/.
- **setgamemode**: the Redneck body qualifies over 733 bytes with 418 guarded
  bytes and 33 verified inline bytes. Reuse ENGINE.OBJ CONST strings at object-3
  offsets `0x3ce0`/`0x3d02`; a probe's call audit must preserve LE kind-8
  targets instead of treating them as local calls. `work/setgamemode-probe/`.
- **Watcom 11.0c register use**. The [optional build](ENGINE11.md) matches
  drawline256 and clearallviews with default register use. Keep explicit
  clobbers on those entries for the bundled compiler. Preserve the
  volatile stereo and page declarations in setview and setgamemode
  under 11.0c. The unsigned flat-model FP_OFF conversion in loadpalette
  changes register lifetimes in the palette loop. For the cache routines,
  try the original structured control flow before copying any of the
  bundled compiler's cold-path arrangements.
- **Cache core/I/O**: explicit cold paths improve agecache/kfilelength/kclose.
  kread's reversed local order/native tail gives 43 guarded bytes; klseek's
  unsigned whence branches give 86. Preserve invalid-whence/missing-file
  behavior. Corrected native read/seek clobbers requalified existing guards
  unchanged; score-header copies were corrected too. Cold-return/shared-result
  and score profiles offered no improvement. `work/cache-core-probe/`,
  `work/cache-io-probe/`, `work/native-io-abi-probe/`.
- **suckcache/allocache**: descriptor is 12 bytes. Keep suckcache's oversized
  DWORD forward-copy count. Its C loop needs 301 guarded bytes vs 280 with
  original REP helper. allocache pure C high-product model passes arithmetic
  checks but guards 817 vs selected 655; bulk memcpy's 712-guard result is
  invalid for overlap, legal per-entry memcpy needs 775. Retain forward copy
  and original failure continuations. `work/cache-next-probe/`,
  `work/cache-allocation-probe/`.
- **Archive open/init**: kopen4load keeps 64 handles, unsigned case bytes,
  13-byte prefix comparison, flag 0x200 and exit(0). Explicit file/group phases
  reduce guards to 222. initgroupfile counts failed opens, flags 0x202/0x100,
  signature/truncation and cumulative offsets. Moving initialization after
  count/return and parenthesized allocation tests reduces guards to 155;
  changing fatal-helper continuations is invalid. `work/cache-open-probe/`,
  `work/cache-group-init-probe/`.
- **LZW**: selected B compress/uncompress guards 447/242. Short prefix
  assignment/test plus dictionary byte offsets beat cached prefix/sibling
  pointers. Decoder needs high-half header read, explicit reverse output and
  shared return. Preserve raw/compressed headers, mask correction, padded
  forward DWORD copy, bit stopping and ECX preservation. Initial inline REP
  experiments were worse and were not integrated. `work/cache-lzw-phases-probe/`.
- **Transfers/report**: kdfread/dfread/dfwrite stay together for writer unlock
  tail. Explicit allocation/refill/delta phases reduce guards 1763 -> 1276;
  /ox and /os are worse. Writer uses lock[0] for all allocations; readers use
  distinct locks. Preserve initial zero-count processing. reportandexit /od
  reduces guards 200 -> 174 and must preserve continuation if exit returns.
  `work/cache-transfer-probe/`, `work/cache-report-probe/`.
- **Sprite lists/init**: wide comparisons and normal narrow stores preserve
  target identity. Initialization uses head/next aliases at array-2 only for
  indices 1..length; volatile short destination pointer retains previous-link
  bases. Plain reads improve inserts/deletes but regress change helpers.
  `work/engine-sprite-lists-probe/`, `work/engine-sprite-init-probe/`,
  `work/engine-sprite-wide-opt-probe/`.
- **Walls/placement**: wide high-half reads preserve point2/sector targets.
  Explicit search tails/field-read order help lastwall/sectorofwall; plain
  wide reads help loopnumofsector, setsprite and inside. Bit-field views,
  extra cold tails and broad profile probes did not improve the selected
  output. `work/engine-wall-query-probe/`, `work/engine-wide-load-research/`,
  `work/engine-placement-probe/`.
- **Collision/cleanup**: clipinsidebox/line need original wide point2 reads
  and unsigned product ties; explicit front/back phases help. uninitengine
  keeps native open-resource conditions/order. `work/engine-helper-probe/`.
- **Board I/O**: preserve byte-255 filename marker, promoted group-open flag,
  mapversion=7 on open failure and unsupported-version return without close.
  Packed count/sprite high-half views and explicit 44-byte writer addressing
  reduce guards to 199/68 under B. Local-short/cold-marker layouts were worse.
  Save opens cdecl with flags 0x261/mode 0x80. `work/engine-board-probe/`.
- **Palette search**: initializer /os guards 439; getclosestcol /5r /otexan
  guards 395. Narrow `k`/`retcol` variants exact-link only with 426/418 guarded
  bytes; explicit minimum locals also regress. Fast initializer profiles
  reassociate distance-table targets and fail qualification. Keep unsigned
  palette/head bytes, signed next links, border offset 73 and swapped neighbor
  slots 13/26. `work/engine-color-probe/`.
- **VBE_getPalette** shares its return with loadvoxel at 0x336a0. The success
  path at 0x336a1 jumps back to its epilogue. Compare the entire 137-byte
  context through 0x336a7. Watcom 10.5 with the loop condition at the top
  matched all LE sites but placed success before the shared return.
  The [11.0c profile](ENGINE11.md) preserves the registered one-byte
  loadvoxel_ overlay within the exact palette pair.
- **Stereo handler install** reproduces all 284 bytes in the 11.0c profile
  with the far-pointer register view in src/enginera/stereo_install.c.
  The second interrupt handler shares code with the first. Compiling
  both under 11.0c produces 354 bytes for the 271-byte combined range.
- **Table/palette loaders**: tables B guards 103; palette /ox guards 337.
  Speed/frame tables shift radarang targets by two bytes. Ordinary quotient/
  remainder decomposition models scaled division; bounded dist 0..2550 and
  multiplier 0..32 permits C scaled product. Keep initksqrt return entry
  `0x39993` and both object-4 palette calls. `work/engine-palette-io-probe/`.
- **Tile load/allocation**: B guards 271/107. Allocation comparison-first loop
  reduces 123 -> 107 without indexing outside pow2long. Ordered speed/frame
  variants change targets and are rejected. Preserve bound 9216, signed size
  loads, failed-open continuation, timer callbacks, locks 199/255, short size
  truncation and shared return `0x39992`. `work/engine-tile-probe/`.
- **Tile view/rotation**: selected B / `/ox` / `/5r /otexan` retain
  386/300/180 guarded bytes in setviewtotile/setviewback/squarerotatetile;
  ordinary C swaps preserve the native word snapshot and store order.
  An instruction-free post-copy clobber boundary reduces view-switch guards
  403 -> 386; size-type changes, broad profiles and volatile rotation locals
  do not improve the selections.
  Next isolate copy setup and rotation stack lifetimes rather than adding
  inline primitives; evidence: `work/engine-tile-view-probe/`.
- **Palette generation/brightness**: B with explicit signed-byte views and
  a word divisor qualifies makepalookup at 709 guarded bytes; brightness B
  retains 219, with ordinary bounded C scale arithmetic in both.
  Treating every count read as wide loses the divisor target; phase/clamp,
  volatility and speed profiles do not improve compiler credit, and reference
  scale primitives add inline bytes without a net gain.
  Next isolate palette loop/frame lifetimes and brightness output-address
  scheduling; evidence: `work/engine-palette-build-probe/`.
- **Renderer clears/pixels**: preserve alignment-dependent byte/word/DWORD
  fill patterns for arbitrary colors, mode-1 fallthrough to mode 2, and
  page/timer order; getpixel matches directly with an empty EDI address identity.
  Scalar loops guard 379/194 bytes versus reference primitives at 321/193;
  the selected 246 inline bytes are already inside those guards and must be
  reclassified once, with pinned primitive/guard contracts.
  The original drawpixel helper and /5r remove both plotpixel guards
  under 10.5. The store at offset 29 accounts for two inline bytes.
- **Wall reordering**: B retains 144 compiler bytes and 542 guarded in
  setfirstwall, preserving checked copy calls, scratch-wall staging and paired
  nextwall repairs.
  Volatile loop locals and widened parameter reads regress; `/ox` reassociates
  point2 addresses by one 32-byte record and fails target identity.
  Next isolate the cold copy-loop layout and stack slots; evidence including
  the checked-copy ABI audit: `work/engine-wall-order-probe/`.
- **View setup/aspect**: B with reference divscale32/divscale16/scale primitives
  qualifies setview with 155 guarded bytes and setaspect without guards;
  the 44 inline math bytes are disjoint from guards and remain assembly.
  Software two-word C division/product models preserve valid signed results
  but need 371/91 guarded bytes (size profiles 364/90), while the speed profile
  shifts setview array targets and fails relocation identity.
  Next isolate viewport clipping-loop layout and the early return before
  revisiting scalar math; evidence: `work/engine-view-setup-probe/`.
- **Slope height/alignment**: retain signed high-half packed-field loads and
  shared getter returns at `0x4def0` / `0x4557a`. Full C math, C square root and
  size/speed profiles regress; count inline/guard overlap once. Retry getter
  frames and cold branches before arithmetic: `work/engine-slope-probe/`.
- **Math tables/angles**: retain signed high-half radarang reads, unsigned
  square-root shifts, native division faults and initksqrt's shared return
  `0x39993`. Scalar arithmetic, word stores, size/debug/speed profiles and the
  empty EBX return boundary regress. Retry angle Boolean branches and square-root
  loop state: `work/engine-math-probe/`.
- **Tile copying/neighbor lookup**: cache dimensions before loads; preserve
  column-major overlap, transparency byte 255 and strict neighbor-height bounds
  with first-tie selection. Volatile indices/dimensions, factored neighbor
  branches and profiles regress. Retry copy-stack lifetimes and neighbor cold
  branches: `work/engine-tile-copy-probe/`.
- **Masked sprite sorting**: retain equal-depth/status passes, owner-hole
  compaction, C swaps and word mask-count tests in drawmasks; a two-word C
  predicate beats spritewallfront's multiply primitive. Volatile indices,
  register-bound swaps, size profiles, broader clobbers, count promotion and
  packed-field views do not reduce guarding; drawing helpers share tail
  `0x39992`. Retry sorter frame/branch lifetimes: `work/engine-mask-sort-probe/`.
- **ART initialization**: retain wide short-counter loads, the cold ART-read
  block, first-missing-file termination, bad-version return without close,
  allocation retries and 16-byte cache alignment; ENGINE/CACHE1D cache-size
  globals are distinct.
  Straight-line control flow and intrinsic memset regress; retry file/cache
  stack lifetimes: `work/engine-art-init-probe/`.
- **Visibility/wall ordering**: preserve cansee's same-position sector test and
  strict portal-height bounds, wallfront's collinear/straddling `-1`/`-2` cases,
  and bunchfront's first-overlap selection.
  Native math and a cold same-position return help; full C arithmetic, forced
  casts, volatile counters and bunch size/speed profiles regress.
  A `/4r` cansee profile ties the existing 579 guarded bytes. Next isolate
  cansee's frame/branch guard and wallfront allocation;
  evidence: `work/engine-visibility-probe/`.
- **2D line/text rendering**: preserve palette-mapped line colors, clipped
  exclusive endpoints, wide clip-limit loads, fontsize-dependent glyph shifts
  and negative-background transparency.
  Full C line arithmetic/stores and alternative register lifetimes regress;
  text cursor constraints, fixed font extents and cold foreground blocks do not
  improve the selected speed profile.
  Next isolate frame/branch lifetimes; evidence: `work/engine-2d-draw-probe/`.
- **Polygon scan conversion**: preserve preclipped vertices, 21-node halves,
  paired minima, decremented right edges and texture steps on empty rows.
  C arithmetic, profiles and broader clobbers do not help; min/max functions
  stay external with `/oi`, while declaration order/extents leave CODE/fixups
  unchanged.
  Speed shifts dotp2's target by four bytes; next isolate node-loop lifetimes,
  using `work/engine-polygon-probe/` and `work/engine-polygon-intrinsic-probe/`.
- **Overhead-map grid**: preserve the VGA latch read, low-length-byte stores
  and unconditional first four-row group (counts below four underflow);
  horizontal Y multiplication wraps at 32 bits, unlike the six mulscale14 sites.
  Register-bound C writes and C color setup replace two assembly primitives;
  full C arithmetic, size/speed profiles and wide grid-level views do not improve
  total assembly attribution.
  Next isolate grid-level and stack lifetimes; evidence: `work/engine-grid-probe/`.
- **Polygon clipping**: each clipstat mask group clips both axes, and p2 stores
  as well as loads use a `p2-2` relocation; preserve that alias with the
  pre-incremented store and instruction-free counter identity.
  Full C arithmetic, size/speed profiles and a cold rejection tail do not reduce
  total assembly.
  Next isolate pass-local lifetimes; evidence: `work/engine-clip-probe/`.
- **Sprite/slope setup**: retain live raster fragments after sprite setup RETs
  and slope's signed-integer-to-float FPU rounding. Delayed temporaries and an
  EDI identity recover stores; profiles and packed-byte helpers leave slope
  guards. Retry mask registers: `work/asm-init-probe/`.
- **Packed drawing state**: columns retain index high bits after byte loads,
  draw count+1 pixels and require paired translucency mode bytes; slope palette
  and counter bytes feed later phase carries. RAM reads help opaque columns and
  `/os` helps paired slopes; byte overlays/rotate intrinsics regress or tie.
  Retry palette/index/carry lifetimes: `work/asm-column-probe/` and
  `work/asm-paired-slope-probe/`.
- **Slab grouping**: aligned column groups include a width-zero byte path;
  exact boundaries return the end pointer, otherwise the last packed color.
  Low-byte packing helps; RAM reads tie, register bindings regress and an EBP
  result fails E1122. Retry saved phase/row lifetimes: `work/asm-slab-probe/`.
- **Stretch counters**. A zero low byte adds 256 groups. Keeping both
  counters in the fractional phase and saving the doubled step in a
  volatile local freed EAX for pixel packing. This raised the compiler
  contribution from 28 to 70 bytes. The original uses SBB to advance
  the two texture cursors where Watcom saves a separate borrow.
- **Engine startup**: cold paths and bottom-tested loops improve B; four REP
  clears beat C clear loops and memset in total assembly. Speed shifts both
  voxel-array relocation targets by -4. Retry loop/register lifetimes:
  `work/engine-start-probe/`.
- **Pixel readback**: the 255-byte Redneck `readpixel16` rewrite needs 242
  guarded bytes; reject this standalone span. Evidence shares
  `work/engine-screencapture-probe/`.
- **Small engine routines**: Redneck `setactivepage` (170 bytes) and
  `qloadkvx` (175 bytes) need 145 and 155 guarded bytes, respectively; hold
  both. Evidence shares `work/engine-screencapture-probe/`.
- **Collision geometry**: preserve wrapped signed products and cached wall
  geometry across output aliases. Segment bounds are half-open; rays include
  their origin and can divide-fault before stores. Raytrace scans backward,
  retries at most 256 times, then restores the origin; its strict Manhattan
  comparison wraps even for INT_MIN absolute values.
  C sign/abs, wide arithmetic, eager products and extra constraints regress;
  retry stack/register lifetimes. Evidence: `work/engine-keepaway-probe/`,
  `work/engine-intersection-probe/`, `work/engine-raytrace-probe/`.
- **Mirror preparation**: short-angle formals, explicit cached wall indices
  and size/speed profiles increase guarding. Retry stack lifetimes rather than
  changing the scale primitive: `work/engine-mirror-probe/`.
- **VBE_callESDI** uses a variable VESABuf_len, the error string at object 3
  offset 0x3c38 and the address of ExitVBEBuf at 0x320d4. The VESA register
  layouts are in src/vesregs.h. Watcom 10.5 emits the allocation before the
  transfer. The 11.0c /5r /s /orb probe puts that cold path after the return
  and matches the original instructions and OMF references. Keep the two
  paths intact when retrying the pinned compiler.
- **Tree first entry**: binding the null-key lookup to `0x869EA` left one
  mismatched call byte; the original `0x86AAA` target now matches exactly.
