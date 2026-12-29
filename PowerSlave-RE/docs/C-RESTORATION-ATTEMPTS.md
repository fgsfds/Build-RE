# Unresolved C restoration attempts

## Device buttons

In `CONTROL_GetDeviceButtons`, Watcom inlines the mouse read. The original
jumps over both the CH clear and the read when the mouse is disabled.
The joystick path then replaces CH only if the joystick is enabled. With
both devices disabled the next loop therefore sees the incoming high byte
of ECX. An unconditional zero initializer changes the branch sequence.
Establish the caller and clock callback contract before representing that
path in C. Keep the routine outside the verified set until then.

## Build returns

The March [Build comparison](HISTORICAL-PORT-REVIEW.md#build-version-comparison)
identifies four same-size routines with shared returns. In PowerSlave
`initksqrt` and `initspritelists` jump to the last six bytes of
`transmaskvline`. `squarerotatetile` uses its last ten bytes for both
exits. `rotatepoint` shares the last nine bytes of `clipinsideboxline`.
Recover the intervening engine code before expecting matching branch
distances.

The [LameDuke list bodies](https://github.com/missingno7/lameduke_recon/blob/c5e398ba1df143079191ee95f732b01f1dc3414e/src/engine/ENGINE.C#L4930)
use the same linked lists. Keep the [43-byte sprite](../src/c/build95.h)
and promote the sector and status comparisons to int. With the restored
column as the return owner, all five list operations total 951 bytes
and 70 matching LE sites per release. Only the nine jump displacements
differ. They reach the same final six instructions, but 27,484 bytes
separate the end of the column and the start of the list initializer.
Revisit the group as the intervening routines return to source.

## Movement returns

In [move.c](../src/c/move.c), recover the intervening functions before
retrying shared returns. All three executables end `SetQuake` with a jump
to the last six bytes of `FindPlayer`. The first 171 bytes can match even
when Watcom emits a separate return. `WheresMyMouth` jumps to the last six
bytes of `movespritez`. Retail `FuncCreatureChunk` shares its final eight
bytes of cleanup with `FindSectorCenter`. September lacks that entry and
returns locally.

## Run-list returns

In [runlist.c](../src/c/runlist.c), the original cleanup and explosion
loops share the final register restores in the channel processor. Watcom
currently emits the common return in the cleanup routine. The explosion
loop has the correct 141-byte size, and the channel processor matches
through its last local pop. Resolve the sharing decision in the complete
translation unit before giving these three functions credit.

## Watcom input scanning

- [String scanning](../src/c/sscanf.c) initializes the input flags.
  Removing that store reproduces the 39-byte `vsscanf`, but the scanner
  reads those flags on entry. In [integer scanning](../src/c/scnf.c),
  moving the sign test before the digit-count check would reproduce EU's
  496-byte body while reading an unset sign on early EOF. Keep the flag
  initialization and the guarded sign read. Neither routine receives credit.

## Sound loader

In [sound.c](../src/c/sound.c) the original `LoadSound` passes the same
address in EAX and EBX to `allocache`. Calling a two-argument declaration
happens to produce those registers in this build, but the cache stores
the third argument as its lock pointer. Keep the compatible three-argument
[prototype](../src/c/cache1d.h). Watcom currently spills the file handle,
lengthening the function by 11 retail bytes and 13 September bytes.
Check the shared returns from `InitSoundInfo` and `LoadSong` into
`StartSwirly` again when that changes.

## Network and display code

- September's `set_fifo` starts after `UnInitSerial` and branches
  back to 111 bytes following `get_baud`. The first 91 bytes of
  `get_baud` match. Keep both entries and the fallthrough from
  `UnInitSerial` out of the count until the split layout matches.
  Retail has a similar split between `DumpRegisters` and `RaiseDTR`.
- September's `SyncUp` matches all 241 bytes with an unprototyped
  `MonoOut`. The calls pass the diagnostic in EAX and the optional
  number in EDX, but the formatter reads stack arguments. Establish a
  compatible interface before registering this code. The synchronization
  packet also uses one byte of a local receive buffer before any write.
  `UpdateInputs` branches back to the return in `SyncUp`. Check both
  functions together, including the four diagnostic strings in the
  [September catalog](../tools/september_net_diagnostics.py).
- [MonoOut](../src/c/mono.c) reuses the format parameter for the text
  cursor. In the original ESC path it reads signed bytes one through
  three after advancing the cursor. Confirm switch layout and the
  shared `MonoOpen` / `MonoInUse` entry before counting the whole unit.
