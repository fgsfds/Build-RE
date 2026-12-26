"""Build and qualify the Watcom 10.5 small-model runtime members."""
from collections import Counter
from pathlib import Path
import re
import subprocess
import tempfile

import emu387
import omf_contributions
from rdh import ROOT
import verify_control as control


SOURCE = ROOT / "src/runtime"
C_MEMBERS = tuple("""
_clse allocfp atoi atol bits chdir chktty clock cmain386 div dosret fclose fgetc fgets filelen flush flushall fmemcmp fmemcpy
fmemset fopen fprintf fputc fputs fread fseek fstrcpy fstrlen ftell fwrite getch getenv gtche initfile inp inpw
int386 intx386 ioalloc iobaddr ioexit iomode isatt itoa kbhit lseek ltoa memcpy min nfree nheapwal nmalloc nmsize nrealloc
open outp outpw printf puts
qread qwrit rand read rewind setefg seterrno sprintf sscanf stack386 strcat strchr stricmp strlen strncmp
strncpy strnicmp strstr strtok tell time tolower toupper unlnk vprintf vsprintf write
""".split())
CLIB_ASSEMBLY = ("chint386", "drive386", "error386", "file386", "intxa386", "io386")
CLIB_MEMBERS = C_MEMBERS + CLIB_ASSEMBLY
ASSEMBLY_MEMBERS = CLIB_ASSEMBLY + emu387.MEMBERS
MEMBERS = CLIB_MEMBERS + emu387.MEMBERS
DATA_MEMBERS = ("iob",)
C_SOURCES = C_MEMBERS + DATA_MEMBERS
SOURCES = MEMBERS + DATA_MEMBERS
RADIX_DIGITS = b"0123456789abcdefghijklmnopqrstuvwxyz\0"
PREFIX_DATA = {"ITOA": len(RADIX_DIGITS), "LTOA": len(RADIX_DIGITS)}
HEADERS = {
    "rtparse.h": SOURCE / "rtparse.h",
    "rtstream.h": SOURCE / "rtstream.h",
    "rtregion.h": SOURCE / "rtregion.h",
    "rtargs.h": SOURCE / "rtargs.h",
    "rtput.h": SOURCE / "rtput.h",
    "rtmode.h": SOURCE / "rtmode.h",
    "rtwrite.h": SOURCE / "rtwrite.h",
    "dpmireg.h": SOURCE.parent / "dpmireg.h",
}
# The library publishes these alternate spellings at the same entry. WCC386
# emits only the canonical name. Resolve aliases before comparing both PUBDEF
# and local symbol lists, without introducing extra routines or code bytes.
ALIASES = {
    "itoa": (("itoa_", "_itoa_"),),
    "ltoa": (("ltoa_", "_ltoa_"),),
    "tolower": (("tolower_", "_tolower_"),),
    "toupper": (("toupper_", "_toupper_"),),
    "nfree": (("_nfree_", "free_"),),
    "nheapwal": (("_nheapwalk_", "_heapwalk_"),),
    "nmalloc": (("_nmalloc_", "malloc_"),),
    "nmsize": (("_nmsize_", "_msize_"),),
    "nrealloc": (("_nrealloc_", "realloc_"),),
    "lseek": (("lseek_", "_lseek_"),),
    "stricmp": (("stricmp_", "_stricmp_"), ("stricmp_", "strcmpi_")),
    "strnicmp": (("strnicmp_", "_strnicmp_"),),
}


def source_path(name):
    suffix = ".asm" if name in ASSEMBLY_MEMBERS else ".c"
    return SOURCE / (name + suffix)


def assemble(nasm, source, output):
    subprocess.run([str(nasm), "-f", "obj", "-Ox", "-Werror", "-o", str(output), str(source)],
                   check=True, timeout=30)


