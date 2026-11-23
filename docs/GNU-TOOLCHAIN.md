# GNU assembly toolchain

`src/input_retail.s` uses symbolic GNU Intel syntax. The explicit `{load}`
selector chooses the historical register-copy direction encoding; ordinary
NASM register moves select a different, behaviorally equivalent encoding.
`{noimm8s}` excludes sign-extended byte immediates where the historical code
uses a full operand. These are documented GNU assembler
[encoding selectors](https://sourceware.org/binutils/docs/as/i386_002dMnemonics.html).

`{load}` also selects the general ModRM form of accumulator/immediate ALU
operations where the original compiler did not use the shorter accumulator
opcode. For example, the fixture for `{load} sub eax, 900` checks that choice
independently of any game executable.

Serial code needs an operand-size prefix before GS. The adjacent lines
`data16` and `mov eax, dword ptr gs:[eax]` encode the original
`mov ax, word ptr gs:[eax]` operation, including its partial-register write.
Keep them adjacent with no label or instruction between them. GNU assembler
warns about the intentional standalone prefix; exact source hashes and a
dedicated prefix-order fixture verify the resulting instruction.

Audio-library alignment also uses `{disp32} lea eax, [eax]` to retain a long
zero displacement. `.allow_index_reg` permits `eiz*1` to spell the no-index SIB
field explicitly, for example `{disp8} lea edx, [edx + eiz*1]`. The zero-index
field adds no effective address term. These choices preserve the original
alignment encodings without emitting instructions as data or patching output.
Zero-filled link alignment uses `.zero` with the absolute `CODE_ORG` and current
module offset, so it also works when a module starts at an unaligned address.

`tools/gnu_assembly.py` assembles fresh 32-bit objects, links external symbolic
addresses at the requested DOS code origin, and extracts the text between
source-defined `ps_module_start` and `ps_module_end` symbols. Linker `SUBALIGN(1)`
preserves unaligned routine origins. Assembler-added trailing section alignment
is excluded by those symbols, independently of expected game span sizes.
No historical executable is read, no instructions are emitted as data, and no
instruction bytes are patched after assembly.

Windows builds use the bundled tools and runtime DLLs in
[`tools/inputs/gnu`](../tools/inputs/gnu/), checked against
[`gnu.sha256`](../tools/inputs/gnu.sha256). They were extracted from these
official MSYS2 MinGW64 packages; source packages are available alongside them.
Licenses for each component are preserved in the bundled `licenses/` directory.
These are build tools, separate from the restored game code.

| Component | Package version | Binary package | Corresponding source |
| --- | --- | --- | --- |
| Binutils (`as`, `ld`, `objcopy`, `nm`) | 2.45-2 | [Package](https://repo.msys2.org/mingw/mingw64/mingw-w64-x86_64-binutils-2.45-2-any.pkg.tar.zst) | [Source](https://repo.msys2.org/mingw/sources/mingw-w64-binutils-2.45-2.src.tar.zst) |
| gettext runtime | 1.0-1 | [Package](https://repo.msys2.org/mingw/mingw64/mingw-w64-x86_64-gettext-runtime-1.0-1-any.pkg.tar.zst) | [Source](https://repo.msys2.org/mingw/sources/mingw-w64-gettext-1.0-1.src.tar.zst) |
| libiconv | 1.19.1-1 | [Package](https://repo.msys2.org/mingw/mingw64/mingw-w64-x86_64-libiconv-1.19.1-1-any.pkg.tar.zst) | [Source](https://repo.msys2.org/mingw/sources/mingw-w64-libiconv-1.19.1-1.src.tar.zst) |
| winpthreads | 14.0.0.r598.ge3d18511f-1 | [Package](https://repo.msys2.org/mingw/mingw64/mingw-w64-x86_64-libwinpthread-14.0.0.r598.ge3d18511f-1-any.pkg.tar.zst) | [Source](https://repo.msys2.org/mingw/sources/mingw-w64-winpthreads-14.0.0.r598.ge3d18511f-1.src.tar.zst) |
| zlib | 1.4-2 | [Package](https://repo.msys2.org/mingw/mingw64/mingw-w64-x86_64-zlib-1.4-2-any.pkg.tar.zst) | [Source](https://repo.msys2.org/mingw/sources/mingw-w64-zlib-1.4-2.src.tar.zst) |
| zstd | 1.5.7-2 | [Package](https://repo.msys2.org/mingw/mingw64/mingw-w64-x86_64-zstd-1.5.7-2-any.pkg.tar.zst) | [Source](https://repo.msys2.org/mingw/sources/mingw-w64-zstd-1.5.7-2.src.tar.zst) |

For a system installation, set `POWERSLAVE_GNU_BIN` to its executable directory,
or use GNU tools from PATH on non-Windows hosts. The pinned source-span hashes
remain mandatory with tool overrides. The new regression fixture checks load
and store encodings, symbolic immediate addresses, external relative calls,
and unaligned code origins without any historical game input.
