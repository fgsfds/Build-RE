# Conventional Watcom build

The [makefile](makefile) builds two independent DOS/4G subsystems. WCC386
produces relocatable OMF objects. WLINK places them from ordered response
files and emits the LE fixups. Neither target reads game binaries or uses
Python, placement inventories or post-link changes during the build.
The [complete executable build](../../docs/INDEPENDENT-BUILD.md) remains
the default for all three releases.

| Target | Verified instructions per release | Native LE records in those instructions |
| --- | ---: | ---: |
| [Numeric routines](numbers.lnk) | 975 | 29 |
| [Cache and group files](cache.lnk) | 1,951 | 134 |
| Total | 2,926 | 163 |

**Do not run `numerics.exe`.** It has no startup module or stack. WLINK 10.0
reports warnings 1014 and 1023. Only `cache.exe` has a real startup module,
stack and [unit test entry](ctest.c). Neither file is the game.

## Build inside DOS

Use an empty working directory. Copy the makefile and the Watcom 10.0 GA
files listed in [tools.json](tools.json) by basename, except for
`BINB\wlsystem.lnk`, which stays in its subdirectory. Add the sources from
`src/c` and the local inputs for each desired target.

| Target | C sources and headers | Local inputs |
| --- | --- | --- |
| `numerics.exe` | `random.c`, `trigdat.c`, `trigdat.h`, `ctstate.c`, `crc.c`, `abs.c`, `crc16.c` | [numbers.lnk](numbers.lnk) |
| `cache.exe` | `grpslot.c`, `grpslot.h`, `cache1d.c`, `cache1d.h` | [cache.lnk](cache.lnk), [ctest.c](ctest.c), Watcom 10.0 GA `LIB386\DOS\clib3r.lib` |

Copy the [verified vendor library](../../docs/RUNTIME-CONST-ALIGNMENT.md#archived-declarations-and-complete-contents)
as `clib3r.lib` for the cache target. Mount the isolated directory as drive
C in [DOSBox Staging](../../docs/RESTORATION-WORKFLOW.md#compiler-environment).
Run the desired WMAKE command after setting the environment.

```bat
C:
set WATCOM=C:\
set PATH=C:\;Z:\
wmake -h numerics.exe
wmake -h cache.exe
```

## Check from the host

Use the [qualified compiler and runner paths](../../docs/RESTORATION-WORKFLOW.md#match-and-iterate).
These optional checks stage each target in a fresh directory, run the same
WMAKE command and validate the map, objects and output after WLINK exits.

```powershell
$fresh = [guid]::NewGuid().ToString('N')
python -B tools/check_conventional.py --build "work/num-$fresh" --watcom $watcom --dosbox $dosbox
python -B tools/check_cache_link.py --build "work/cache-$fresh" --watcom $watcom --dosbox $dosbox --run-test
```

Omit `--run-test` to skip the allocator test. With it, the checker starts a
new windowless process only after the compiler exits. It runs the verified
test image with the pinned DOS extender in a separate directory and checks
the return code and completion message. It stages no game or assets.

## What matches

The [numeric checker](../../tools/check_conventional.py) verifies all 13
entries across the random, angle, CRC and integer magnitude modules. WLIB
builds `tables.lib` from [the CRC polynomial](../../src/c/crc16.c).
The controller defaults still precede its table, preserving the negative
two-byte addend. The [angle model](../../tools/angle_table.py) checks all
2,048 entries independently. The three seed symbols preserve their debug
order. The cross-module call from `AngleDelta` to `abs` resolves through WLINK.

The [cache checker](../../tools/check_cache_link.py) verifies all ten
entries, 30 relative calls, 134 data references, the 262-byte string block,
24 bytes of initial state and 49,680 bytes of uninitialized storage.
With all arrays in one unit, Watcom 10 placed `cachelock` before
`filehandle` despite reordering the declarations. Linking [the file slots](../../src/c/grpslot.c)
first restores the original public offsets within the cache storage.

The cache test links Watcom's `clib3r.lib` conventionally. The CRT supplies
`_cstart_` and a 4 KiB stack. Of its 12,243 CODE bytes, 1,951 come from the
restored cache, 245 from the test and 10,047 from the vendor runtime and
its layout. The last two contributions earn no C or WLINK credit. The
[full builds](../../docs/C-RESTORATION-PROGRESS.md#measured-coverage)
consume no precompiled code.

The [shared verifier](../../tools/wlink_verification.py) compares OMF
contributions with the map, checks symbolic call destinations and validates
the LE sites, classes, widths, targets and signed addends. Compact DGROUP
placements can shorten the stored target field to 16 bits. The relocated
operand is still 32 bits. The C verifier independently checks each release's
original field widths and addresses. Both experiments use two LE objects.
The full releases require three, including the real-mode handler.

Independent fresh builds reproduced these complete files. OMF dependency
timestamps and record checksums can vary.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `numerics.exe` | 19,984 | `ff3571be7edb8e4268e50cb7155982726e95ee866ff68370a8989a8d521d564f` |
| `cache.exe` | 26,778 | `b3af743c577992975cc0732267dc7205eceafa4898b7b86f0117a4bf72c161ed` |