def compile_sources(compiler, runner, dosbox, nasm):
    sources = [source_path(name) for name in C_SOURCES]
    flags = {name: ("/ms", "/r", "/zp1", "/5r") for name in C_SOURCES}
    for name in ("atoi", "atol"):
        flags[name] += ("/ol",)
    includes = {}
    for path in sources:
        names = re.findall(r'^#include "([^"]+)"', path.read_text(encoding="ascii"), re.M)
        includes[path.stem] = tuple((HEADERS[n].relative_to(SOURCE.parent).as_posix(), n)
                                    for n in names)
    objects = control.compile_c_objects(sources, compiler, runner, dosbox, flags=flags, includes=includes)
    with tempfile.TemporaryDirectory(prefix="deer-runtime-") as tmp:
        for name in ASSEMBLY_MEMBERS:
            output = Path(tmp) / (name + ".obj")
            assemble(nasm, source_path(name), output)
            objects[name] = output.read_bytes()
    return objects


def qualify(name, original, candidate):
    if name not in SOURCES:
        raise ValueError(f"Unexpected Watcom runtime member {name}")
    if name in emu387.MEMBERS:
        return emu387.qualify(name, original, candidate)
    return omf_contributions.qualify(name, original, candidate, aliases=ALIASES.get(name, ()))


# Explicit instruction text, offset in the complete _TEXT and the bytes there.
# Empty register constraints emit nothing. Intrinsics are compiler expansions.
INLINE = {
    "itoa": (('"xor edx,edx" "div dword ptr [ebx]" "mov [ebx],eax"', 0x43, "31d2f7338903"),),
    "ltoa": (('"xor edx,edx" "div dword ptr [ebx]" "mov [ebx],edx"', 0x43, "31d2f7338913"),),
    "_clse": (('"int 21h" "rcl eax,1" "ror eax,1"', 9, "cd21d1d0d1c8"),),
    "chdir": (('"int 21h" "rcl eax,1" "ror eax,1"', 5, "cd21d1d0d1c8"),),
    "isatt": (('"mov al,0" "mov ah,44h" "int 21h" "rcl edx,1" "ror edx,1"', 5,
               "b000b444cd21d1d2d1ca"),),
    "lseek": (('"mov ah,42h"', 13, "b442"),
              ('"int 21h" "mov ss:[edi],ax" "mov ss:[edi+2],dx" "rcl eax,1" "ror eax,1"', 20,
               "cd21663689076636895702d1d0d1c8")),
    "kbhit": (('"int 21h"', 17, "cd21"),),
    "open": (('"int 21h" "rcl eax,1" "ror eax,1"', (0x5b, 0x17c), "cd21d1d0d1c8"),
             ('"int 21h" "rcl eax,1" "ror eax,1"', (0x9f, 0xdb, 0x15d), "cd21d1d0d1c8"),
             ('"int 21h" "rcl eax,1" "ror eax,1"', 0xca, "cd21d1d0d1c8"),
             ('"int 21h" "rcl eax,1" "ror eax,1"', 0x13e, "cd21d1d0d1c8"),
             ('"mov al,0"', 0x22f, "b000"),
             ('"int 21h" "rcl edx,1" "ror edx,1"', 0x233, "cd21d1d2d1ca"),
             ('"int 21h" "rcl edx,1" "ror edx,1"', 0x25b, "cd21d1d2d1ca"),
             ('"mov dh,0"', 0x255, "b600")),
    "qread": (('"int 21h" "rcl eax,1" "ror eax,1"', 7, "cd21d1d0d1c8"),),
    "qwrit": (('"int 21h" "rcl dx,1" "ror dx,1"', 0x23, "cd2166d1d266d1ca"),
              ('"int 21h" "rcl eax,1" "ror eax,1"', 0x4d, "cd21d1d0d1c8")),
    "read": (('"int 21h" "rcl eax,1" "ror eax,1"', (0x41, 0x73), "cd21d1d0d1c8"),),
    "write": (('"int 21h" "rcl dx,1" "ror dx,1"', 0x49, "cd2166d1d266d1ca"),
              ('"int 21h" "rcl eax,1" "ror eax,1"', (0x7f, 0x117, 0x171, 0x1a3), "cd21d1d0d1c8"),
              ('"sub esp,eax"', 0xd7, "29c4")),
    "unlnk": (('"int 21h" "rcl eax,1" "ror eax,1"', 5, "cd21d1d0d1c8"),),
    "cmain386": (('"sub esp,eax"', 27, "29c4"),),
    "fputc": (('"push ebp" "mov ebx, eax"', 4, "5589c3"),
              ('"pop ebp"', 158, "5d"),
              ('"mov ebp, dword ptr [edx+14h]"', 90, "8b6a14")),
    "getch": (('"int 21h"', 20, "cd21"),),
    "gtche": (('"int 21h"', 20, "cd21"),),
    "inp": (('"sub eax,eax" "in al,dx"', 3, "29c0ec"),),
    "inpw": (('"sub eax,eax" "in ax,dx"', 3, "29c066ed"),),
    "outp": (('"out dx,al"', 7, "ee"),),
    "outpw": (('"out dx,ax"', 7, "66ef"),),
}


