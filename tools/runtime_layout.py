"""Build and qualify the Watcom 10.5 small-model runtime members."""
from collections import Counter
import re

import omf_contributions
from rdh import ROOT
import verify_control as control


SOURCE = ROOT / "src/runtime"
MEMBERS = tuple("""
bits cmain386 div filelen flushall fmemcmp fmemcpy fmemset fputc fstrcpy fstrlen
ftell getch gtche inp inpw iobaddr memcpy min nmsize outp outpw rand rewind
strcat strchr strlen strncmp strncpy strtok tell tolower toupper vprintf
""".split())
STREAMS = ("flushall", "fputc", "ftell", "iobaddr", "rewind", "vprintf")
# The library publishes these alternate spellings at the same entry. WCC386
# emits only the canonical name. Resolve aliases before comparing both PUBDEF
# and local symbol lists, without introducing extra routines or code bytes.
ALIASES = {
    "tolower": (("tolower_", "_tolower_"),),
    "toupper": (("toupper_", "_toupper_"),),
    "nmsize": (("_nmsize_", "_msize_"),),
}


def compile_sources(compiler, runner, dosbox):
    sources = [SOURCE / f"{name}.c" for name in MEMBERS]
    flags = {name: ("/ms", "/r", "/zp1", "/5r") for name in MEMBERS}
    includes = {name: (("runtime/rtstream.h", "rtstream.h"),) for name in STREAMS}
    return control.compile_c_objects(sources, compiler, runner, dosbox, flags=flags, includes=includes)


def qualify(name, original, candidate):
    if name not in MEMBERS:
        raise ValueError(f"Unexpected Watcom runtime member {name}")
    return omf_contributions.qualify(name, original, candidate, aliases=ALIASES.get(name, ()))


# Explicit instruction text, offset in the complete _TEXT and the bytes there.
# Empty register constraints emit nothing. Intrinsics are compiler expansions.
INLINE = {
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
    for _, offset, pattern in sites:
        expected = bytes.fromhex(pattern)
        if code[offset:offset + len(expected)] != expected:
            raise ValueError(f"Runtime inline instructions differ in {name}")
        inline += len(expected)
    return inline


def placements(rows):
    """_fmemcpy has two distinct, live copies of the same CLIB member."""
    selected = [row for row in rows if row["member"] in MEMBERS]
    if (Counter(row["member"] for row in selected) != Counter((*MEMBERS, "fmemcpy"))
            or any(row["section"] != 1 for row in selected)
            or len({int(row["address"], 16) for row in selected}) != len(selected)
            or len({row["sha256"] for row in selected if row["member"] == "fmemcpy"}) != 1):
        raise ValueError("Unexpected Watcom runtime placements")
    return selected


def measure(image, rows):
    """Count complete qualified CLIB sections, excluding all DATA."""
    inline_bytes("rtstream.h", (SOURCE / "rtstream.h").read_text(encoding="ascii"), b"")
    report = {}
    for row in placements(rows):
        name = row["member"]
        start = image.file_offset(int(row["address"], 16))
        size = row["size"]
        source = (SOURCE / f"{name}.c").read_text(encoding="ascii")
        inline = inline_bytes(name, source, image.blob[start:start + size])
        report[row["address"]] = {"member": name, "bytes": size, "compiler": size - inline,
                                  "inline": inline}
    return report
