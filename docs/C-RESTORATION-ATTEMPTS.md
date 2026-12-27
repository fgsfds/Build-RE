# Unresolved C restoration attempts

## Device buttons

In `CONTROL_GetDeviceButtons`, Watcom inlines the mouse read. The original
jumps over both the CH clear and the read when the mouse is disabled.
The joystick path then replaces CH only if the joystick is enabled. With
both devices disabled the next loop therefore sees the incoming high byte
of ECX. An unconditional zero initializer changes the branch sequence.
Establish the caller and clock callback contract before representing that
path in C. Keep the routine outside the verified set until then.

## Keyboard interrupt

The private `KB_Isr` in [keyboard.c](../src/c/keyboard.c) has the original
452-byte extent, including its alignment byte. All 34 relocation sites
and their targets match in each release. Watcom clears the extended-key
flag through ESI. The originals use EBX. The register encodings at
`+0x1ac` and `+0x1ae` still differ. Keep the byte-sized control port
sample, the volatile pause counter with a separate post-increment and
the two queue writes for an extended key.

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

## Watcom format engines

- The US and September [output engine](../src/c/prtf.c) is 641 bytes
  through its first function. The call to `formstring` prepares the buffer,
  state and empty-string addresses in the opposite order. Both padding
  calls load their character first. The EU driver matches in full.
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

- September's `SyncUp` matches all 241 bytes with an unprototyped
  `MonoOut`. The calls pass the diagnostic in EAX and the optional
  number in EDX, but the formatter reads stack arguments. Establish a
  compatible interface before registering this code. The synchronization
  packet also uses one byte of a local receive buffer before any write.
  `UpdateInputs` branches back to the return in `SyncUp`. Check both
  functions together, including the four diagnostic strings in the
  [September catalog](../tools/september_net_diagnostics.py).
- [NetBIOS](../src/c/netbios.c) `hmiNETBIOSSendData` matches the
  384-byte extent. Four bytes differ where the 78-byte element index
  and the array address occupy opposite registers. The routine and all
  eight frame slots match the Watcom records. Changing the following
  packet address calculation to integer addition fixes this pair but
  changes the destination of the next add. Check both expressions
  together in the block starting at offset `0x8d` before accepting it.
- [MonoOut](../src/c/mono.c) reuses the format parameter for the text
  cursor. In the original ESC path it reads signed bytes one through
  three after advancing the cursor. Confirm switch layout and the
  shared `MonoOpen` / `MonoInUse` entry before counting the whole unit.
- [Bubbles](../src/c/bubbles.c) needs the sector-above load in AX before
  the signed sprite tag in EDX at offset 0x100 in the 415-byte handler.
  Both assertion strings resolve. All three constructors match.
