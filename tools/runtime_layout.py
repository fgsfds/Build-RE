"""Build and qualify the small-model members from the Watcom 10.5 libraries."""
from collections import Counter
from pathlib import Path
import re
import struct
import subprocess
import tempfile

import emu387
import omf_contributions
from rdh import ROOT
import verify_control as control


SOURCE = ROOT / "src/runtime"
CLIB_C = tuple("""
_clse accss allocfp asctime atexit atoi atol bits chdir chipbug chk8087 chktty cinit clock close cmain386 d_getvec d_setvec div dosret
efgfmt enterdb errno exit fclose fgetc fgets filelen flush flushall fmemcmp fmemcpy fmemset fopen fprintf fprtf fputc
fputs fread fseek fstrcpy fstrlen ftell fwrite getch getenv gmtime grownear gtche gtctm gtpid heapen hook387 initargv initfile inp inpw int386 intd386
intx386 ioalloc iobaddr ioexit iomode isatt itoa kbhit ljmphdl localtim lseek ltoa memcpy min mktime nexpand nfree nheapwal
nmalloc nmemneed nmsize noefgfmt nrealloc open outp outpw printf prtf puts qread qwrit rand read remove rewind save8087 sbrk386 scnf segread
setefg setenvp seterrno sprintf sscanf stack386 strcat strchr strcpy strerror stricmp strlen strncmp strncpy
strnicmp strstr strtok strtol tell time timeutil tolower toupper tzset unlnk vprintf vsprintf write xmsg
""".split())
CLIB_ASSEMBLY = ("__stos", "amodf386", "chint386", "chipd32", "clockxib", "cmp386",
                 "crwd386", "cstrt386", "disable", "drive386",
                 "enable", "error386", "fdfs386", "file386", "ini87386", "inirt386",
                 "intxa386", "io386", "memalloc", "set386", "stjmp386", "stk386")
CLIB_MEMBERS = CLIB_C + CLIB_ASSEMBLY
MATH_C = ("_matherr", "cnvs2d", "cvt", "floor", "frexp", "ftos", "leadzero", "log87e",
          "math2err", "matherr", "nan_inf", "scale", "strtod")
# Only the full producer has the 10.0b compiler. Its /fpd sequence omits
# the PUSHFD/POPFD around the two guarded floating-point divisions.
WATCOM_100B = ("scale",)
MATH_ASSEMBLY = ("__mtherr", "dosinite", "fchop", "i64ts386", "log387", "modf387")
MATH_MEMBERS = MATH_C + MATH_ASSEMBLY
C_MEMBERS = CLIB_C + MATH_C
ASSEMBLY_MEMBERS = CLIB_ASSEMBLY + MATH_ASSEMBLY + emu387.MEMBERS
MEMBERS = CLIB_MEMBERS + MATH_MEMBERS + emu387.MEMBERS
# Only live initialized data contributes from these objects. Keep the correct
# OMF section for each member even though all end up in LE object three.
CLIB_DATA = {"istable": 3, "hugeval": 3, "iob": 4, "umaskval": 4, "8087cw": 4, "amblksiz": 4,
             "argcv386": 2, "_8087386": 2, "environ": 2, "chipvar": 2,
             "stinit": 5, "fltused": 4}
MATH_DATA = {"fpow10": 3}
DATA_SECTIONS = CLIB_DATA | MATH_DATA
DATA_MEMBERS = tuple(DATA_SECTIONS)
DATA_ASSEMBLY = ("argcv386", "_8087386", "environ", "chipvar", "stinit", "fltused")
# These providers reserve BSS or publish an absolute symbol. They have no
# stored bytes to place in the retail image.
BSS_MEMBERS = ("___argc", "heapmod", "minreal")
LINK_ONLY = BSS_MEMBERS + ("seg386",)
ASSEMBLY_SOURCES = ASSEMBLY_MEMBERS + DATA_ASSEMBLY + ("seg386",)
C_SOURCES = C_MEMBERS + tuple(n for n in DATA_MEMBERS if n not in DATA_ASSEMBLY) + BSS_MEMBERS
SOURCES = MEMBERS + DATA_MEMBERS + LINK_ONLY
BUNDLED_SOURCES = tuple(n for n in SOURCES if n not in WATCOM_100B)
RADIX_DIGITS = b"0123456789abcdefghijklmnopqrstuvwxyz\0"
PREFIX_DATA = {"ITOA": len(RADIX_DIGITS), "LTOA": len(RADIX_DIGITS)}
# The call over the power table puts its CS-relative address on the stack.
# Each unsigned integer is a pair of little-endian dwords, high dword first.
POWER_TABLE = b"".join(struct.pack("<II", v >> 32, v & 0xffffffff)
                       for v in (0, *(10**i for i in range(20)), (1 << 64) - 1))
