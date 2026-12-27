# Unresolved C restoration attempts

## Run-list returns

In [runlist.c](../src/c/runlist.c), the original cleanup and explosion
loops share the final register restores in the channel processor. Watcom
currently emits the common return in the cleanup routine. The explosion
loop has the correct 141-byte size, and the channel processor matches
through its last local pop. Resolve the sharing decision in the complete
translation unit before giving these three functions credit.

## Network and display code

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
- [Bubbles](../src/c/bubbles.c) still needs the September constructor
  register order and the sector-above load before the sprite tag check
  in all three message handlers. Both assertion strings now resolve.
- `mathutil.c` uses `#pragma aux` `FixedMul`/`FixedDiv` inline instructions.
