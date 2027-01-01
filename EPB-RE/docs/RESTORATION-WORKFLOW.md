# Exact C restoration

Work in `EPB-RE` on `main`. Keep both pinned executables exact, including LE relocation sites, classes, targets and order. The Watcom 10.5 startup identifies one library member. Determine compiler and flags per module from [measured evidence](reconstruction.md#build-inputs).

Follow the repository [documentation policy](../../AGENTS.md#documentation-rules) for note scope, brevity and evidence placement.

## Matching-decomp

Load the relevant skill only. Use `match-binary` for source,
`compiler-forensics` for toolchain and unit boundaries, `decomp-recovery`
for interrupted probes, `reconstruct-data` for storage and
`verify-reconstruction` for attribution.

For an independent LE check after validation, set `$skill` to the loaded
matching-decomp `SKILL.md` path in PowerShell. Compare each image with its
own [pins](../tools/inputs/versions.json).

```powershell
$scripts = (Resolve-Path -LiteralPath (Join-Path (Split-Path -Parent $skill) '../../scripts')).Path
$rekit = Join-Path $scripts 'rekit.py'
python -B $rekit le-summary out/retail-1.0/GAME.EXE
python -B $rekit le-summary out/update/GAME.EXE
```

Keep the plugin out of construction. EPB checks determine acceptance.
For reusable issues follow the plugin's `references/maintenance.md`.
If unavailable, use local checks and flag missing evidence.

## Project checks

Qualify both GAME.EXE releases. Preserve the independent NASM or pinned
OMF oracle, all section boundaries and ordered LE records. Keep startup
and arbitrary leaf slices outside [C registration](#registration-and-storage).
Review [provenance](reconstruction.md#binary-dependencies),
[native link goals](reconstruction.md#conventional-build-migration)
and [Build references](BUILD-SOURCE-REFERENCES.md). Look for relevant work
in Deer-RE, Fate-RE, Blood-RE and Redneck-Rampage-RE. Run [the working loop](#working-loop)
and check freshness with `doctor` before refreshing
[measurements](C-RESTORATION-PROGRESS.md).

Keep [attempts](C-RESTORATION-ATTEMPTS.md) to 2–4 sentences per verified
blocker. Include the target, unusual flags, first reproducible mismatch,
next distinct test and one evidence path when useful. Prefer executable
checks and short edits in place. Include rationale, validation and limits
in commit messages.

Use the [TekWar and Witchaven comparisons](BUILD-SOURCE-REFERENCES.md#tekwar-and-witchaven)
for matching Build routines. Check the caller, data layout and ordered
bindings before adapting code. Preserve the original notices. These
optional references add no build inputs or source credit.

To reproduce the comparison, point `$tekwar` and `$whaven` at the pinned
trees with original file bytes, and `$binaries` at the DOS archive's
`binaries` directory. The [standalone checker](https://github.com/fgsfds/Fate-RE/blob/bd8d66ba2df291ff7b4780438cc1d3ecf661f80c/tools/compare_capstone_build.py) uses
matching-decomp's `omf-candidates`. It records each public, its
address and its resolved operands in ignored reports.

```powershell
python -B ../Fate-RE/tools/compare_capstone_build.py tools/data/capstone-build.json $binaries $tekwar $whaven --rekit $rekit --reports work/capstone-build
```

## Focused attempts

With matching-decomp 2.5.248 or newer, run one lookup per family.

```powershell
python -B tools/restore.py context game_ui_screens absval crtlower --rekit $rekit
```

Pass only a trusted installation. The command loads its reporting helper,
prints short rows and saves full JSON in ignored `work/contexts/`. Failed
selectors remain visible and return nonzero. Omit `--rekit` for native JSON.
Refresh after edits. With matching-decomp 2.5.250, identical display text
can refer to an earlier summary. Check the saved records independently.

Run small or exhaustive families in one pass. For a single flag profile
where one match is enough, the plugin's `probe --pilot auto` runs all
inputs below 64 and samples 16 otherwise. Put the control first. Resume
without the pilot for full coverage. Count startup and resume time together.
Keep the full gate on frozen inputs. Check cheap independent pins first
and never reuse a focused result as acceptance evidence.

Each production link checks the shared tool hashes and provenance once.
It checks every requested unit's source dependencies and object digest,
then binds the same bytes it hashed. The next target takes a fresh snapshot.
Independent NASM sections run in up to four private worker directories
and return in manifest order. Coverage assembles listings independently,
including the runtime baselines replaced by C. DOSBox stays serialized.

For AudioLib mixer changes, run `python -B tools/check_audio_mix.py --dependencies work/analysis-deps`
with Unicorn installed there. It exercises all twelve entries at both
release addresses. It uses no game data or audio devices.

For [animation library](../src/mact/ANIMLIB.md) changes, probe
`animplay animlib animaux` together. Run both checks against the current objects.

```text
python -B tools/check_animlib.py --dependencies work/analysis-deps
python -B tools/check_animplay.py --dependencies work/analysis-deps
```

The [decoder check](../tools/check_animlib.py) exercises both layouts,
page decoding, shared calls and allocation. The
[driver check](../tools/check_animplay.py) links the primary decoder
and tests the cue order, cache reuse, clock steps and early exits with
synthetic records. It intercepts all file, video and sound calls. The
[boundary test](../tools/tests/test_animplay.py) checks ten callers,
the eight direct cue calls, the shared return and the five player table
references. Keep the tables and alignment out of the instruction count.

For actor changes, probe the actor units with the classifier, sprite
sound wrapper and other users of the shared records.

```text
python -B tools/restore.py probe actors actorsu teams teamsu flags flagsu frame camera fof rooms create createu spawn render renderu gamedef tokens parser condefs condefsu conparse execute teammenu savegame tagnum tagnumu probe menutext menutxtu player playeru overlays overlayu precache premap premapu prelevel prelevu entry entryu gameloop gloopu netrecv nettick chat checkfta cheats cheatsu keys hudindic hudindu bonus moveactu swplayer swaprec swplayu getinput getinpu incr incru sector sectoru overhead effects hudtiles matchio matchiou slotaret slotaupd slotbret slotbupd transprt combat combatu sprclass picclass tilea tileb sndplay sndpan pickup pickupu sndpos sndstop session quotes clouds --build work/actprobe
python -B tools/check_actors.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_stand.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_weapons.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_teams.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_flags.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_frame.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_rooms.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_create.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_spawn.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_render.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_gamedef.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_parser.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_condefs.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_execute.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_teammenu.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_savegame.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_probe.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_menutext.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_player.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_overlays.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_sndplay.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_precache.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_premap.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_prelevel.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_newgame.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_entry.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_gameloop.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_netplay.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_controls.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_bonus.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_input.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_startup.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_setup.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/restore.py probe rtatoi rtatol --build work/actprobe
python -B tools/check_decimal.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/restore.py probe prtconv trimfrac fpucall --build work/actprobe
python -B tools/check_prtconv.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_gameinfo.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_sector.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_operate.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_hits.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_spritehits.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_interact.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_overhead.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_transport.py --dependencies work/analysis-deps --build work/actprobe
python -B tools/check_combat.py --dependencies work/analysis-deps --build work/actprobe
```

The [actor check](../tools/check_actors.py) runs all 18 routines at both
addresses. It uses synthetic records and scripted engine calls to check
spawn order, movement, damage, player state, lighting and ambient sounds.
The status 12 cases link the real hit, movement and sky checks. They
cover explosive triggers, tagged groups, sector changes, the floor
clearance limit and the random scrap calls before sprite deletion.
The [assembly test](../tools/tests/test_actor_helpers.py) compares the
original 4,592-byte and 2,176-byte blocks plus the 875-byte `movefallers`
routine with their combined placement. It checks both shared returns
and the five bytes of alignment before `movestandables`.

The [standable check](../tools/check_stand.py) exercises `movestandables`
and `bounce` in both releases. It supplies two different stack values
for each of the side bolt and crane paths, then repeats the cases with
a preceding sprite that changes the value. It also checks the tripwire,
explosion, touch plate and slope calculations. The
[boundary test](../tools/tests/test_standables.py) rejoins the
parts of the original 9,312-byte block, verifies the order of its 233
loader records and checks each retained Build helper against the NASM code.

The [projectile check](../tools/check_weapons.py) links the status 4 loop
to both team lookups and the positional sound wrapper. It tests mirror
reflection, water and distance cutoffs, splat decay and the order of tag
messages, drawing and player changes. The
[boundary test](../tools/tests/test_weapons.py) checks the retail jump to
the return in `ms`, the update's local return and the two sets of loader
records. It also verifies the slot strides and owner addresses.

The [team check](../tools/check_teams.py) links the roster setup to the
owner lookups and `moveweapons`. It tests both sprite scans, uniform and
weapon selection, the reserved player slot and the last tag with no
replacement. The update runs the original Watcom dword fill after the
4,096-sprite scan. The [boundary test](../tools/tests/test_teams.py)
checks the direct setup and reset calls, roster addresses, slot fields
and ordered loader records.

The [flag check](../tools/check_flags.py) uses the compiled HUD tile
renderer. It checks the team icons, blinking player marker, scoring order
and both edges of each capture area. Retail's away check treats both
edges as lower bounds. The [boundary test](../tools/tests/test_flags.py)
checks the frame call, slot bindings, original bytes and loader sites.

The [frame check](../tools/check_frame.py) links the team strip, camera,
clouds, quotes and map interpolation. It checks sector visibility, the
viewed and local players, the menu cutoff and the temporary change to
world coordinates during a map draw. A returning exit stub exposes the
instructions after `gameexit` on the help screen. The
[boundary test](../tools/tests/test_frame.py) checks both callers, the
complete display routine, its six retained multiplies and 117 loader sites.

The [room check](../tools/check_rooms.py) runs 53 calls per release.
It tests portal order, both camera axes, wall and sprite obstructions,
the status-15 markers, plane restoration, prediction across signed
wraparound, mirror selection, view clipping and capture locks. Engine
drawing, input and page flips use checked stubs. No game assets are read.
The [boundary test](../tools/tests/test_rooms.py) checks all six
functions, their callers, 44 outgoing calls and 209 ordered loader sites.
Each release gains 4,951 C bytes. The instruction total falls by 29
because 37 alignment bytes are excluded and eight `sbb` instruction
bytes are now counted. Four of those bytes are in `SE40_Draw` and
four are in the playback handlers.

The [creation check](../tools/check_create.py) exercises 87 retail
and 94 update calls, plus an allocation failure for each. It checks
both locator searches, the incoming DI on an empty scan, the distance
sentinel, script defaults, owner and map bits, and every switch family.
The [boundary test](../tools/tests/test_create.py) pins all 51 retail
and 42 update callers and checks the error text and ordered loader
records. These units add 845 and 946 C bytes. Excluding the original
alignment between functions reduces the respective measured instruction
totals by 19 and 30 bytes.

The [spawn check](../tools/check_spawn.py) links the real `EGS`
and `wallswitchcheck` with `spawn`. Each release runs 102 calls and
three map errors. It exercises all 37 sector-effector entries, tags
outside that range, script and palette gates, player starts, crane
pairing, the water-drip read before slot zero and the last legal wall
count. The [boundary test](../tools/tests/test_spawn.py) checks 55
retail and 42 update callers, all 145 calls from `spawn` and 482 ordered
loader sites. The 17,518-byte object adds 17,346 C bytes per release.
It includes a 148-byte table, 12 bytes of leading alignment and two
six-byte Build helpers. Another two alignment bytes follow the object.
The table was already excluded. Correcting the alignment reduces the
measured instruction count by 14 bytes per release.

The [temporary sprite check](../tools/check_render.py) runs 116
`animatesprites` calls per release. It covers all weapon and actor
dispatch slots, out-of-range defaults, interpolation, owner effects,
mirror and camera state, icon and shadow order, and the 1,022-sprite
shadow cutoff. It uses synthetic records and checked calls without art,
a renderer or gameplay. The [boundary test](../tools/tests/test_render.py)
checks five callers and all 15 outgoing calls per release. Retail has
204 loader sites and the update has 207. The 7,069 instruction bytes
include two `klabs` and ten `mulscale16` sites, leaving 6,997 C bytes per
release. The two tables occupy 48 retail and 60 update bytes already
excluded from code. The update also has four alignment bytes before
entry. Three alignment bytes follow both functions. Excluding alignment
reduces the code denominator by three retail and seven update bytes.

The [game definition check](../tools/check_gamedef.py) runs 1,291
synthetic calls per release. It tests angle wrap and half-turn ties,
all byte values for both token helpers, line counter wrap, contacts
with slot 4095, the projectile owner exception, water and terminal
speeds, negative gravity division and landings. The
[boundary test](../tools/tests/test_gamedef.py) checks 63 retail
and 43 update callers, eight outgoing calls and 28 ordered loader
sites per version. The token readers call the two classification
helpers seven times. Each 1,159-byte object has 1,130 C bytes, six
retained `klabs` bytes and 23 alignment bytes. Nine further alignment
bytes precede the next function. Excluding the two sets of alignment
reduces the instruction denominator by 32 bytes per release. The ten
initial zero bytes were already excluded.

The [first-pass check](../tools/check_parser.py) runs 165 synthetic
calls per release. It exercises all 118 command slots and the failed
lookup case, nested commands, branch offsets, duplicate definitions,
include state, diagnostic arguments, filename limits and quote writes.
File and console calls use test doubles. Synthetic keyword pointers
make the four uninitialized slots testable. This does not demonstrate
that a shipped script can reach them. The
[boundary test](../tools/tests/test_parser.py) checks the actual string
and pointer tables separately. It reassembles the previous cuts through
the parser, pins 718 ordered loader sites and checks every direct call
in the two units plus the external call to `passone`.

The two compiler objects contain 7,478 C instruction bytes per release.
Exclude the existing 476-byte dispatch table and 24 bytes of internal
alignment. The two bytes after `transnum` and four after `passone` are
also alignment. These corrections reduce the code denominator by 30
bytes per release.

The [loader and actor check](../tools/check_condefs.py) runs 13
synthetic loader calls per release, including one complete call into
the first pass. File, console and keyboard calls use test doubles.
Another 49 retail and 50 update calls cover projectile filtering,
direction and visibility scans, steering, movement cadence, collision
results, floor and ceiling limits and both script branch exits.
The [boundary test](../tools/tests/test_condefs.py) checks the old
assembly cuts, 73 retail and 72 update incoming transfers, the two
tail jumps to `parse`, default filenames and all 247 retail and 204
update loader records.

The eight routines add 4,983 retail and 4,230 update C instruction
bytes. Keep 135 retail and 115 update Build helper bytes in assembly.
The previous listings counted 110 retail and 94 update bytes of sign
extension and string stores as data. Expressing those instructions
directly and excluding 50 retail and 55 update bytes of alignment
increases the code denominator by 60 retail and 39 update bytes.

The [actor execution check](../tools/check_execute.py) runs 39
synthetic calls per release. It checks action timing, bad sectors,
deletion, refused pickups and sleep transitions after movement. The
retail interpreter adds 110 calls covering block exits, state recursion,
score counters, inventory, weapon records, range checks and the real
`execute` to `parse` to `parseifelse` path. The script words are
synthetic. No sound plays and no game launches. The update still calls
its original assembly interpreter. Test its executor with a checked
`parse` substitute.

The [interpreter and caller test](../tools/tests/test_execute.py)
pins the three retail switches, their 138 CODE pointers, two recursive
calls, two conditional tail transfers and four incoming actor calls
per release. Retail `parse` adds 14,948 C bytes and keeps 58 Build
helper bytes in assembly. Each `execute` adds 732 C bytes and keeps
12 helper bytes. The retail listing now recognizes 240 sign-extension
bytes and excludes 10 bytes of interpreter alignment. Both releases
exclude eight zero bytes following `execute`. The code denominator
rises by 222 bytes in retail and falls by eight in the update.

The [team menu check](../tools/check_teammenu.py) links premap to
the team menus and runs 45 calls per release. It checks packed rows,
reserve columns, purchases, stat edits, player bearings, file errors
and cached or newly allocated save previews. The
[boundary test](../tools/tests/test_teammenu.py) rejoins the NASM
sections and checks all 16 entries, the gun dispatch table, 62 retail
and 68 update incoming calls, 40 calls inside the object and 87 ordered
loader sites. Each image gains 2,251 C bytes. Six bytes remain in the
Build `klabs` helper. The listing recognizes 28 bytes of string moves
and sign extensions and excludes 80 alignment bytes, reducing each
instruction denominator by 52 bytes.

The [savegame check](../tools/check_savegame.py) runs 12 calls per
release, including single-player and network save/load round trips.
It checks record sizes and ordering in memory, script and animation
pointer restoration, cached preview handling, world interpolation,
clock state and error exits. The
[boundary test](../tools/tests/test_savegame.py) checks ten incoming
calls, 188 calls from the saved-game routines and 341 ordered loader
sites. Each release gains 6,160 C bytes and keeps two 61-byte Build
`clearbufbyte` expansions in assembly. The listing recognizes 48
bytes of string stores and sign extensions and excludes 37 bytes
of alignment. The instruction denominator increases by 11 bytes.

The [selection and number check](../tools/check_probe.py) runs 274
calls per image. The fixtures cover rectangle boundaries and overlap,
the previous mouse position, simultaneous buttons, negative values and
both signed integer limits. The [boundary test](../tools/tests/test_probe.py)
checks 24 selection calls, 40 tag calls and 98 ordered loader sites per
image. Together these functions add 1,946 retail and 2,018 update C
bytes. Recognizing the eight-byte sign extension and excluding 14 bytes
of selection alignment plus eight retail tag alignment bytes reduces
the instruction denominator by 14 retail and six update bytes.

The [menu check](../tools/check_menutext.py) runs 108 synthetic calls
per release. It checks both fonts, shared punctuation widths, reversed
slider controls, save slot addresses and DOS file searches. Synthetic
directory entries cover filtering, sorting and the byte counter wrap.
The [boundary test](../tools/tests/test_menutext.py) pins 116 retail and
121 update incoming calls, 30 external calls, 88 ordered loader sites
and the shared return. Exclude 50 alignment bytes between the six
routines. This reduces each instruction denominator by 50 bytes.

The [palette and map check](../tools/check_overhead.py) runs both
functions directly and from `displayrest`. It supplies simulated VGA
status bytes and checks every blended color. The map cases cover
portals, connected walls, sprite offsets, co-op icons and the change
to the excluded sprite index after drawing a laser. The
[boundary test](../tools/tests/test_overhead.py) rejoins the 6,104-byte
block and checks the callers, 138 loader records and 39 Build helper sites.

The [player check](../tools/check_player.py) follows the frame through
the panel to the tile renderer and exercises the actual sprite classifier.
It checks palette and shield rules, ray outputs, the order of random
calls, target priority, line of sight and signed distance truncation in
the update's two 4,096-slot scans. The [boundary test](../tools/tests/test_player.py)
reassembles both original spans and checks the callers and six Build
sites. Neither image has a direct call or LE pointer to `tracers`.
The synthetic check invokes it explicitly, including its 12-byte stack
cleanup. Its use during gameplay remains unconfirmed.

The [overlay check](../tools/check_overlays.py) runs all eight entry
points and the real frame, panel and HUD tile calls with synthetic state.
It checks the fist zoom clamps, signed view velocity, separate hand
tables, palette priority and mask clipping. Neither release has a
direct call or LE pointer to the knee or knuckle entry. The knuckle
counter reset always skips its drawing branch.

The same test runs `displayweapon` from the real frame and covers
all five retail and eight update slots. It checks which hand takes
priority, the shade override, muzzle flash limits, fists in flight,
and counters when switching weapons. The local player's reload clock
advances even while viewing a different player. The viewed weapon
receives a complete refill even when the shared reserve is too small.
Sound, tag number and plain fist drawing calls are intercepted.

The [boundary test](../tools/tests/test_overlays.py) checks the
eleven direct calls, the reset branch and copied tables. It checks
each switch pointer against its loader record, then rejoins the
original handler section and compares all the bytes and ordered
sites. The combined group has 178 retail and 180 update loader sites.
Keep the dispatch table and entry alignment outside the C count.

The [playback and pickup check](../tools/check_sndplay.py) runs 80
calls per image with synthetic headers and stubbed file and mixer calls.
These cover missing files, playback gates, pitch and distance, loop
offsets, camera panning, callback cleanup and the ammo and inventory
thresholds. The [boundary test](../tools/tests/test_sndplay.py) pins
the three earlier sections, eight entries, 101 retail and 102 update
incoming transfers, 36 internal calls and 212 ordered loader sites per
image. The three groups contain 4,945 C bytes, 32 retained inline bytes
and 59 internal alignment bytes. The following 20 bytes of alignment
remain in separate parts.

The [precache check](../tools/check_precache.py) runs 84 calls per
image. It checks tile masks, sprite cases, sample size limits, allocation
failure, packet polling, an entire synthetic level cache pass, mirror
rendering order and viewport scaling. The [boundary test](../tools/tests/test_precache.py)
pins the earlier player section, all eight entries, 20 retail and 22
update callers, 58 calls inside the group and 131 ordered loader sites
per image. Each 3,323-byte group contains 3,224 C bytes, 61 retained
`clearbufbyte` bytes, 12 retained `scale` bytes and 26 alignment bytes.

The [premap check](../tools/check_premap.py) exercises seven routines
on synthetic players, rosters and start positions. It checks the entire
player record, both magazine tables, queue bounds, the real palette
handler, retained inventory at level transitions and the carryover of
full-height skies. Retail fills magazines during the player reset.
The update fills them during the weapon reset, which also clears the
low byte of the palette pointer through weapon slot 18.
The [boundary test](../tools/tests/test_premap.py) checks 20 retail
and 21 update calls, 78 and 81 ordered loader sites, and both original
assembly spans. Keep all switch pointers and alignment out of the C count.

The [prelevel check](../tools/check_prelevel.py) builds synthetic
sectors, sprites and walls in memory. Eight maps return normally.
Four others reach the intercepted limits for switches, mirrors,
animated walls and cyclers. The check exercises both 4,096-slot spawn
passes, deletion during traversal, cloud and exit selection, fan flags,
paired force fields and mirror textures. Tile loads and spawns use
scripted calls. The [boundary test](../tools/tests/test_prelevel.py)
pins the caller, all 12 outgoing calls and 126 ordered loader sites
per release, then rejoins the previous 8,260-byte section. The
2,485-byte routine contains three audited 61-byte Build clears.

The [new-game check](../tools/check_newgame.py) exercises player
initialization, co-op inventory, frag counters, timers, remap tables
and peer synchronization. It checks 16 normal returns plus intercepted
exits for a missing lookup file and a seventeenth player start. File,
playback, sound, display and network calls use synthetic inputs and
scripted results. The [boundary test](../tools/tests/test_newgame.py)
pins 21 callers and 35 outgoing calls for the six additional functions.
The combined section has 5,106 instruction bytes, 54 bytes of alignment
and 289 ordered loader sites. A fourth 61-byte Build clear handles the
frag matrix. The six routines add 2,560 C bytes per release.

The [level-entry check](../tools/check_entry.py) runs ten normal
returns and one intercepted missing-board exit per release. Scripted
clock changes distinguish the update's moving deadline from a fixed
timeout. Other checks cover every byte of the 40,960-byte input FIFO,
local prediction, player modes, hazardous floor starts and the first
interpolation snapshot. No map, playback, rendering, keyboard or
network service runs. The [boundary test](../tools/tests/test_entry.py)
checks 15 callers, 42 retail and 45 update outgoing calls, and 143
retail and 142 update ordered loader sites. The four routines add
1,724 retail and 1,714 update C bytes after the Build helpers and
alignment are excluded.

The [game-loop check](../tools/check_gameloop.py) runs 20 calls per
release using synthetic demo headers, player records and input frames.
It checks version rejection, chunking, final count writes, replay
through a paused tick, the order of world updates, prediction at FIFO
wrap, peer removal, consistency samples and the multiplayer menu retry.
File, network, control, display and sound services are intercepted.
The [boundary test](../tools/tests/test_gameloop.py) checks all ten
entries, nine retail and seven update incoming calls, 169 calls within
each section, 666 ordered loader sites and the unsplit assembly.
Of the 9,997 bytes in each object, 9,650 come from C, 287 from retained
assembly and 60 from internal alignment. The final three alignment
bytes follow the object.

The [netplay check](../tools/check_netplay.py) runs 592 returning calls
and two intercepted exits per release. It links the timer directly to
game packet dispatch and round-trips all 256 input masks. Other cases
cover master and peer timing, FIFO wrap, lag correction, map selection,
version rejection, player readiness, cache locks, recipient selection
and boss recognition. The fixtures use complete in-memory packets.
Transport, keyboard, text and audio calls are intercepted.
The [boundary test](../tools/tests/test_netplay.py) verifies 73 incoming
calls including all 36 timer calls in the pinned Build engine object,
54 outgoing calls, 612 ordered loader records and the prior assembly
spans. The four object sections contain 9,285 C bytes, 528 retained
assembly bytes and 11 bytes of internal alignment per release.

The [control check](../tools/check_controls.py) runs 108 calls per
release. It supplies synthetic command strings to exercise all 26
dispatch slots, including reserved entries. It checks multiplayer
guards, level selection, weapon slots, map and brightness controls,
help output order and the compact and full status displays. The
fixtures intercept display, file, network and audio services.
No direct game call to `coolgaugetext` was identified, so the CPU
check invokes the status routine directly. The [boundary test](../tools/tests/test_controls.py)
checks seven incoming calls, 197 calls within the three objects, all
six dispatch tables and 875 ordered loader records. The objects have
14,207 C bytes, including the 1,714 previously restored indicator
bytes, plus 127 retained assembly and 584 table and alignment bytes
per release.

The [startup check](../tools/check_startup.py) runs 29 calls per
release. Synthetic arguments exercise option handling, immediate
returns, alternate weapon orders and file extensions. The check
also verifies text output, startup with and without game data,
the audio driver interface, four page waits, score transmission and
the shutdown sequence. File, network, audio and display services are
intercepted. The [boundary test](../tools/tests/test_startup.py)
reassembles the 3,776-byte command control, verifies 71 loader
records and checks all 68 external and internal transfers in the
startup object, including the final keyboard jump. The object has
1,017 bytes of C and 49 bytes of internal alignment per release.

The [floating print check](../tools/check_prtconv.py) links the
converter, callback registration and trailing-zero pass. Its 44 calls
per release cover the installed callback pointer, all six floating
conversion letters, an unsupported conversion, overflow markers, default
and zero precision, the alternate form and the far return address. Only
the lower-level number writer is intercepted. The converter supplies
234 C bytes in each release and uses two direct calls without loader
records. The callback registration retains its four loader records.

The [decimal reader check](../tools/check_decimal.py) exercises 530
calls per release across `rtatoi` and `rtatol`. Cases cover every initial
byte, all six whitespace bytes, optional signs, stopping at a non-digit
and wrapping a 32-bit value. The two compiler objects have separate
entry points, two ctype loader sites each and identical instructions.

The [setup check](../tools/check_setup.py) exercises 50 calls per
release across `rts`, `cfgname`, `cfgdef`, `cfginput` and `cfgfile`.
Two passes through the defaults verify all 17 writes, preserving the
other player fields and the tail of the password. Synthetic archives
check directory expansion, cache misses and lock wrapping.
Synthetic settings exercise file selection and override, keyboard and
controller mapping, missing axis scales, save header versions, all six
controller cases and the fallback. The writer uses a different player
slot from the reader. The [boundary test](../tools/tests/test_setup.py)
reassembles the three earlier controls, checks 19 entry points, eight
incoming transfers from other objects, 255 calls within the five
objects and 463 ordered loader records. Each release has 6,262 C bytes,
16 inline assembly bytes and 116 table and alignment bytes in these
objects. Separating the macro key and alignment and decoding the string
copies reduces each measured instruction total by 136 bytes.

The [audio and game information check](../tools/check_gameinfo.py)
uses `sndstart`, `sndmenu`, `gameinfo` and `sndpan`. Its 572 calls per release
cover the 450 sample and ten RTS callback values, card setup, network
limits, shutdown, the three player packets, diagnostics and simulated
DOS media services. Five 17-step menu cycles check the saved EBP word,
including both signed boundaries, and the cursor before and after the
callback. The test gives SS a distinct 32-bit selector to
verify that the by-value card copy restores ES. The
[boundary test](../tools/tests/test_gameinfo.py) pins the callback
address and both original controls. It checks four incoming calls, 48
transfers from the restored routines and 77 ordered loader sites. Each
release has 1,432 C bytes and 41 internal alignment bytes in these
two new objects. Separating the data before audio startup, identifying
alignment and spelling out the string moves lowers the instruction
total by 59 bytes per release. The separate `sndmenu` object adds
93 C bytes, two incoming calls, one outgoing call and five loader
records per release. Decoding its repeated string move adds two
instruction bytes to each previous total.

The [bonus check](../tools/check_bonus.py) uses 16 synthetic calls
per release to cover the four endings, multiplayer scoring and the
timed single-player summary. It stubs the audio, network, rendering,
capture and animation services. The update also runs the actor loop
once with all 4,096 sprite slots, checking each distance, script call
and position copy. The [boundary test](../tools/tests/test_bonus.py)
checks the 6,060-byte bonus section with its three tables, 213 calls
and 269 ordered loader records. It also checks the update's 152-byte
actor section, three calls and four records. Both checks keep the
original trailing alignment outside the compiler sections.

The [local input check](../tools/check_input.py) runs 104 retail calls and
131 update calls. It checks packet bits, turn acceleration, aim toggles,
movement limits, team switches, access cards and inventory timers. A
stub checks both swap addresses and ECX, then exchanges synthetic
fields without touching low DOS memory. The update also runs the
three-pointer `swaprec` helper with all 27 choices of whole records
in a three-element array. The test verifies each record, including the
scratch copy, and checks both guard bytes. The [boundary test](../tools/tests/test_input.py)
joins the two former fragments, checks both incoming and outgoing calls
and verifies 235 retail and 252 update loader records. The objects
supply 3,902 retail and 4,035 update C bytes after accounting for the
four retained six-byte multiplies in each release. Both random branches
of `checkweapons` run for all 17 slots and two out-of-range values.

The [sector check](../tools/check_sector.py) exercises 1,128 calls per
release, including every low-byte operator tag with and without high
flags. It links sector, premap and combat together. Each object has its
own local segment base. Shared symbols still require identical addresses.
Synthetic fixtures exercise sound latches, player selection, movement
limits, interpolation, camera ownership, wall panning and elevator
groups. Sound, mirror, random and distance calls are intercepted.

The [operator check](../tools/check_operate.py) exercises 95 more calls
per release. Synthetic wall loops test panel opening and closing on
both axes. Fixtures cover both lift search orders, recursive split
doors, locked sectors, grouped effectors, linked respawns and the
inclusive force field scan. The real interpolation, quote and picture
classification routines run with neighbor queries, sound and sprite
creation intercepted.

The [switch and collision check](../tools/check_hits.py) adds 216 calls
per release. It uses synthetic wall, sprite and player records to check
key selection, DIP combinations, four-way switches, exit tags, cooldowns
and signed knockback. Real sector routines activate linked groups and
process wall impacts. Sound, debris, random, angle, sector lookup and
sprite creation calls are intercepted.

The [sprite-hit and elevator check](../tools/check_spritehits.py)
runs 237 calls per release with the real sprite classifier. Synthetic
cases cover breakable objects, fragment order, the weapon slot change,
damage and wake-up order, movement limits, water proxies, camera release
and elevator groups with multiple sources. External sound, spawning,
movement, shooting and random calls are intercepted.

The [interaction check](../tools/check_interact.py) runs 194 retail
and 198 update calls. It tests input edges, inventory and weapon choice,
sector tags, wall and sprite queries, camera control and door activation.
The actual grant and interpolation routines run on synthetic state.
External music, sound, messages, sprite creation and geometry queries
are intercepted.

The [sector boundary test](../tools/tests/test_sector.py) verifies
187 retail and 175 update callers, 303 and 309 direct calls, six
dispatch tables and 1,055 and 1,064 ordered loader sites respectively.
It pins each earlier prefix, both shared returns, all five wall hit
stack cleanups and 27,378 retail and 27,631 update C bytes. It rejoins
seven assembly controls at their original addresses.

The last two handlers contribute 6,657 C bytes and 18 retained inline
bytes in each release. The previous control counted seven eight-byte
indexed `movsx` instructions as data. Spelling them as instructions
adds 56 code bytes. Recognizing 12 retail and 16 update alignment
bytes offsets part of this change. The net code denominator rises by
44 retail and 40 update bytes. The four new tables were already data.

The [transporter check](../tools/check_transport.py) covers player and
projectile transfers, multiplayer frag credit, jetpack controls, water
boundaries and the sprite links that Build rewrites during transfer.
The [assembly test](../tools/tests/test_transport.py) restores the original
3,920-byte span and checks its loader records and three `klabs` sites.

The [combat check](../tools/check_combat.py) runs all 14 entries and
links the actor, sound, quote and tile helpers. It checks interpolation
at signed wraparound, weapon and inventory priority, sector clearance,
blast traversal, damage bands and clip collisions. For the first nearby
wall, `hitradius` needs a valid sector or -1 at entry ESP minus 20.
The test seeds both cases and checks that the next wall sees the
preceding result. It also checks the tag immediately before sector 0
when `clipmove` returns -1. The [assembly test](../tools/tests/test_combat.py)
checks both original spans, all 142 loader records in the C block and
the separate status and animation tables.

For camera, glass, controls or launcher files, include the compiled
MACT, Watcom print and Build file helpers in the probe.

```text
python -B tools/restore.py probe effects matchio matchiou control rtprint cache1d --build work/gameprobe
python -B tools/check_effects.py --dependencies work/analysis-deps --build work/gameprobe
```

The [in-memory check](../tools/check_effects.py) verifies the camera
flags, shard coordinates, random draws, all 52 button records and the
joystick callbacks. It calls `vglass` directly with a positive height
step and checks the native heights before sector 0 when coloured glass
receives sector -1. File tests cover roster field order, both result
formats, all eleven palette open failures, a short read and archive
fallback. A successful open in `save_results` returns the caller's EDI.
The test supplies two different values. The
[boundary test](../tools/tests/test_effects.py) reassembles the original
spans and checks the six LE callback references.

For HUD or display changes, probe
`drawtile hudtiles hudammo hudammou hudindic hudindu display quotes netsync session clouds keyboard strfmt ltoa rtstrlen strcpy crtupper` together and run
`python -B tools/check_hud.py --dependencies work/analysis-deps`.
It checks the sprite arguments, palette lookup, scaling, inventory
and weapon counters with the compiled formatting adapter. The layout
cases also check redraw masks and the four scaled edges of each patch.
The indicator cases cover signed decimal widths, all icon masks and
score bars with sparse player lists through the compiled small-font renderer.
The display checks cover large and small fonts, the four-message queue,
timer state, exit packets, quote priority and sync diagnostics. Both the
keypress and 2,400-tick timeout take the shared return in the quote renderer.
The keyboard queue runs as compiled. In-memory callbacks supply input and
observe rendering, packet processing and timer scheduling.
The same test covers typed input, cloud scrolling and the shutdown sequence.
In-memory hooks intercept file operations, the BIOS interrupt and process exit.

The snapshot always contains full bindings, relocations and OMF placements.
Without the plugin use `--details` for that depth. Compile related units
once and test each registered placement with
`python tools/restore.py probe absval crtlower --build work/probes`.

For an isolated fixed-profile family use the plugin's `references/probes.md`.
Start with a control and up to 15 spread variants. Use `omf-review` on
standalone CODE+BSS objects or `diff` for a single pair. Add
`--brief work/reports` for short output. Inspect full typed fixups before
integration. Keep the project's pinned compiler runner and release checks.

## Plan a batch

Choose adjacent game, engine or runtime routines with shared callers, flags or storage.
Try whole units first. Reuse measured compiler profiles and test another version
only when a mismatch or independent evidence warrants it. Compare both releases.
Group focused probes into one checkpoint of roughly 500–1,000 new compiler bytes,
a coherent module, a linker milestone or 60–90 productive minutes. Stop earlier
for risk, user direction or quota limits. Group reusable plugin fixes by checkpoint.

## Choosing a matching C implementation

Historical source and the pinned binary are complementary evidence; existing assembly is not a required starting point. Recover missing or misleading source directly from the binary, using callers and data consumers to establish boundaries, types and ABI. At the first mismatch distinguish load width/promotion, live-register allocation, scheduling, encoding and OMF symbol/addend errors. Read the relevant [stopped attempt](C-RESTORATION-ATTEMPTS.md) before another bounded probe.

## Ghidra tools

Prefer [ghidra-bundle](https://github.com/felipe-dos-santos81/ghidra-bundle) when available, with its LE/LX loader, DosToolbox and GhidraMCP/ReVa integrations. Check the installed components rather than assuming a bundle version or loader is present.

1. Hash the original `GAME.EXE` and select retail/update against [versions.json](../tools/inputs/versions.json). A reconstructed executable is suitable only after independent verification against that pin; keep the analysis reference separate from changing build output.
2. Import the executable with `lx-loader`. Verify 32-bit little-endian x86, object bases, permissions, entry point and relocated operands against the selected version. Use DosToolbox for the 16-bit DOS stub and interrupt context. Keep the 32-bit LE program separate.
3. For a registered unit or runtime source, run `python tools/restore.py context <source-or-unit> --details`. For an unregistered historical object, consult [OMF layout](../tools/inputs/omf/layout.json) and its pinned module. Distinguish virtual addresses from object-relative bindings; compare loaded references with the original on-disk bytes and typed LE fixups.
4. Start with a string, filename, dispatch slot or interrupt and follow cross-references through callers and consumers before naming code or fields. Derive widths, strides, bounds and units from accesses; trace script continuations and timer reset/state transitions. Match versions by normalized signatures only as a lead, then verify each image's hash and call paths.
5. Use GhidraMCP/ReVa for bounded function, caller, reference and data queries. Keep endpoints on localhost: script tools execute inside Ghidra. Export only relevant pseudocode, bytes and evidence to ignored `work/`; label inferred names/types as hypotheses.

An installed Ghidra with an LE/LX loader is the fallback when the bundle is unavailable. BinaryLoader is only for extracted raw spans with a recorded load base and relocation state, never the complete LE executable; such spans may omit callers or continuations. Optional REA/LLM drafts follow the same evidence rules and require a supported input format.

EPB currently has no `context --reference`, `--dependencies`, `--ghidra-dir`, mapped-image exporter or `FateContext.java`. Do not copy Fate's headless packet commands, image names or offsets into this checkout. Use the verified LE import above until an EPB exporter is separately implemented and validated.

Treat pseudocode as a hypothesis; only the placement and whole-image gates below qualify a C replacement.

## Working loop

1. Read `AGENTS.md`, the relevant matching-decomp guide, [stopped attempts](C-RESTORATION-ATTEMPTS.md), and the target's original callers/data consumers.
2. Run `context`, derive the actual ABI/bounds/relocations, and keep a bounded hypothesis in ignored `work/<batch>/`. Retain source, flags, input/tool hashes, objects, logs and first meaningful differences. Reassess a hand-written hypothesis after three distinct failures. Keep unvisited variants available for a wider sweep.
3. Register only a complete runtime section or complete pinned historical CODE section. Prefer defined C and truthful register contracts; preserve returning error handlers, faults, alias/store order and partial-register state. Count necessary machine boundaries as assembly.
4. Run the complete placement probe, then rebuild both production images for acceptance. A size match, matched prefix or old output hash is insufficient.
5. Refresh coverage when attribution changes. Keep only actionable blockers. Follow [publication](#publication) after an authorized push.

```text
python tools/restore.py context <source-or-unit> --details
python tools/restore.py probe <unit> <another-unit> --build work/<batch>
python tools/restore.py validate --build work/restoration-build
python tools/restoration_coverage.py --write
python tools/restoration_coverage.py --check
```

`validate` rebuilds both releases and checks the pinned sizes, SHA-256 values and LE records. Reserve `--full` for tooling changes and periodic regression gates. Serialize windowless DOSBox Staging sessions in this checkout. Confirm each process exits before the next launch. Skip gameplay smoke.

Coverage runs `doctor` against the current inputs, compiled objects and both outputs. It defaults to `work/restoration-build`. Pass the same `--build` path to validation and coverage for an isolated checkpoint. Use `--write` after attribution changes to refresh the README, detailed counts and `current_targets` in the timing file. CI uses the read-only `--check`. Running with neither flag produces `work/code-inventory.json` without editing tracked files.

## Registration and storage

The authoritative registry is [restoration-units.json](../tools/data/restoration-units.json). Copy a relevant real entry after independently deriving the new target:

- `source`: C path under `src/`, without `.c`; `name`: unique DOS alias, at most eight lowercase characters; `flags`: target-specific compiler profile.
- Runtime placement: `source` identifies the NASM oracle; `address` disambiguates repeated placements. Outer `section` selects the compiled section.
- Historical placements use `omf.sha256`, `omf.section` and `address` to identify the original section. Outer `section` selects the compiled section. Original objects remain hash-checked probe oracles.
- Use `data_only: true` only for an entire relocation-free data member. Keep
  the same section index, empty bindings and no instruction ranges. The
  compiler must reproduce all segment and group definitions, public names,
  one complete initialized contribution and any zero storage. Existing
  consumers must prove each base. Only the compiled DATA enters the file.
  Such units earn no CODE credit.
- `bindings`: LE object number and object-relative offset, not a virtual address. Own global/private entry bindings must agree with compiled offsets. Caller searches must cover both address conventions.
- `instruction_ranges`: ordered `[offset,length]` pairs covering only audited instructions; gaps are tables/padding. No arbitrary leaf slices, startup overlays or unqualified multi-section composition.
- `data_sections` pairs compiled and original sections. Require matching
  bytes, size, class, name and independently derived base and symbol bindings.
  Original DATA remains in the image. The only supported fixups are ordered,
  nonoverlapping absolute 32-bit pointers to named entries in the same
  module's selected CODE. Compare group frames, slots, names, unique entry
  offsets and original addresses. Reject addends, external callbacks and
  additional or missing records.
- `bss_sections`: opt-in pairs of original/compiled BSS sections. Require matching complete public/private definitions and zero extents, no relocations, an unambiguous native base, and an extent wholly beyond file-backed pages inside the original virtual object. This adds no storage and proves no C-level bounds or alias safety.

A referenced owned nonempty DATA/BSS section cannot bypass its ownership gate through a local-symbol fixup. Inspect the actual schema in `tools/c_restoration.py`; do not copy Fate addresses or infer unsupported features.

## Authored-instruction accounting

For complete historical CODE or an explicitly addressed runtime section, a placement's `inline_assembly` has exactly:

| Field | Meaning |
| --- | --- |
| `sources` | Every transitive source/header SHA-256, with CRLF normalized to LF. |
| `declarations` | `path:aux_name` hashes from `tools/inline_audit.py`. |
| `code_sha256` | Complete unbound compiled CODE hash. |
| `ranges` | Ordered `{offset,bytes,declaration}` records; include entire relocation operands. |

Manually map every authored declaration/site and distinguish compiler routing from literal instructions. Pins must cover all declarations, stay inside instruction ranges and never cut an operand. Source/header/code changes require fresh review and pins. Unsupported/raw/computed assembly stays conservatively unqualified; native continued/semicolon-free pragmas are still detected. Runtime audits also require `instruction_ranges`; their instruction/data totals must agree with the native NASM listing. Unaudited mixed replacements retain conservative whole-section accounting.

Coverage separates compiler C, standalone assembly, authored inline assembly, unaudited mixed risk, data/padding and opaque historical CODE. `c_from_omf` is already included in `c`. Neither original object provenance nor a partial research ledger grants C credit.

Keep assembly when historical source or an instruction-level machine contract
supports it. Difficult C matching alone is insufficient. In
[hardware.asm](../src/hardware.asm), timer routines
save EAX and EDX across RDTSC, x87 control words set precision, and the gameport loop
depends on interrupt state and I/O timing. Exclude the two alignment gaps.
Keep those instructions and the historical [Build rasterizer](BUILD-SOURCE-REFERENCES.md#writable-rasterizer).
Its repeated XCHG and NOP alignment sequences and skipped jump padding are
excluded. The single NOP in the horizontal loop executes. Include only
validated sites of the named Build helpers in `RETAINED_INLINE` for the
cache and network modules. They remain inline assembly in the source counts.
Keep the [verified Watcom assembly](reconstruction.md#watcom-runtime-sources)
for its original machine contracts. Recheck complete segment layout and fixups
when adapting a runtime include. Charge all remaining standalone and inline
instructions to reconstruction pending review.
Precompiled CODE stays out of both assembly rows and C.

## Useful compiler rules

- Qualify flags per module. `/5r /s /ot /or /bt=dos /mf /r` matches the game random utility; `/mf` also preserves its original OMF group frames where `/ms` only matched final bytes. `/ol` matters for MPU polling loops. `/of+` forces EBP; `/of` alone does not.
- `inp/outp/inpw/outpw` and `_disable` have matched native instructions. `_enable` adds CLD. Word-output engine substitution is qualified separately; byte setup still differs.
- Register-only aux identities emit no authored instructions, but do not reserve a register across C temporaries. Prove each producer, all consumed bits and every intervening operation/callee. A byte result is not an initialized full word. Never assign/read a C scalar in different arguments of one call.
- Initialized unions/byte views can preserve partial-register phases. Do not invent high bits, unused operands, false clobbers or return types to influence allocation. EBP input auxiliaries are rejected in the recorded probes.
- `__based(__segname("_CODE"))` selects current CODE; literal `_TEXT` creates another section and can introduce selector setup. CODE literals remain data. `#pragma data_seg("CONST","DATA")` can place named literals, subject to the normal ownership gate.
- Preserve actual stack/FPU/FLAGS contracts. Paired PUSHF16/CLI/POPF16 boundaries change ESP by -2/+2 and require a fixed valid frame, balanced child calls, no unsafe ESP-relative C access while biased, and restoration on every returning path. Keep live DOS carry inside an audited boundary.
- Compiler-widened loads do not alone prove a C overread: a valid halfword access within an eight-byte union can become a masked DWORD load. Conversely, early machine mismatch does not justify an oversized `memcmp` source span.

## Read-only triage

Run the project checks first. Use deterministic comparisons on the complete
reports. Check each release and search separately. Exclude its unchanged
controls from new matches. Count compiler rejects and unvisited inputs
separately from mismatches. A short list of examples cannot rule out
unshown matches. In matching-decomp 2.5.251 the compact OMF review counts
all equal inputs including controls and shows how many groups are displayed.

For unresolved failures, when delegation is authorized, use the personal
Codex agent `ci_reader` (`gpt-6-luna`, low effort) in a fresh context.
Group related errors in one short redacted handoff. Include the command,
exit status, observed counts, missing evidence, first error and one question.
For CI include the full SHA, run link, latest attempt and required jobs.
Ask for a likely cause and evidence location. Check the answer against the
full report. If unavailable, inspect locally. Keep the helper read-only
and optional. It inherits the parent's permissions.

## Publication

Poll with a watcher or API. Keep missing workflows, skipped jobs and
failures distinct. The integrator verifies the current push and decides
whether to rerun. Never delegate credentials or publishing.

Check [Build and verify EPB](../../.github/workflows/epb.yml) and its `build` job.
For authorized pushes query the exact SHA with the GitHub API. Follow
pagination for push runs, jobs in the current attempt, check runs and
commit statuses. If results are unexpectedly empty, compare `head_sha` in
unfiltered runs. A PR result cannot confirm a push. An aggregate pending
status with zero contexts shows no active job.

Keep live run and job IDs. Poll every 30–60 seconds through completion
or a real deadline. Report failures and any missing, skipped or pending
required checks. A timeout leaves observation incomplete. Do not retry,
cancel or comment without authorization.

## Evidence and tools

Use [actual completion times](C-RESTORATION-HISTORY.json) and C gains across both releases for approximate remaining time. Include zero-credit research, tests and CI overhead, subtract recorded pauses and state uncertainty. A docs-only update creates no restoration timing sample.

The build cache checks transitive sources/headers, flags, compiler/runner identities, commands, timezone, logs and object hashes; failed compiles cannot reuse an earlier success. Inputs must stay stable through acceptance. Headers are flattened by DOS basename; conflicts and unresolved/computed includes fail. Compare code/relocations rather than assuming whole OMF files are timestamp-stable.

NASM, Watcom, W32RUN and DOSBox identities/licenses are pinned in [inputs.sha256](../tools/inputs.sha256). The recovery/runner tooling was adapted from Fate-RE `c89786694055b284ea2d57598e44ebbc02cb3bf9`; normal builds need no original Watcom media. Keep detailed logs in `work/`, successful contracts beside source, failed next-step clues in [attempts](C-RESTORATION-ATTEMPTS.md), and shared-engine reproduction in [source references](BUILD-SOURCE-REFERENCES.md).
