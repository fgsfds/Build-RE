"""Verify the contributions from the Watcom C and assembler MACT build."""

from hashlib import sha256
import json
from pathlib import PureWindowsPath
import re

import engine110
import link_enginera as link
import omf_contributions
from omf_fixups import read_externals, read_fixups
from rdh import ROOT
import staging


C_MODULES = ("UTIL_LIB", "FILE_LIB", "KEYBOARD", "SCRIPLIB", "TOKENLIB", "MATHUTIL", "VIDMSDOS",
             "TASK_MAN", "DEBUG", "ZONE", "CONTROL")
MODULES = C_MODULES + ("JOYSTICK",)
HEADERS = ("DEVELOP FILE_LIB KEYBOARD LINKLIST RT_SQRT SCRIPLIB TOKENLIB TYPES UTIL_LIB VID "
           "WATCOM _SCRPLIB _TOKENLI TASK_MAN DEBUG _DEBUG _ZONE CONTROL MOUSE").split()
KIT = ("BINB/WCC386.EXE", "BIN/W32RUN.EXE", "BINW/WASM.EXE") + tuple(
    "H/" + h + ".H" for h in ("CONIO CTYPE DIRECT DOS ERRNO FCNTL I86 IO MALLOC STDARG STDDEF "
                             "STDIO STDLIB STRING SYS/STAT SYS/TYPES").split())
KIT_SHA = "7709a3af08442778ea8e25318bdadd4ee33dd115cb971108faf93ea20744e068"
LEDGER = ROOT / "tools/data/mact10.json"
ARCHIVE = ROOT / "tools/inputs/rides-again/mact/MACT386.LIB"


# Offsets are local to the MACT member, including the first byte of _TEXT.
# The two adjacent tables before CONTROL_Startup_ have separate dispatches.
# Each row holds the first slot, the JMP operand, the SIB byte and the targets.
CONTROL_SWITCHES = (
    (0x238, 0x2CE, 0x85, (0x2D2, 0x2DB, 0x2E4, 0x2ED)),
    (0xE60, 0xE8F, 0x9D, (0xE93, 0xE9F, 0xEAA, 0xEB6, 0xEC2, 0xECE)),
    (0x1274, 0x12A9, 0x85, (0x12AD, 0x13E2, 0x134C, 0x13E2, 0x12FC, 0x13E2, 0x1398)),
    (0x15F4, 0x16BB, 0x95, (0x16BF, 0x16EE, 0x1714, 0x16D4, 0x1726, 0x1746)),
    (0x160C, 0x1801, 0x85, (0x180C, 0x1827, 0x1805, 0x1813, 0x181A)),
)
DELIMITERS = b"\\-/\0"
CODE_DATA = {"UTIL_LIB": len(DELIMITERS),
             "CONTROL": sum(4 * len(row[3]) for row in CONTROL_SWITCHES)}


def check_code_data(name, code, fields, publics):
    """Validate each excluded byte and the OMF references that identify it."""
    if name not in CODE_DATA:
        return
    if name == "UTIL_LIB":
        if (code[:4] != DELIMITERS or code[0x7D] != 0xA1
                or (4, "RegisterShutdownFunction_") not in publics
                or (0x70, "CheckParm_") not in publics):
            raise ValueError("Unexpected MACT CheckParm delimiters")
        refs = {0x7E: 0}
    else:
        refs = {}
        for start, site, sib, targets in CONTROL_SWITCHES:
            if code[site - 4:site] != bytes((0x2E, 0xFF, 0x24, sib)):
                raise ValueError("Unexpected MACT switch dispatch")
            refs[site] = start
            for i, target in enumerate(targets):
                refs[start + i * 4] = target
        entries = {(0x248, "CONTROL_JoyButtons_"), (0xE78, "CONTROL_ApplyAxis_"),
                   (0x1290, "CONTROL_ClearUserInput_"), (0x1620, "CONTROL_Startup_")}
        if not entries.issubset(publics):
            raise ValueError("Unexpected MACT switch entry")
    local = [f for f in fields if f[2] == "@segment:_TEXT"]
    if (local != [(pos, False, "@segment:_TEXT", value) for pos, value in sorted(refs.items())]
            or any(code[p:p + 4] != v.to_bytes(4, "little") for p, v in refs.items())):
        raise ValueError(f"Unexpected embedded data or references in MACT {name}")