# A single pragma may be expanded at multiple sites within a member.
def inline_sites(name):
    for _, positions, pattern in INLINE.get(name, ()):
        expected = bytes.fromhex(pattern)
        for offset in positions if isinstance(positions, tuple) else (positions,):
            yield offset, expected


def inline_bytes(name, source, code):
    source = source.replace("\\\n", " ")
    if re.search(r"\b_*asm\b|\b__emit\b", source, re.I):
        raise ValueError(f"Unreviewed assembly block in runtime {name}")
    bodies = re.findall(r"^\s*#\s*pragma\s+aux\s+\w+\s*=\s*(.*)$", source, re.M | re.I)
    instructions = [re.split(r"\b(?:parm|value|modify)\b", body, maxsplit=1)[0].strip() for body in bodies]
    sites = INLINE.get(name, ())
    if [s for s in instructions if s] != [s for s, _, _ in sites]:
        raise ValueError(f"Unreviewed runtime inline instructions in {name}")
    inline = 0
    for offset, expected in inline_sites(name):
        if code[offset:offset + len(expected)] != expected:
            raise ValueError(f"Runtime inline instructions differ in {name}")
        inline += len(expected)
    return inline


def placements(rows):
    """_fmemcpy has two distinct, live copies of the same CLIB member."""
    selected = [row for row in rows if row["member"] in CLIB_MEMBERS]
    if (Counter(row["member"] for row in selected) != Counter((*CLIB_MEMBERS, "fmemcpy"))
            or any(row["section"] != 1 for row in selected)
            or len({int(row["address"], 16) for row in selected}) != len(selected)
            or len({row["sha256"] for row in selected if row["member"] == "fmemcpy"}) != 1):
        raise ValueError("Unexpected Watcom runtime placements")
    return selected


def data_placements(rows):
    """These members contribute initialized data and no executable bytes."""
    selected = [row for row in rows if row["member"] in DATA_MEMBERS]
    if (Counter(row["member"] for row in selected) != Counter(DATA_MEMBERS)
            or any(row["section"] != 4 for row in selected)):
        raise ValueError("Unexpected Watcom data placements")
    return selected


def measure(image, rows):
    """Count complete qualified CLIB sections, excluding all DATA."""
    for name, path in HEADERS.items():
        inline_bytes(name, path.read_text(encoding="ascii"), b"")
    report = {}
    for row in placements(rows):
        name = row["member"]
        start = image.file_offset(int(row["address"], 16))
        size = row["size"]
        code = image.blob[start:start + size]
        data = PREFIX_DATA.get(name.upper(), 0)
        if data and code[:data] != RADIX_DIGITS:
            raise ValueError(f"Unexpected radix alphabet in {name}")
        assembly = size if name in ASSEMBLY_MEMBERS else 0
        inline = 0
        if not assembly:
            source = source_path(name).read_text(encoding="ascii")
            inline = inline_bytes(name, source, code)
        report[row["address"]] = {"member": name, "bytes": size, "data_bytes": data,
                                  "compiler": size - assembly - inline - data,
                                  "inline": inline, "assembly": assembly}
    return report
