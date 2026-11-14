# PowerSlave / Exhumed DOS changelog

This comparison covers all three archived DOS game executables. The early
September 24, 1996 file is the archived copy with a modified CD check.
The Windows `PS95.EXE` and game assets are outside this comparison.
[Archive inventory](https://github.com/fgsfds/dos-build-exe-archive/blob/main/reference/binary-inventory.md#powerslave--exhumed)

## September 24 build to US and EU retail

- **Multiplayer.** Both retail executables introduce the named routines
  `HandleBigPacket`, `WaitForACK`, `MyGetPacket`, `UpdateNetInputs`,
  `DoHostTimeoutQuery`, and `ResetCommTimeout`. The early names
  `GetPacket`, `SendNAK`, and `SyncUp` disappear from the debug
  symbols. The early text `Player %d has lost network communication`
  is also absent from both retail data objects. The `net.c` code range
  more than doubles in both retail builds.
- **Finale and object effects.** Both retail builds add named entry points
  `DoFinale`, `BuildSpark`, `FuncSpark`, `ExplodeScreen`, and
  `KillCreatures`. The code attributed to `object.c` grows from
  12,213 bytes to about 14,646 bytes. The symbols identify the routines.
  Their in-game triggers and effects still need play testing.
- **Lighting and audio.** Both retail symbol tables add `DimLights`,
  `mysetbrightness`, `BendAmbientSound`, `LoadFX`, and
  `SoundCardActive`. Both retail data objects contain
  `MOUSE SENSITIVITY SET TO %d`.
- **CD handling.** All three executables contain `CheckCD`. The string
  `X:pwrslave.lid` appears only in the archived early build. This
  comparison cannot date the CD-check modification or establish the early
  disc behavior because the archive identifies that copy as modified.

## US retail compared with EU retail

- Both retail builds have the same set of game code symbol **names**.
  The EU executable still changes the code ranges for startup, movement,
  player logic, networking, and CD audio. `player.c` grows by 106 bytes,
  `cdaudio.c` by 25, and `init.c` shrinks by 68.
- The US data object contains `Dec 04 1996 11:00:53`. The EU data
  object lacks that exact literal and includes the Watcom runtime
  messages `Domain error`, `Overflow range error`, and
  `Underflow range error`. The literal alone does not establish a
  release date.
- The EU executable has 4,258 more bytes in the main code object,
  101 more relocation records, and a 1,299-byte larger debug trailer.
  The in-memory data object is 32 bytes smaller.

## Shared sections and binary measurements

All three use the same 10,832-byte DOS stub and byte-identical 2,240-byte
secondary LE object. The main Build Engine code range is 105,565 bytes
in each executable. The source verifier reproduces the game PRNG,
`GetMyAngle`, `AngTable`, and the three verified Build Engine math
routines for all three targets.

| Measure | September 24 modified | PowerSlave US retail | Exhumed EU retail |
| --- | ---: | ---: | ---: |
| Executable bytes | 812,009 | 818,966 | 825,341 |
| Main code object bytes | 439,915 | 445,051 | 449,309 |
| Data object bytes in memory | 2,558,784 | 2,597,600 | 2,597,568 |
| File-backed LE pages | 123 | 124 | 125 |
| Relocation records | 20,049 | 20,378 | 20,479 |
| Watcom debug trailer bytes | 128,334 | 129,127 | 130,426 |
| `net.c` code bytes | 1,758 | 3,755 | 3,767 |
| `player.c` code bytes | 14,283 | 14,820 | 14,926 |
| `cdaudio.c` code bytes | 3,884 | 3,881 | 3,906 |

[Reproduce the measurements](docs/EXACT-BUILD.md#build-and-compare-the-full-executables)