def sources():
    src = ROOT / "src/mact"
    recipes = ROOT / "src/conventional"
    files = [name + ".C" for name in C_MODULES] + ["JOYSTICK.ASM"] + [h + ".H" for h in HEADERS]
    data = {"MACT/" + n: (src / n.lower()).read_text(encoding="ascii") for n in files}
    data["MACT/MAKEFILE"] = (recipes / "mact.mak").read_text(encoding="ascii")
    data["MACT.RSP"] = (recipes / "mact.rsp").read_text(encoding="ascii")
    return data


def kit_files(root):
    tools = {n: (root / n).read_bytes() for n in KIT}
    if engine110.fingerprint(tools) != KIT_SHA:
        raise ValueError("Unexpected MACT compiler, assembler or headers")
    return {"MACT/" + n: data for n, data in tools.items()}


def bundled_id():
    """Fingerprint both 10.5 inputs already pinned by verify_inputs()."""
    tools = ROOT / "tools/inputs/watcom/binw"
    return engine110.fingerprint({name: (tools / name.lower()).read_bytes()
                                  for name in ("WCC386.EXE", "W32RUN.EXE")})


def jobs(directory="MACT"):
    return [("SETUP", cmd) for cmd in (
        "set WATCOM=C:\\MACT", "set INCLUDE=C:\\MACT\\H",
        "set PATH=C:\\MACT\\BINB;C:\\MACT\\BIN;C:\\BINW;Z:\\", "cd C:\\" + directory)]


def layout_rows():
    """Read only on the verification side, after WLINK."""
    rows = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["mact"]["sections"]
    selected = {}
    for row in rows:
        name = PureWindowsPath(row["member"]).stem.upper()
        # The assembler placed the joystick routine in a separate, classless TEXT segment.
        expected = (3, 2) if name == "JOYSTICK" else (1, 1)
        if name in selected or (row["section"], row.get("object", 1)) != expected:
            raise ValueError("Unexpected MACT CODE placement")
        selected[name] = row
    if set(selected) != set(MODULES):
        raise ValueError("Incomplete MACT layout")
    return selected


def check_empty_bss(before, after):
    """Allow only an alignment change on an unused, empty fifth segment."""
    for parts, attributes in ((before, 0x69), (after, 0xa9)):
        sections, labels, publics, _, fields = parts
        if (len(sections) != 5 or sections[4] != {
                "name": "_BSS", "cls": "BSS", "data": b"", "attributes": attributes}
                or any(i == 5 for i, _, _ in labels + publics)
                or any(f.segment == 5 or (0, 5) in (f.target, f.frame) for f in fields)):
            raise ValueError("Referenced or nonempty MACT BSS")
    # Compare descriptors only. Both OMF objects stay intact.
    after[0][4] = before[0][4]


def joystick_sections(blob):
    """Require the private TEXT, reserved axis storage and exact fixup frames."""
    sections, labels = link.read_object(blob, include_static=True, track_data=True)
    return sections, labels, link.read_object(blob)[1], read_externals(blob), read_fixups(blob)


def qualify(name, original, candidate):
    if name not in MODULES:
        raise ValueError(f"Unexpected MACT module {name}")
    if name == "JOYSTICK":
        if joystick_sections(original) != joystick_sections(candidate):
            raise ValueError("MACT joystick sections, symbols or relocations differ")
        return candidate
    before, after = (omf_contributions.contributions(name, b) for b in (original, candidate))
    if name in ("FILE_LIB", "MATHUTIL") and before[0] != after[0]:
        check_empty_bss(before, after)
    if before != after:
        raise ValueError(f"MACT sections, symbols or relocations differ in {name}")
    return candidate


# An empty register identity constrains allocation without emitting instructions.
# Leave it intact in both marker builds. All other definitions need measurement.
REGISTER_IDENTITY = re.compile(
    r"(?m)^#pragma aux \w+ = parm(?: nomemory)? \[(e[abcd]x|edi|esi)\] value \[\1\]"
    r" modify exact(?: nomemory)? \[\];$")
AUX = re.compile(r'(?m)^(#pragma\s+aux\s+(\w+)\s*=(?![ \t]*parm\b)[ \t]*(?:\\\n)?)'
                 r'([\s\S]+?)(?=\b(?:parm|modify)\b)')


