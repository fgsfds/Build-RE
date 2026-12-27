# Conventional Watcom build

This experiment links the complete random-number and CRC modules as a
separate DOS/4G subsystem. **Do not run the result.** It has no startup
module or stack. WLINK 10.0 reports warnings 1014 and 1023 for those
omissions. The [complete executable build](../../docs/INDEPENDENT-BUILD.md)
remains the default.

## Build inside DOS

Use an empty working directory. Copy [random.c](../../src/c/random.c),
[crc.c](../../src/c/crc.c), [ctstate.c](../../src/c/ctstate.c),
[crc16.c](../../src/c/crc16.c), the [makefile](makefile) and
[numbers.lnk](numbers.lnk) into it. Use the Watcom 10.0 GA files listed
in [tools.json](tools.json). For the tested isolated layout copy the listed
tools and startup files into the same directory by basename, except for
`BINB\wlsystem.lnk`, which stays in its subdirectory. Mount that directory
alone as drive C in [DOSBox Staging](../../docs/RESTORATION-WORKFLOW.md#compiler-environment).
The build itself needs only DOS and the Watcom tools.

```bat
C:
set WATCOM=C:\
set PATH=C:\;Z:\
wmake -h
```

The C compiler generates relocatable OMF objects with module-specific
options. WLIB builds `tables.lib` from the CRC table source. WLINK reads
the ordered response file and pulls the table into DGROUP. The makefile
has no Python step, historical game file, address inventory or binary fixup.

## Check from the host

The optional [checker](../../tools/check_conventional.py) stages these
inputs in a **new** directory under `work/`, runs the same build and
validates the result after WLINK exits. From the repository root, use the
[qualified compiler and runner paths](../../docs/RESTORATION-WORKFLOW.md#match-and-iterate).

```powershell
$fresh = "work/num-$([guid]::NewGuid().ToString('N'))"
python -B tools/check_conventional.py --build $fresh --watcom $watcom --dosbox $dosbox
```

The checker locates all eight functions from the map and compares each
module with its verified OMF and release symbols. For every release, 450
instruction bytes agree after accounting for independent DGROUP placement.
All 21 offset32 relocations have a two-byte target field. Their sites,
object, width, target and signed addend must match. All remaining instruction
bytes, including relative calls, must be identical. Padding and the 528
initialized data bytes receive no instruction credit.

The public symbols `randA`, `randB` and `randC` recover the three seed slots
in debug order. The former private definitions linked in reverse order.
Four initialized controller settings precede the CRC table, as in each
release. This preserves the table reference with a negative two-byte
addend. The table is generated from the reflected CRC-16 polynomial.

Independent fresh builds produced the same 15,888-byte `numerics.exe`
with SHA-256 `16d0f600904ccc26694e53ffcbb54ef222ae18697054643f09d096e5b9b76a90`.
OMF dependency timestamps and their record checksums may vary between
builds. The subsystem uses two LE objects. The full releases use three
and still need the real-mode handler, startup, remaining objects and
release-specific executable layout.