# Non-instructions inside _TEXT. WVIDEO follows the trap's short jump.
TEXT_DATA = {"i64ts386": (0x114, POWER_TABLE), "enterdb": (0x14, b"WVIDEO")}
EMBEDDED_DATA = {n.upper(): len(data) for n, (_, data) in TEXT_DATA.items()}
EMBEDDED_DATA[emu387.NAME.upper()] = emu387.DATA_BYTES
# The startup jump skips the copyright, alignment, BEGTEXT pointer and
# console name. The exit handler ends before the aligned __GETDS entry.
# The last word is a writable selector. BEGTEXT has its own null-call trap.
STARTUP = "cstrt386"
STARTUP_PADDING = b"\x8d\x40\x00"
STARTUP_DATA = {
    1: ((2, b"WATCOM C/C++32 Run-Time system. (c) Copyright by WATCOM International Corp. "
            b"1988-1995. All rights reserved." + STARTUP_PADDING + struct.pack("<I", 3) + b"con\0"),
        (713, STARTUP_PADDING), (725, bytes(2))),
    3: ((3, b"\x90" * 13),),
}
EMBEDDED_DATA[STARTUP.upper()] = sum(len(data) for _, data in STARTUP_DATA[1])
HEADERS = {
    "rtbreak.h": SOURCE / "rtbreak.h",
    "rtcvt.h": SOURCE / "rtcvt.h",
    "rtdouble.h": SOURCE / "rtdouble.h",
    "rterror.h": SOURCE / "rterror.h",
    "rtdigits.h": SOURCE / "rtdigits.h",
    "rtexit.h": SOURCE / "rtexit.h",
    "rtparse.h": SOURCE / "rtparse.h",
    "rtstream.h": SOURCE / "rtstream.h",
    "rttime.h": SOURCE / "rttime.h",
    "rtregion.h": SOURCE / "rtregion.h",
    "rtargs.h": SOURCE / "rtargs.h",
    "rtput.h": SOURCE / "rtput.h",
    "rtscan.h": SOURCE / "rtscan.h",
    "rtmode.h": SOURCE / "rtmode.h",
    "rtwrite.h": SOURCE / "rtwrite.h",
    "dpmireg.h": SOURCE.parent / "dpmireg.h",
}
# The library publishes these alternate spellings at the same entry. WCC386
# emits only the canonical name. Resolve aliases before comparing both PUBDEF
# and local symbol lists, without introducing extra routines or code bytes.
ALIASES = {
    "accss": (("access_", "_access_"),),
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
    suffix = ".asm" if name in ASSEMBLY_SOURCES else ".c"
    return SOURCE / (name + suffix)


def assemble(nasm, source, output):
    subprocess.run([str(nasm), "-f", "obj", "-Ox", "-Werror",
                    "-I", str(source.parent) + "/", "-o", str(output), str(source)],
                   check=True, timeout=30)


def compile_sources(compiler, runner, dosbox, nasm):
    sources = [source_path(name) for name in C_SOURCES if name in BUNDLED_SOURCES]
    flags = {path.stem: ("/ms", "/r", "/zp1", "/5r") for path in sources}
    for name in ("atexit", "atoi", "atol", "ftos", "grownear", "nexpand", "prtf",
                 "sbrk386", "strtod", "strtol", "tzset"):
        flags[name] += ("/ol",)
    for name in ("initargv", "setenvp"):
        flags[name] += ("/ola",)
    for name in ("efgfmt", "scnf"):
        flags[name] += ("/fpc", "/ol", "/zl")
    for name in (*MATH_C, *MATH_DATA, "chipbug"):
        if name in WATCOM_100B:
            continue
        flags[name] += ("/fpi87", "/zl")
        if name != "nan_inf":
            flags[name] += ("/of",)
    includes = {}
    for path in sources:
        names = re.findall(r'^#include "([^"]+)"', path.read_text(encoding="ascii"), re.M)
        includes[path.stem] = tuple((HEADERS[n].relative_to(SOURCE.parent).as_posix(), n)
                                    for n in names)
    objects = control.compile_c_objects(sources, compiler, runner, dosbox, flags=flags, includes=includes)
    with tempfile.TemporaryDirectory(prefix="deer-runtime-") as tmp:
        for name in ASSEMBLY_SOURCES:
            output = Path(tmp) / (name + ".obj")
            assemble(nasm, source_path(name), output)
            objects[name] = output.read_bytes()
    return objects


def division_contribution(blob, *, archive=False):
    """Check CHIPD32's private procedures through their near calls.

    The archive has three LPUBDEFs. NASM keeps these labels internal. Both
    objects must reach the same entries and publish only the six ABI names.
    """
    groups = []
    sections, labels = omf_contributions.read_object(
        blob, include_static=True, track_data=True, groups=groups)
    publics = omf_contributions.read_object(blob)[1]
    if (groups != [("DGROUP", (3, 5, 4, 2))] or len(sections) != 6
            or not all(all(s["initialized"]) for s in sections[1:])
            or omf_contributions.read_externals(blob) != [None]):
        raise ValueError("Unexpected CHIPD32 segments or dependencies")
    code = sections[1]["data"]
    entries = {name: off for seg, off, name in publics if seg == 1}
    if len(publics) != 6 or len(entries) != 6:
        raise ValueError("Unexpected CHIPD32 public entries")

    def target(caller, offset):
        pos = entries.get(caller, len(code)) + offset
        if pos + 5 > len(code) or code[pos] != 0xe8:
            raise ValueError(f"Missing CHIPD32 call in {caller}")
        return pos + 5 + struct.unpack_from("<i", code, pos + 1)[0]

    private = [(1, target("__fdiv_chk", 10), "fdiv_main_routine")]
    for suffix, helper in (("", "__fdivp_sti_st"), ("r", "__fdivrp_sti_st")):
        # Both paths (with and without a spill) for each memory width.
        calls = {target("__fdiv_m" + size + suffix, off)
                 for size in ("32", "64") for off in (30, 51)}
        if len(calls) != 1:
            raise ValueError("Inconsistent CHIPD32 memory helpers")
        private.append((1, calls.pop(), helper))
    if labels != publics + private and (archive or labels != publics):
        raise ValueError("Unexpected CHIPD32 private entries")
    # The archive emits DATA32 before _TEXT. Preserve field order in each.
    fields = sorted(omf_contributions.read_fixups(blob), key=lambda f: f.segment)
    return sections, publics, private, fields


def startup_contribution(blob):
    """Qualify Watcom's single entry, two code segments and DGROUP as a unit."""
    groups = []
    sections, publics = omf_contributions.read_object(blob, track_data=True, groups=groups)
    if (len(sections) != 19 or sections[1]["name"] != "_TEXT"
            or (1, 0, "_cstart_") not in publics
            or omf_contributions.read_object(blob, include_static=True)[1] != publics):
        raise ValueError("Unexpected Watcom startup sections or symbols")

    # Both MODEND encodings select _TEXT:0. The original 16-bit record
    # takes the frame from the target. NASM gives the frame explicitly.
    pos = 0
    while pos < len(blob):
        kind, length = struct.unpack_from("<BH", blob, pos)
        end = pos + 3 + length
        if kind in (0x8a, 0x8b):
            expected = b"\xc1\x50\x01\0\0" if kind == 0x8a else b"\xc1\0\x01\x01\0\0\0\0"
            if end != len(blob) or blob[pos + 3:end - 1] != expected:
                raise ValueError("Unexpected Watcom startup entry")
            break
        pos = end
    else:
        raise ValueError("Missing Watcom startup entry")

    # Each assembler orders PUBDEF groups by segment differently. Retain
    # symbol order inside each group and all EXTDEF indices and FIXUPPs.
    return (sections, groups, sorted(publics, key=lambda row: row[0]),
            omf_contributions.read_externals(blob), omf_contributions.read_fixups(blob))


def startup_state(blob, *, archive=False):
    """NASM keeps the default FPE handler private. Check its only pointer."""
    sections, labels, publics, externals, fields = omf_contributions.contributions("crwd386", blob)
    private = [(1, 0, "__null_FPE_rtn")]
    if labels != publics + private and (archive or labels != publics):
        raise ValueError("Unexpected CRWD386 private entries")
    if (len(sections) != 2 or sections[0]["data"] != b"\xc3"
            or sections[1]["data"][61:] != bytes(4) or len(fields) != 1):
        raise ValueError("Unexpected CRWD386 default FPE handler")
    ref = fields[0]
    if (ref.segment, ref.offset, ref.width, ref.location, ref.relative,
            ref.target, ref.displacement) != (2, 61, 4, 9, False, (0, 1), 0):
        raise ValueError("Unexpected CRWD386 FPE pointer")
    return sections, publics, externals, fields


def qualify(name, original, candidate):
    if name not in SOURCES:
        raise ValueError(f"Unexpected Watcom runtime member {name}")
    if name == STARTUP:
        if startup_contribution(original) != startup_contribution(candidate):
            raise ValueError("Watcom startup sections, symbols or fixups differ")
        return candidate
    if name == "chipd32":
        if division_contribution(original, archive=True) != division_contribution(candidate):
            raise ValueError("CHIPD32 sections, symbols or fixups differ")
        return candidate
    if name in emu387.MEMBERS:
        return emu387.qualify(name, original, candidate)
    if name in DATA_ASSEMBLY or name in ("clockxib", "crwd386", "seg386", "inirt386", "stk386", "memalloc"):
        before, after = [], []
        omf_contributions.read_object(original, groups=before)
        omf_contributions.read_object(candidate, groups=after)
        if before != after:
            raise ValueError(f"Runtime groups differ for {name}")
    if name == "crwd386":
        if startup_state(original, archive=True) != startup_state(candidate):
            raise ValueError("CRWD386 sections, symbols or fixups differ")
        return candidate
    # The stack checker and clock entry emit XI before _TEXT in the archive.
    # NASM writes _TEXT first and keeps the order within each.
    return omf_contributions.qualify(name, original, candidate,
                                     aliases=ALIASES.get(name, ()),
                                     group_by_segment=name in ("stk386", "clockxib"))


def break_sites(limit, dos, dpmi):
    """Expansions of the three rtbreak.h helpers, in declaration order."""
    return (
        ('"xor eax,eax" "mov ax,ds" "lsl eax,eax"', limit, "31c0668cd80f03c0"),
        ('"int 21h" "sbb ebx,ebx" "not ebx" "and eax,ebx"', dos, "cd2119dbf7d321d8"),
        ('"mov ah,5" "mov al,1" "int 31h" "sbb eax,eax" "inc eax" "je short done" '
         '"mov ax,bx" "shl eax,16" "mov ax,cx" "mov [eax],di" "mov [eax+2],si" "done:"',
         dpmi, "b405b001cd3119c04074106689d8c1e0106689c866893866897002"),
    )


# Explicit instruction text, offset in the complete _TEXT and the bytes there.
# Empty register constraints emit nothing. Intrinsics are compiler expansions.
INLINE = {
    # Review the header itself, then every expansion in each calling member.
    "rtbreak.h": break_sites((), (), ()),
    "grownear": break_sites((0x23e, 0x455), 0x37f, 0x272) + (
        ('"mov ah,5" "mov al,2" "int 31h"', 0x7e, "b405b002cd31"),
        ('"push es" "mov es,ax" "mov ah,49h" "int 21h" "rcl eax,1" "ror eax,1" "pop es"',
         (0x88, 0x2f6), "068ec0b449cd21d1d0d1c807"),
        ('"mov di,[eax]" "mov si,[eax+2]" "mov ah,5" "mov al,3" "int 31h" "sbb eax,eax" '
         '"inc eax" "je short done" "mov ax,bx" "shl eax,16" "mov ax,cx" "mov [eax],di" '
         '"mov [eax+2],si" "done:"', 0x107,
         "668b38668b7002b405b003cd3119c04074106689d8c1e0106689c866893866897002"),
        ('"mov ah,48h" "int 21h" "rcl eax,1" "ror eax,1"', (0x2d4, 0x2e8), "b448cd21d1d0d1c8"),
        ('"mov ah,0" "mov al,6" "int 31h" "mov eax,ecx" "shl eax,16" "mov ax,dx"',
         0x306, "b400b006cd3189c8c1e0106689d0"),
    ),
    "sbrk386": break_sites(0xa9, 0x71, 0x4f) + (
        ('"mov ah,0edh" "int 21h" "shl eax,31" "and edi,0ffffh" "or edi,eax"',
         0xfb, "b4edcd21c1e01f81e7ffff000009c7"),
        ('"mov ax,ds"', (0xf5, 0x120, 0x175), "668cd8"),
        ('"mov ah,4ah" "int 21h" "rcl eax,1" "ror eax,1"', (0x114, 0x127), "b44acd21d1d0d1c8"),
    ),
    "enterdb": (
        ('"push edx" "push eax" "int 3" "jmp short done" "db \'WVIDEO\'" "done:"',
         0xf, "5250cceb06"),
        ('"add esp,8"', 0x1f, "83c408"),
    ),
    "accss": (('"mov ah,43h" "int 21h" "jc done" "test bl,2" "jz done" "test cl,1" '
               '"jz done" "mov al,0" "mov ah,6" "stc" "done:" "sbb ecx,ecx" "mov cx,ax" '
               '"mov eax,ecx"', 8, "b443cd21720ff6c302740af6c1017405b000b406f919c96689c189c8"),),
    "d_getvec": (('"push es" "int 21h" 0x8c 0xc2 "pop es" "mov eax,ebx"', 0x27, "06cd218cc20789d8"),),
    "d_setvec": (('"push ds" "mov ds,cx" "mov cl,al" "mov al,4" "mov ah,25h" "int 21h" "pop ds"',
                  0x15, "1e8ed988c1b004b425cd211f"),
                 ('"push ds" "mov ds,cx" "mov ah,25h" "int 21h" "pop ds"', 0x23, "1e8ed9b425cd211f")),
    "gtctm": (('"mov ah,2ah" "int 21h" "sub cx,1900" "mov ch,al" "shl ecx,16" "mov cx,dx"',
               (9, 0x6d), "b42acd216681e96c0788c5c1e1106689d1"),
              ('"mov ah,2ch" "int 21h" "shl ecx,16" "mov cx,dx"', 0x3a, "b42ccd21c1e1106689d1")),
    "chk8087": (
        ('"fsave [eax]" "fwait"', 0, "9bdd309b"),
        ('"frstor [eax]" "fwait"', 5, "dd209b"),
        ('0x2b 0xc0 "push eax" "fninit" "fnstcw word ptr [esp]" "pop eax" 0x8a 0xc4',
         0x55, "2bc050dbe3d93c24588ac4"),
    ),
    "hook387": (
        ('"mov ax,1600h" "int 2fh"', 9, "66b80016cd2f"),
        ('"mov ah,0fah" "int 2fh"', (0x27, 0x3b, 0x54, 0x68, 0xed, 0xf9), "b4facd2f"),
        ("0x8c 0xc8", (0x58, 0xe3), "8cc8"),
        ('"push es" "int 31h" "sbb eax,eax" "pop es"', 0x86, "06cd3119c007"),
        ('"mov eax,cr0"', (0xb4, 0x11b), "0f20c0"),
        ('"mov cr0,eax"', (0xbb, 0x120), "0f22c0"),
        ('"mov ah,30h" "int 21h"', (0xbe, 0x123), "b430cd21"),
    ),
    "intd386": (('"push ebp" "push edx" "mov eax,[edi]" "mov ebx,[edi+4]" "mov ecx,[edi+8]" '
                 '"mov edx,[edi+12]" "mov esi,[edi+16]" "mov edi,[edi+20]" "clc" "int 21h" '
                 '"mov ebp,edi" "pop edi" "mov [edi],eax" "mov [edi+4],ebx" "mov [edi+8],ecx" '
                 '"mov [edi+12],edx" "mov [edi+16],esi" "mov [edi+20],ebp" "sbb eax,eax" '
                 '"pop ebp"', 9, "55528b078b5f048b4f088b570c8b77108b7f14f8cd2189fd5f8907895f04"
                 "894f0889570c897710896f1419c05d"),),
    "segread": (("0x8c 0xc8", 3, "8cc8"), ("0x8c 0xd8", 9, "8cd8"),
                ("0x8c 0xc0", 15, "8cc0"), ("0x8c 0xd0", 20, "8cd0"),
                ("0x8c 0xe0", 26, "8ce0"), ("0x8c 0xe8", 32, "8ce8")),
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
    "strcpy": (('"push eax" "copy_next:" "mov cl,[edx]" "mov [eax],cl" "cmp cl,0" '
                '"je short copy_done" "mov cl,[edx+1]" "add edx,2" "mov [eax+1],cl" '
                '"add eax,2" "cmp cl,0" "jne short copy_next" "copy_done:" "pop eax"',
                1, "508a0a880880f90074118a4a0183c20288480183c00280f90075e658"),),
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
    if '#include "rtbreak.h"' in source:
        source = source.replace('#include "rtbreak.h"', HEADERS["rtbreak.h"].read_text(encoding="ascii"))
    source = re.sub(r"[ \t]*\\\n[ \t]*", " ", source)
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
    """Keep both copies of each repeated routine and both startup CODE segments."""
    repeated = ("fmemcpy", "strcpy", STARTUP)
    selected = list(rows)
    startup = [r for r in selected if r["member"] == STARTUP]
    if (Counter(row["member"] for row in selected) != Counter((*CLIB_MEMBERS, *repeated))
            or any(row["section"] != 1 for row in selected if row["member"] != STARTUP)
            or sorted((r["section"], r["size"]) for r in startup) != [(1, 727), (3, 16)]
            or any(r["section"] == 3 and int(r["address"], 16) != 0x10000 for r in startup)
            or len({int(row["address"], 16) for row in selected}) != len(selected)
            or any(len({row["sha256"] for row in selected if row["member"] == name}) != 1
                   for name in repeated)):
        raise ValueError("Unexpected Watcom runtime placements")
    return selected


def math_placements(rows):
    selected = [row for row in rows if row["member"] in MATH_MEMBERS]
    if (Counter(row["member"] for row in selected) != Counter(MATH_MEMBERS)
            or any(row["section"] != 1 for row in selected)):
        raise ValueError("Unexpected Watcom math placements")
    return selected


def data_placements(rows, sections=CLIB_DATA):
    """These members contribute initialized data and no executable bytes."""
    selected = list(rows)
    if (Counter(row["member"] for row in selected) != Counter(sections.keys())
            or any(row["section"] != sections[row["member"]] for row in selected)):
        raise ValueError("Unexpected Watcom data placements")
    return selected


def measure(image, rows, math_rows):
    """Count qualified CLIB and math instructions, excluding all DATA."""
    for name, path in HEADERS.items():
        inline_bytes(name, path.read_text(encoding="ascii"), b"")
    report = {}
    for row in placements(rows) + math_placements(math_rows):
        name = row["member"]
        start = image.file_offset(int(row["address"], 16))
        size = row["size"]
        code = image.blob[start:start + size]
        data = PREFIX_DATA.get(name.upper(), 0)
        if data and code[:data] != RADIX_DIGITS:
            raise ValueError(f"Unexpected radix alphabet in {name}")
        if name == STARTUP:
            for offset, expected in STARTUP_DATA[row["section"]]:
                if code[offset:offset + len(expected)] != expected:
                    raise ValueError("Unexpected startup data or alignment")
                data += len(expected)
        if name in TEXT_DATA:
            offset, expected = TEXT_DATA[name]
            data = len(expected)
            if code[offset:offset + data] != expected:
                raise ValueError(f"Unexpected embedded data in {name}")
        assembly = size - data if name in ASSEMBLY_MEMBERS else 0
        inline = 0
        if not assembly:
            source = source_path(name).read_text(encoding="ascii")
            inline = inline_bytes(name, source, code)
        report[row["address"]] = {"member": name, "bytes": size, "data_bytes": data,
                                  "compiler": size - assembly - inline - data,
                                  "inline": inline, "assembly": assembly}
    return report