def helpers(src):
    """Include assembly defined in both headers and C files."""
    result = {}
    for name in sorted(src):
        if not name.startswith("MACT/") or not name.endswith((".C", ".H")):
            continue
        text = re.sub(r"/\*.*?\*/|//[^\n]*", "", src[name], flags=re.S)
        for match in AUX.finditer(text):
            key, body = match[2], match[3]
            if key in result:
                raise ValueError("Duplicate MACT helper")
            result[key] = body
        remaining = REGISTER_IDENTITY.sub("", AUX.sub("", text))
        if re.search(r"#\s*pragma\s+aux[^\n=]*=|\b_*(?:asm|emit)\b", remaining, re.I):
            raise ValueError("Unmeasured assembly in " + name)
    return result


def calibration(src):
    # The keyboard helper stores through this static name.
    return engine110.calibration(helpers(src)).replace(
        '#include "ENGINE.C"', 'static volatile int ExtendedKeyFlag;')


def source_id(src):
    return engine110.source_id({k: v for k, v in src.items() if k.startswith("MACT/")})


def measure(work, dosbox, src, normal):
    patterns = engine110.helper_bytes((work / "MACT/MCAL.OBJ").read_bytes(), helpers(src))
    widths = {name: len(body) for name, body in patterns.items()}
    commands = []
    for directory, mask in (("MKA", 0), ("MKB", 128)):
        path = work / directory
        path.mkdir()
        files = {n[5:]: engine110.mark(body, widths, mask, inline=AUX)
                 for n, body in src.items() if n.startswith("MACT/")}
        engine110.write_inputs(path, files)
        commands += jobs(directory) + [(directory, "wmake -h")]
    staging.run(work, dosbox, commands)
    modules = {}
    for name in C_MODULES:
        a, b = [(work / folder / (name + ".OBJ")).read_bytes() for folder in ("MKA", "MKB")]
        sites = engine110.measure(normal[name], a, b, widths)
        modules[name] = [[pos, key] for pos, key in sites]
    return {"sources_sha256": source_id(src), "kit_sha256": KIT_SHA,
            "bundled_sha256": bundled_id(),
            "patterns": {k: v.hex() for k, v in patterns.items()}, "modules": modules}


def inline_total(name, code, fields, sites, patterns):
    """The keyboard helper has exactly one relocation, to its prefix flag."""
    end = total = 0
    for pos, key in sites:
        body = patterns[key]
        if pos < end or not body or code[pos:pos + len(body)] != body:
            raise ValueError(f"MACT inline bytes differ in {name}")
        end = pos + len(body)
        refs = [r for r in fields if pos < r[0] + 4 and r[0] < end]
        expected = []
        if key == "ClearExtendedKeyPrefix":
            if name != "VIDMSDOS" or len(body) != 8:
                raise ValueError("Unexpected MACT keyboard helper")
            expected = [(pos + 4, False, "_ExtendedKeyFlag", 0)]
        if refs != expected:
            raise ValueError("Unexpected MACT inline relocation")
        total += len(body)
    return total


def read_measurements(measurements=None, src=None):
    from link_libraries import members

    if src is None:
        src = sources()
    if measurements is None:
        measurements = json.loads(LEDGER.read_bytes())
    if (measurements["sources_sha256"] != source_id(src)
            or measurements["kit_sha256"] != KIT_SHA
            or measurements.get("bundled_sha256") != bundled_id()
            or set(measurements["modules"]) != set(C_MODULES)
            or set(measurements["patterns"]) != set(helpers(src))):
        raise ValueError("Stale MACT measurements. Run conventional.py with --mact and --write")
    patterns = {k: bytes.fromhex(v) for k, v in measurements["patterns"].items()}
    archive = dict(members(ARCHIVE.read_bytes()))
    totals = {}
    for name, row in layout_rows().items():
        blob = archive[row["member"]]
        code, fields, publics, _ = link.read_section(blob, row["section"])
        if sha256(blob).hexdigest() != row["sha256"] or len(code) != row["size"]:
            raise ValueError(f"Unexpected original MACT member {name}")
        if name == "JOYSTICK":
            totals[name] = {"bytes": len(code), "compiler": 0, "inline": 0,
                            "assembly": len(code), "expansions": 0}
            continue
        sites = measurements["modules"][name]
        inline = inline_total(name, code, fields, sites, patterns)
        check_code_data(name, code, fields, publics)
        size = len(code) - CODE_DATA.get(name, 0)
        totals[name] = {"bytes": size, "compiler": size - inline, "inline": inline,
                        "assembly": 0, "expansions": len(sites)}
    return totals
