"""Isolated WMAKE and WLINK trial. The compiler stage has no Deer image or address map."""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from audio_layout import AUDIO, AUDIO_C, AUDIO_ASM, GUARDED_C, SOURCE_MODULES
import engine110
import emu387
import game_layout
import link_enginera as link
import staging
import audio_layout
import link_libraries
import runtime_layout
import mact_layout
import verify_control
from rdh import Image, LinkedImage, OBJECTS, ROOT, TARGET
from verify_ci_build import INPUTS, verify_inputs


RECIPES = ROOT / "src/conventional"
SOUND = ROOT / "src/audio"
WATCOM = ("BINW/WLINK.EXE", "BINW/WMAKE.EXE", "BINW/WLINK.LNK", "BINW/WLSYSTEM.LNK",
          "BINW/WSTUB.EXE")
LINK_SHA = "b86eff5b884c34774b8ea8cace00e94673d1b335ad22392f1d53ecfa55cb05e4"
AUDIO_KIT = ("WCC386.EXE", "W32RUN.EXE", "TASM.EXE") + tuple(
    "H/" + name + ".H" for name in
    "CONIO CTYPE DOS FCNTL I86 IO STDARG STDDEF STDIO STDLIB STRING SYS/STAT SYS/TYPES TIME".split())
AUDIO_SHA = "0de3a3b469c6eb1a2aca8c30ba98b7c33925253d5180c2c5bd6becd350fcba5d"
AUDIO_FILES = tuple(n + ".C" for n in AUDIO_C + GUARDED_C) + tuple(
    n + ".ASM" for n in AUDIO_ASM + audio_layout.PARTIAL_ASM + (audio_layout.FRAME_OBJECT,)) + tuple(
    n + ".H" for n in ("AL_MIDI AWE32 AWEABI BLASTER DEBUGIO DMA DPMI FX_MAN GF1ABI GF1DRV GUSMIDI "
                      "GUSWAVE INTERRUP IRQ LL_MAN MEMCHECK MIDI MPU401 MULTIVOC MUSIC PAS16 "
                      "PITCH SNDCARDS SNDSCAPE SNDSRC STANDARD TASK_MAN USER USRHOOKS _AL_MIDI "
                      "_BLASTER _GUSWAVE _MIDI _MULTIVC _PAS16 _SNDSCAP").split()) + ("GFPORTS.INC", "AWEREG.INC")
BUILD = ("CACHE1D", "ENGINE", "RASTER")
RUNTIME = tuple(n.upper() for n in runtime_layout.MEMBERS)
RUNTIME_DATA = tuple(n.upper() for n in runtime_layout.DATA_MEMBERS)
RUNTIME_SUPPORT = tuple(n.upper() for n in runtime_layout.LINK_ONLY)
RUNTIME_INPUTS = RUNTIME + RUNTIME_DATA + RUNTIME_SUPPORT
# Keep the native and bundled paths on the same instruction bodies.
WASM_SHARED = {
    runtime_layout.STARTUP: ("crtentry.inc",), "memalloc": ("memalloc.inc",),
    "inirt386": ("inirt.inc",), "stk386": ("stk.inc",),
    "chipd32": ("divmain.inc", "divreg.inc"),
    **{name: (name + ".inc",) for name in (
        "__mtherr", "__stos", "amodf386", "chint386", "clockxib", "cmp386",
        "dosinite", "drive386", "error386", "fchop", "fdfs386", "file386", "i64ts386",
        "ini87386", "intxa386", "io386", "log387", "modf387", "set386", "stjmp386")},
}
WASM_RUNTIME = (*WASM_SHARED, *runtime_layout.DATA_ASSEMBLY, "crwd386", "seg386")
# WMAKE's C objects normally reproduce the entire library member. Preserve
# the existing contribution checks for the extra public aliases, differing
# FP model records and EXTDEF/LEDATA record boundaries.
WCC_RUNTIME = frozenset(runtime_layout.C_SOURCES).difference(
    runtime_layout.ALIASES,
    ("chk8087", "fseek", "grownear", "hook387", "nmalloc", "open"),
    ("chipbug", "sbrk386", "tzset"),
)
BASE_MODULES = BUILD + AUDIO + RUNTIME
BASE_INPUTS = BASE_MODULES + audio_layout.EXACT_ONLY + RUNTIME_DATA + RUNTIME_SUPPORT
TRIAL_MODULES = BASE_MODULES + mact_layout.MODULES + tuple(game_layout.UNITS)
TRIAL_INPUTS = TRIAL_MODULES + audio_layout.EXACT_ONLY + RUNTIME_DATA + RUNTIME_SUPPORT + tuple(game_layout.STATE_UNITS)
LEDGER = ROOT / "tools/data/audio11.json"
TRIAL = ROOT / "tools/data/wlink-trial.json"
MAKEFILES = {"MAKEFILE": "makefile", "HOST.C": "host.c", "TRIAL.RSP": "trial.rsp",
             "AUDIO/MAKEFILE": "audio.mak", "CRT/MAKEFILE": "runtime.mak"}


def sources(*, mact=True):
    """The submitted sources and build recipes are the only text inputs."""
    src = engine110.sources()
    src.update({d: (RECIPES / p).read_text(encoding="ascii") for d, p in MAKEFILES.items()})
    src.update({"AUDIO/" + p: (SOUND / p.lower()).read_text(encoding="ascii") for p in AUDIO_FILES})
    for name in runtime_layout.SOURCES:
        path = runtime_layout.source_path(name)
        if mact and name in WASM_RUNTIME:
            path = RECIPES / path.name
        src["CRT/" + path.name.upper()] = path.read_text(encoding="ascii")
    includes = [path for bodies in WASM_SHARED.values() for path in bodies]
    for include in ("rtinit.inc", *includes):
        src["CRT/" + include.upper()] = (runtime_layout.SOURCE / include).read_text(encoding="ascii")
    for name, path in runtime_layout.HEADERS.items():
        src["CRT/" + name.upper()] = path.read_text(encoding="ascii")
    if mact:
        src["A.ASM"] = (engine110.SOURCES / "a.asm").read_text(encoding="ascii")
        src["CRT/RTSEG.INC"] = (RECIPES / "rtseg.inc").read_text(encoding="ascii")
        src.update(game_layout.sources())
        src["TRIAL.RSP"] = src["TRIAL.RSP"].replace(
            "file host.obj", "file host.obj\n" + src["GAME.RSP"].rstrip())
        src.update(mact_layout.sources())
        src["TRIAL.RSP"] = src["TRIAL.RSP"].replace(
            "library mact386.lib", src["MACT.RSP"].rstrip())
    else:
        src["RASTER.ASM"] = (ROOT / "src/enginera/raster.asm").read_text(encoding="ascii")
        src["HOST.C"] = "#define TOOLKIT_ONLY\n" + src["HOST.C"]
    return src


def kit_files(watcom, audio, mact=None):
    kit = engine110.kit_files(watcom)
    for tree, names, expected, prefix in [(watcom, WATCOM, LINK_SHA, ""),
                                          (audio, AUDIO_KIT, AUDIO_SHA, "AUDIO/")]:
        files = {n: (tree / n).read_bytes() for n in names}
        if engine110.fingerprint(files) != expected:
            raise ValueError(f"Unexpected conventional build tools at {tree}")
        kit.update({prefix + n: body for n, body in files.items()})
    # These two inputs are covered by the bundled verify_inputs() manifest.
    for path in (verify_control.DEFAULT_C_COMPILER, verify_control.DEFAULT_C_RUNNER):
        kit["CRT/" + path.name.upper()] = path.read_bytes()
    if mact is not None:
        kit.update(mact_layout.kit_files(mact))
    return kit


def host_assembly(mact):
    """Assemble on the host unless the MACT kit can build the member with WASM."""
    return tuple(name for name in runtime_layout.ASSEMBLY_SOURCES
                 if not mact or name not in WASM_RUNTIME)


def prepare(work, src, kit):
    """Use only public dependencies and source inputs for the producer."""
    if any(work.iterdir()):
        raise ValueError("Choose an empty WMAKE stage")
    for name, data in kit.items():
        path = work / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    if "GAME/MAKEFILE" in src:
        (work / "GAME").mkdir()
    engine110.write_inputs(work, src)
    # The three Watcom archives are verification inputs only.
    libraries = ["AUDIO_WF.LIB"]
    if "MACT/MAKEFILE" not in src:
        libraries.append("mact/MACT386.LIB")
        subprocess.run([str(INPUTS / "nasm/nasm.exe"), "-f", "obj", "-Ox", "-Werror",
                        "-o", "RASTER.OBJ", "RASTER.ASM"], cwd=work, check=True, timeout=30)
    for lib in libraries:
        (work / Path(lib).name).write_bytes((INPUTS / "rides-again" / lib).read_bytes())
    for member in host_assembly("MACT/MAKEFILE" in src):
        obj = work / object_path(member.upper())
        runtime_layout.assemble(INPUTS / "nasm/nasm.exe", obj.with_suffix(".ASM"), obj)


def audio_jobs(directory="AUDIO"):
    return [("SETUP", cmd) for cmd in (
        "set WATCOM=C:\\AUDIO", "set INCLUDE=C:\\AUDIO\\H", "set PATH=C:\\AUDIO;C:\\BINW;Z:\\",
        "cd C:\\" + directory)]


def object_path(name):
    folder = ""
    for group, names in (("AUDIO", audio_layout.SOURCE_OBJECTS), ("CRT", RUNTIME_INPUTS),
                         ("MACT", mact_layout.MODULES),
                         ("GAME", game_layout.SOURCES)):
        if name in names:
            folder = group
    return Path(folder) / (name + ".OBJ")


def produce(work, dosbox, src, kit, *, audit=False):
    """Prepare host-only objects, then compile, assemble and link in a clean DOS stage."""
    prepare(work, src, kit)
    jobs = [("SETUP", cmd) for cmd in ("set WATCOM=C:\\CRT", "set INCLUDE=",
                                        "set PATH=C:\\CRT;C:\\BINW;Z:\\", "cd C:\\CRT")]
    mact = "MACT/MAKEFILE" in src
    make = r"wmake -h WASM=C:\MACT\BINW\WASM.EXE" if mact else "wmake -h"
    jobs += [("CRT", make)]
    modules = BASE_INPUTS
    if mact:
        modules = TRIAL_INPUTS
        # Game code uses the same bundled Watcom 10.5 tools as the runtime.
        jobs += [("SETUP", r"cd C:\GAME"), ("GAME", "wmake -h")]
        jobs += mact_layout.jobs() + [("MACT", "wmake -h")]
        if audit:
            engine110.write_inputs(work / "MACT", {"MCAL.C": mact_layout.calibration(src)})
            jobs += [("MCAL", "wcc386 MCAL.C /omaxnet /zp4 /5r /fo=MCAL.OBJ")]
    jobs += audio_jobs() + [("SOUND", "wmake -h")]
    if audit:
        body = engine110.calibration(helpers(src)).replace('#include "ENGINE.C"', "")
        engine110.write_inputs(work / "AUDIO", {"CAL.C": body})
        jobs += [("CAL", "wcc386 /zq /w4 /d1 /omaxnet /zp4 /5r CAL.C /fo=CAL.OBJ")]
    jobs += [("SETUP", cmd) for cmd in ("cd C:\\", "set WATCOM=C:\\", "set INCLUDE=C:\\H",
                                        "set PATH=C:\\BINW;Z:\\")]
    jobs += [("TRIAL", make)]
    staging.run(work, dosbox, jobs)
    return {name: (work / object_path(name)).read_bytes() for name in modules}



INLINE = re.compile(r'(#pragma\s+aux\s+(\w+)\s*=[ \t]*\\\n)((?:[ \t]*"[^"\n]*",?[ \t]*\\\n)+)')


# A register identity has no instruction body. Only accept the complete
# declaration, with the same register for argument and result.
REGISTER_IDENTITY = re.compile(
    r"^#pragma aux \w+ = parm nomemory \[([abcd][lhx]|e[abcd]x|e[sd]i)\] "
    r"value \[\1\] modify (?:exact )?\[\];$", re.M)


def helpers(src):
    """Read assembly-bearing pragmas, ignoring ABI-only calling conventions."""
    bodies = {}
    for name in sorted(AUDIO_FILES):
        if name.endswith(".ASM"):
            continue
        code = re.sub(r"/\*.*?\*/|//[^\n]*", "", src["AUDIO/" + name], flags=re.S)
        code = REGISTER_IDENTITY.sub("", code)
        if name == "GF1NOTE.C":
            # This value comes from the caller's EBX. No instructions are emitted.
            code = re.sub(r"^#pragma aux entry_rate = value \[ebx\] modify exact nomemory \[\];$",
                          "", code, flags=re.M)
        for match in INLINE.finditer(code):
            key, value = match[2], re.sub("[ \t]+", " ", match[3])
            if bodies.setdefault(key, value) != value:
                raise ValueError(f"Audio inline conflict in {name}: {key}")
        if re.search(r"#\s*pragma\s+aux[^\n=]*=|\b(?:__asm|_asm|asm)\b", INLINE.sub("", code)):
            raise ValueError("Unmeasured inline assembly in " + name)
    if not 0 < len(bodies) < 128:
        raise ValueError("Invalid audio helper count")
    return bodies


def audio_source_id(src):
    """Only Apogee source and build inputs affect its two marker compiles."""
    return engine110.source_id({key: val for key, val in src.items() if key.startswith("AUDIO/")})


def measure(work, dosbox, src, normal):
    """Use two independent marker compiles to locate expansions after optimization."""
    patterns = engine110.helper_bytes((work / "AUDIO/CAL.OBJ").read_bytes(), helpers(src))
    widths = {name: len(pattern) for name, pattern in patterns.items()}
    jobs = []
    for folder, mask in (("AUDITA", 0), ("AUDITB", 128)):
        path = work / folder
        path.mkdir()
        files = {"MAKEFILE": src["AUDIO/MAKEFILE"]}
        for name in AUDIO_FILES:
            files[name] = engine110.mark(src["AUDIO/" + name], widths, mask, inline=INLINE)
        engine110.write_inputs(path, files)
        jobs += audio_jobs(folder) + [(folder, "wmake -h")]
    staging.run(work, dosbox, jobs)
    modules = {}
    for name in AUDIO_C + GUARDED_C:
        a, b = [(work / d / (name + ".OBJ")).read_bytes() for d in ("AUDITA", "AUDITB")]
        sites = engine110.measure(normal[name], a, b, widths)
        modules[name] = [[at, helper] for at, helper in sites]
    return {"sources_sha256": audio_source_id(src), "kit_sha256": AUDIO_SHA,
            "patterns": {key: value.hex() for key, value in patterns.items()}, "modules": modules}



DATA_HOLES = {
    # WASM reserves four axis counters and a mask with no LEDATA or LIDATA.
    ("JOYSTICK", "_DATA"): tuple(range(17)),
    ("FX_MAN", "CONST"): (179,), ("BLASTER", "CONST"): (178, 179),
    ("GUSWAVE", "CONST"): (902, 903), ("AWE32", "_DATA"): (42, 43),
}

def add_unique(table, key, value):
    if key in table:
        raise ValueError(f"Duplicate map definition: {key}")
    table[key] = value


def parse_map(text):
    """Keep local names scoped to the owning module, including repeated static names."""
    diagnostic = re.search(r"^(?:Warning!|Error!).*", text, re.M)
    if diagnostic:
        raise ValueError(f"WLINK reported a diagnostic in the map: {diagnostic[0].strip()}")
    memory, tail = text.split("|   Memory Map   |", 1)[1].split("|   Module Segments   |", 1)
    owners, addresses, exports = {}, {}, {}
    module = None
    for line in memory.splitlines():
        match = re.fullmatch(r"Module: (.+?)\((.+)\)", line)
        if match:
            module, provider = match[1].lower(), match[2].lower()
            if module.endswith(".obj"):
                add_unique(owners, module, provider)
                addresses[module] = {}
            continue
        item = re.fullmatch(r"([0-9a-f]{4}):([0-9a-f]{8})([s*+ ])\s+(\S+)", line)
        if item and module:
            addr = [int(item[1], 16), int(item[2], 16)]
            if module in addresses:
                add_unique(addresses[module], item[4], addr)
            if item[3] != "s":
                add_unique(exports, item[4], addr)
    if "_cstart_" in exports:
        # WLINK synthesizes these symbols without listing them as publics.
        # STACK starts on a paragraph boundary, possibly beyond _end.
        bss = re.findall(r"^_BSS\s+BSS\s+DGROUP\s+([0-9a-f]{4}):([0-9a-f]{8})\s+([0-9a-f]{8})\s*$",
                         text.split("|   Memory Map   |", 1)[0], re.M)
        if len(bss) != 1:
            raise ValueError("Expected one WLINK DGROUP _BSS segment")
        number, offset, size = (int(field, 16) for field in bss[0])
        add_unique(exports, "_edata", [number, offset])
        add_unique(exports, "_end", [number, offset + size])
    segments = {key: {} for key in owners}
    files = {name: key for key, name in owners.items()}
    if len(files) != len(owners):
        raise ValueError("Ambiguous WLINK module name")
    segment = re.compile(r"(\S*)\s+(\S+)\s+(\S*)\s+([0-9a-f]{4}):([0-9a-f]{8})\s+!\s+([0-9a-f]{8})")
    current = None
    for line in tail.splitlines():
        item = segment.fullmatch(line)
        if item:
            if item[1]:
                current = files.get(item[1].lower())
            if current:
                add_unique(segments[current], item[2],
                           (item[3], int(item[4], 16), int(item[5], 16), int(item[6], 16)))
    return segments, addresses, exports


def native_module(image, name, blob, tables, *, section=1):
    """Reconstruct WLINK operands independently from OMF addends and the provider map."""
    module = str(PureWindowsPath(object_path(name))).lower()
    placements, symbols, exports = tables
    spans = placements[module]
    segments, labels = link.read_object(blob, include_static=True, track_data=True)
    wanted = {s["name"] for s in segments[1:] if s["cls"] in {"CODE", "DATA", "BSS", "FAR_DATA", "CONST"}}
    if name == "JOYSTICK":
        wanted.add("TEXT")
    if name == "CSTRT386":
        wanted.update(("_NULL", "_AFTERNULL", "STACK"))
    if set(spans) != wanted:
        raise ValueError(f"Incomplete WLINK layout for {name}: {set(spans) ^ wanted}")
    names = dict(exports)
    names.update(symbols[module])
    for key, (kind, number, offset, size) in spans.items():
        if not 1 <= number <= len(image.objects) or offset + size > image.objects[number - 1].size:
            raise ValueError(f"Invalid WLINK extent for {name} {key}")
        names["@segment:" + key] = [number, offset]
    for index, at, label in labels:
        if index == 0:
            if (name not in ("FLTUSED", "SEG386") or symbols[module].get(label) != [0, at]
                    or exports.get(label) != [0, at]):
                raise ValueError(f"Wrong absolute WLINK provider for {module} {label}")
            continue
        kind, number, offset, size = spans[segments[index]["name"]]
        if symbols[module].get(label) != [number, offset + at]:
            raise ValueError(f"Wrong WLINK provider for {module} {label}")
    scope = None
    for idx, desc in enumerate(segments[1:], 1):
        if desc["name"] not in wanted:
            continue
        cls, number, offset, size = spans[desc["name"]]
        if cls != desc["cls"] or size != len(desc["data"]):
            raise ValueError(f"Wrong WLINK section size for {module}")
        if not size:
            continue
        base = image.objects[number - 1].base + offset
        if cls in ("BSS", "STACK"):
            # BSS and STACK reserve address space. Reading past the last physical
            # page would compare unrelated bytes in the following object.
            if any(desc["initialized"]) or any(base <= a < base + size for a in image.fixups):
                raise ValueError(f"Unexpected initialized storage in {module} BSS")
            if section == desc["name"]:
                scope = (base, size, 0)
            continue
        data, fixups, publics, _ = link.read_section(blob, idx)
        refs = link.apply_fixups(data, fixups, publics, number, base, names, objects=image.objects)
        if idx != 1 and not all(desc["initialized"]):
            # LEDATA and LIDATA can leave short gaps in the data layout.
            # Validate only initialized bytes in this segment, never omit a fixup.
            if cls != "DATA" or refs or any(base <= a < base + size for a in image.fixups):
                raise ValueError(f"Unexpected hole in {module} {desc['name']}")
            pos = image.file_offset(base)
            gaps = []
            for j, present in enumerate(desc["initialized"]):
                if not present:
                    gaps.append(j)
                elif data[j] != image.blob[pos + j]:
                    raise ValueError(f"Initialized data mismatch at {base + j:#x}")
            if tuple(gaps) != DATA_HOLES.get((name, desc["name"])):
                raise ValueError(f"Unknown data gap in {module} {desc['name']}: {gaps[:10]}")
        else:
            link.verify_span(image, module + " " + desc["name"], base, data, refs)
        if idx == section or desc["name"] == section:
            scope = (base, size, len(refs))
    if name == "SEG386" and section is None and all(not row[3] for row in spans.values()):
        return None
    if scope is None:
        raise ValueError(f"Missing WLINK section {section} in {name}")
    return scope


def audio_layout_rows(*, partial=False):
    selected = SOURCE_MODULES if partial else AUDIO
    audio = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["audio"]
    rows = {}
    for row in audio["sections"]:
        name = PureWindowsPath(row["member"]).stem.upper()
        if name in selected:
            if row["section"] != 1 or row.get("object", 1) != 1:
                raise ValueError("Unexpected Apogee CODE placement")
            add_unique(rows, name, row)
    if set(rows) != set(selected):
        raise ValueError("Incomplete Apogee layout")
    return rows


def runtime_rows():
    """Credit just the first live placement of each linked member."""
    layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())
    rows = layout["watcom"]["sections"]
    selected = {}
    restored = runtime_layout.placements(rows) + runtime_layout.math_placements(layout["math"]["sections"])
    for row in sorted(restored, key=lambda r: int(r["address"], 16)):
        if row.get("object", 1) != 1:
            raise ValueError("Unexpected Watcom CODE placement")
        if row["member"] == runtime_layout.STARTUP and row["section"] == 3:
            continue  # BEGTEXT belongs to the same object as the startup entry.
        selected.setdefault(row["member"].upper(), row)
    for row in emu387.placements(layout["emu"]):
        add_unique(selected, row["member"].upper(), row)
    return selected


def placements(*, mact=True):
    """These verifier-side ranges never enter the conventional build."""
    rows = {m.name if not m.assembly_source else "RASTER": (m.base, m.size)
            for m in link.MODULES}
    libraries = audio_layout_rows() | runtime_rows()
    if mact:
        libraries.update(mact_layout.layout_rows())
        rows.update(game_layout.placements())
    rows.update({name: (int(row["address"], 16), row["size"]) for name, row in libraries.items()})
    return rows


def check_disjoint(ranges):
    end = 0
    for start, size in sorted(ranges):
        if size <= 0 or start < end:
            raise ValueError("Overlapping or empty native contribution")
        end = start + size


def site_counts(spans, sites):
    """Count a split-page relocation only once and reject split operands."""
    owners = (OBJECTS[0], OBJECTS[1], OBJECTS[3])
    check_disjoint(spans.values())
    sites = {p for p in sites if any(o.base <= p < o.base + o.size for o in owners)}
    counts = {}
    for name, (start, length) in spans.items():
        if not any(o.base <= start < start + length <= o.base + o.size for o in owners):
            raise ValueError("Contribution is outside Deer code")
        selected = [p for p in sites if start - 3 <= p < start + length]
        if any(p < start or p + 4 > start + length for p in selected):
            raise ValueError("Contribution splits a Deer LE operand")
        counts[name] = len(selected)
    return len(sites), counts


def scope(sites, *, mact=True):
    spans = placements(mact=mact)
    # Include both disjoint startup segments in one module. The null-call
    # trap is at the start of object 1, away from _cstart_ in _TEXT.
    spans["BEGTEXT"] = (OBJECTS[0].base, 16)
    available, counts = site_counts(spans, sites)
    _, begtext_size = spans.pop("BEGTEXT")
    if counts.pop("BEGTEXT"):
        raise ValueError("Unexpected relocation in the null-call trap")
    modules = {}
    host = host_assembly(mact)
    for name, (start, size) in spans.items():
        # Check all sites, including jump tables, but count only code in the bars.
        data_size = game_layout.PREFIX_DATA.get(name, 0) + runtime_layout.PREFIX_DATA.get(name, 0)
        data_size += runtime_layout.EMBEDDED_DATA.get(name, 0) + audio_layout.CODE_DATA.get(name, 0)
        data_size += mact_layout.CODE_DATA.get(name, 0)
        row = {"start": hex(start), "bytes": size - data_size, "sites": counts[name],
               "wmake": mact if name == "RASTER" else name.lower() not in host}
        if name == "CSTRT386":
            padding = sum(len(data) for _, data in runtime_layout.STARTUP_DATA[3])
            row["begtext_size"] = begtext_size
            row["bytes"] += begtext_size - padding
            data_size += padding
        if data_size:
            row["data_bytes"] = data_size
        modules[name] = row
    return {"available_sites": available, "modules": modules}


def expected_scope(*, mact=True):
    """CI checks the same distinct sites using the original page order."""
    order = json.loads((ROOT / "tools/data/relocation-order.json").read_bytes())
    pages = [obj.base + n * 4096 for obj in OBJECTS for n in range(obj.pages)]
    sites = {base + off for base, offsets in zip(pages, order, strict=True) for off in offsets}
    return scope(sites, mact=mact)


def qualify_runtime(name, original, candidate, *, wasm):
    """Require the whole Watcom object, including group and record order."""
    if candidate != original:
        if name in WCC_RUNTIME:
            raise ValueError(f"WCC386 {name} differs from the complete runtime member")
        if wasm and name in WASM_RUNTIME:
            raise ValueError(f"WASM {name} differs from the complete runtime member")
    runtime_layout.qualify(name, original, candidate)


def original_modules(objects):
    """Rebase each freshly produced section separately to its Deer location."""
    directory = INPUTS / "rides-again"
    bindings = json.loads((ROOT / "tools/data/enginera-bindings.json").read_bytes())
    audio_rows = audio_layout_rows(partial=True)
    members = dict(link_libraries.members((directory / "AUDIO_WF.LIB").read_bytes()))
    wasm = set(objects) == set(TRIAL_INPUTS)
    for module in link.MODULES:
        name = "RASTER" if module.assembly_source else module.name
        blob = (directory / "enginera" / (module.name + ".OBJ")).read_bytes()
        if sha256(blob).hexdigest() != module.sha256:
            raise ValueError(f"Unexpected original Build object: {module.name}")
        if module.assembly_source:
            link.qualify_raster(blob, objects[name], wasm=wasm)
        else:
            link.qualify_compilation(blob, objects[name], name)
        yield name, module.object_number, module.base, bindings[module.name]
    for name, row in audio_rows.items():
        blob = members[row["member"]]
        if sha256(blob).hexdigest() != row["sha256"]:
            raise ValueError(f"Unexpected audio member: {name}")
        if name in GUARDED_C:
            # Validate both complete objects separately from the native trial.
            audio_layout.guarded_section(name, blob, objects[name], objects[audio_layout.FRAME_OBJECT])
            continue
        if name in audio_layout.PARTIAL_ASM:
            audio_layout.port_section(name, blob, objects[name])
            continue
        audio_layout.qualify(name, blob, objects[name])
        symbols = {s: [num, int(off, 16)] for s, (num, off) in row["bindings"].items()}
        yield name, 1, int(row["address"], 16), symbols

    archive = INPUTS / "watcom/LIB386/DOS/CLIB3R.LIB"
    members = dict(link_libraries.members(archive.read_bytes()))
    emulator = archive.with_name("EMU387.LIB")
    for name, blob in link_libraries.members(emulator.read_bytes()):
        add_unique(members, name, blob)
    math = archive.parents[1] / "MATH387R.LIB"
    for name, blob in link_libraries.members(math.read_bytes()):
        if name in runtime_layout.MATH_MEMBERS or name in runtime_layout.MATH_DATA:
            add_unique(members, name, blob)
    layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())
    rows = runtime_layout.data_placements(layout["watcom"]["data"])
    rows += runtime_layout.data_placements(layout["math"]["data"], runtime_layout.MATH_DATA)
    data = {r["member"].upper(): r for r in rows}
    for key in runtime_layout.LINK_ONLY:
        qualify_runtime(key, members[key], objects[key.upper()], wasm=wasm)
    for name, row in (runtime_rows() | data).items():
        key = row["member"]
        blob = members[key]
        if sha256(blob).hexdigest() != row["sha256"]:
            raise ValueError(f"Unexpected runtime member: {key}")
        qualify_runtime(key, blob, objects[name], wasm=wasm)
        bindings = row.get("bindings", {}) if name in data else row["bindings"]
        symbols = {s: [num, int(off, 16)] for s, (num, off) in bindings.items()}
        if name in data:
            yield name, 3, OBJECTS[2].base + int(row["offset"], 16), symbols
        else:
            yield name, 1, int(row["address"], 16), symbols

    if set(objects) == set(TRIAL_INPUTS):
        yield from game_layout.original_modules(objects, audio_rows)
        members = dict(link_libraries.members(mact_layout.ARCHIVE.read_bytes()))
        for name, row in mact_layout.layout_rows().items():
            blob = members[row["member"]]
            if sha256(blob).hexdigest() != row["sha256"]:
                raise ValueError(f"Unexpected MACT member: {name}")
            mact_layout.qualify(name, blob, objects[name])
            symbols = {s: [num, int(off, 16)] for s, (num, off) in row["bindings"].items()}
            yield name, row.get("object", 1), int(row["address"], 16), symbols


def runtime_aliases(tables):
    """Resolve library spellings at their checked canonical WLINK entries."""
    _, symbols, exports = tables
    for member, pairs in runtime_layout.ALIASES.items():
        provider = symbols[str(PureWindowsPath(object_path(member.upper()))).lower()]
        for primary, alias in pairs:
            address = provider[primary]
            if exports.get(primary) != address or exports.setdefault(alias, address) != address:
                raise ValueError(f"Wrong runtime alias target for {alias}")


def verify(work, original, objects, rekit=None):
    """Require exact linked bytes, symbolic operands and LE targets at both layouts."""
    mact = set(objects) == set(TRIAL_INPUTS)
    if not mact and set(objects) != set(BASE_INPUTS):
        raise ValueError("Incomplete WMAKE trial")
    tables = parse_map((work / "TRIAL.MAP").read_text(encoding="latin1"))
    runtime_aliases(tables)
    if mact:
        game_layout.bind_imports(tables)
    path = work / "DEERLE.EXE"
    image = LinkedImage(path.read_bytes())
    if rekit:
        check_le(rekit, path, image)
    report = scope(original.fixups, mact=mact)
    native = []
    if mact:
        # Check data and BSS in both layouts without counting them as code.
        for tag, unit in game_layout.STATE_UNITS.items():
            blob = objects[tag]
            compiled = verify_control.parse_c_object(unit, blob)
            if unit in verify_control.BSS_UNITS:
                extents = [("_BSS", verify_control.game_bss_size(compiled, unit), 0)]
            else:
                if unit in verify_control.STRING_TABLES:
                    literals, pointers = verify_control.string_table_spans(unit, compiled)
                    spans = [("CONST", literals), ("_DATA", pointers)]
                elif unit == "mc_guard_pattern":
                    spans = [("MCPAT", verify_control.guard_pattern_span(compiled))]
                elif unit == "config_text":
                    spans = [("_DATA", verify_control.config_text_span(compiled))]
                else:
                    spans = [("_DATA", verify_control.game_state_span(unit, compiled))]
                extents = []
                for section, state in spans:
                    link.verify_span(original, *state)
                    extents.append((section, len(state[2]), len(state[3])))
            for section, expected_size, expected_count in extents:
                start, size, count = native_module(image, tag, blob, tables, section=section)
                if (size, count) != (expected_size, expected_count):
                    raise ValueError(f"Unexpected WLINK data extent for {unit} {section}")
                native.append((start, size))
    # These runtime providers have no stored counterpart in the retail LE.
    for name in RUNTIME_SUPPORT:
        selection = None if name == "SEG386" else "_BSS"
        extent = native_module(image, name, objects[name], tables, section=selection)
        if selection:
            native.append(extent[:2])
    for name, number, addr, symbols in original_modules(objects):
        blob = objects[name]
        section = 3 if name == "JOYSTICK" else 1
        if name.lower() in emu387.SECTIONS:
            section = emu387.SECTIONS[name.lower()]
        if name in RUNTIME_DATA:
            section = runtime_layout.DATA_SECTIONS[name.lower()]
        start, size, count = native_module(image, name, blob, tables, section=section)
        native.append((start, size))
        payload, fields, labels, _ = link.read_section(blob, section)
        expected = link.apply_fixups(payload, fields, labels, number, addr, symbols)
        link.verify_span(original, name, addr, payload, expected)
        if {a - addr for a in expected} != {a - start for a in image.fixups if start <= a < start + size}:
            raise ValueError(f"WLINK relocation offsets differ for {name}")
        if name in RUNTIME_DATA:
            if size != len(payload) or count != len(expected):
                raise ValueError(f"Unexpected WLINK runtime data extent for {name}")
            continue
        row = report["modules"][name]
        if name == "CSTRT386":
            # Check the actual LE entry in addition to the WLINK public.
            if [image.field(0x18), image.field(0x1c)] != tables[2]["_cstart_"]:
                raise ValueError("WLINK entry is not _cstart_")
            # The three-byte trap lives in the separate BEGTEXT segment.
            beg, span, fixups = native_module(image, name, blob, tables, section=3)
            if span != row["begtext_size"] or fixups:
                raise ValueError("Unexpected WLINK BEGTEXT extent")
            native.append((beg, span))
            startup = link.read_section(blob, 3)[0]
            link.verify_span(original, "BEGTEXT", OBJECTS[0].base, startup, {})
            size += span
        if (size != row["bytes"] + row.get("data_bytes", 0)
                or count != row["sites"] or len(expected) != count):
            raise ValueError(f"WLINK coverage differs for {name}")
    check_disjoint(native)
    return report


def check_le(rekit, path, image):
    if not rekit:
        return
    info = json.loads(subprocess.check_output([sys.executable, str(rekit), "le-summary", str(path)]))
    expected = (sha256(image.blob).hexdigest(), len(image.objects), image.page_count, len(image.records),
                len(image.fixups), len(image.records) - len(image.fixups))
    if (info["issues"] or (info["sha256"], info["objects"], info["pages"], info["records"],
                           info["unique_sites"], info["cross_page_sites"]) != expected):
        raise ValueError("matching-decomp LE report disagrees with the linked image")
    print(f"matching-decomp: {info['records']} LE records, {info['unique_sites']} sites")



def read_trial(trial=None, src=None):
    """Verify the published native ranges independently of the compiler installation."""
    if trial is None:
        trial = json.loads(TRIAL.read_bytes())
    if src is None:
        src = sources()
    if (trial["target"] != TARGET or trial["sources_sha256"] != engine110.source_id(src)
            or not re.fullmatch("[0-9a-f]{64}", trial["trial_sha256"])):
        raise ValueError("Stale WLINK trial. Run conventional.py with --write")
    expected = expected_scope(mact="MACT/MAKEFILE" in src)
    if (trial["available_sites"] != expected["available_sites"] or
            set(trial["modules"]) != set(expected["modules"])):
        raise ValueError("Incomplete WLINK trial")
    for name, row in expected["modules"].items():
        item = trial["modules"][name]
        if item["wmake"] is not row["wmake"]:
            raise ValueError(f"Incorrect WMAKE source for {name}")
        if item["sites"] != row["sites"]:
            raise ValueError(f"WLINK trial site mismatch in {name}")
        if item != row:
            raise ValueError(f"Wrong WLINK extent for {name}")
    return expected


def inline_total(code, fields, sites, patterns):
    """Only complete, nonoverlapping, relocation-free helper instructions qualify."""
    total = end = 0
    for pos, key in sites:
        if not isinstance(pos, int) or pos < end or key not in patterns:
            raise ValueError("Overlapping or unknown audio assembly helper")
        insn = patterns[key]
        end = pos + len(insn)
        if not insn or code[pos:end] != insn:
            raise ValueError(f"Audio helper bytes differ for {key} at {pos:#x}")
        if any(pos < off + 4 and off < end for off, *_ in fields):
            raise ValueError("Relocated operand in an audio helper")
        total += len(insn)
    return total


def read_measurements(measurements=None, src=None):
    """Verify recorded sites against the original library even on bundled-only CI."""
    if src is None:
        src = sources()
    if measurements is None:
        measurements = json.loads(LEDGER.read_bytes())
    if (measurements["sources_sha256"] != audio_source_id(src)
            or measurements["kit_sha256"] != AUDIO_SHA
            or set(measurements["modules"]) != set(AUDIO_C + GUARDED_C)
            or set(measurements["patterns"]) != set(helpers(src))):
        raise ValueError("Stale Apogee measurements. Run conventional.py with --write")
    patterns = {key: bytes.fromhex(value) for key, value in measurements["patterns"].items()}
    members = dict(link_libraries.members((INPUTS / "rides-again/AUDIO_WF.LIB").read_bytes()))
    totals = {}
    for name, row in audio_layout_rows(partial=True).items():
        blob = members[row["member"]]
        if sha256(blob).hexdigest() != row["sha256"]:
            raise ValueError(f"Unexpected audio object: {name}")
        code, fields, publics, _ = link.read_section(blob, 1)
        if len(code) != row["size"]:
            raise ValueError(f"Unexpected Apogee CODE size: {name}")
        sites = measurements["modules"].get(name, [])
        inline = inline_total(code, fields, sites, patterns)
        start, end = audio_layout.code_data(name, code, fields, publics)
        data = end - start
        if any(at < end and at + len(patterns[helper]) > start for at, helper in sites):
            raise ValueError(f"Audio helper overlaps data in {name}")
        size = len(code) - data
        guarded = 0
        if name == "GF1NOTE":
            inside = tuple((at, key) for at, key in sites
                           if at < 0x174c and at + len(patterns[key]) > 0x10c4)
            if inside != ((0x111b, "save_flags"), (0x1740, "restore_flags")):
                raise ValueError("Unexpected helper in gf1_midi_note_on_")
        if name in GUARDED_C:
            layout = audio_layout.FRAMES[name]
            if any(at < layout.end and at + len(patterns[key]) > layout.start
                   for at, key in sites):
                raise ValueError(f"Unexpected helper in {layout.symbol}")
            guarded = len(layout.sites) * audio_layout.FRAME_MOV
        if name in audio_layout.PARTIAL_ASM:
            ranges = audio_layout.port_ranges(name, code, fields, publics)
            size = sum(last - first for first, last in ranges)
        assembly = size if name in AUDIO_ASM + audio_layout.PARTIAL_ASM else 0
        totals[name] = {"bytes": size, "compiler": size - assembly - inline - guarded,
                        "data_bytes": data, "assembly": assembly, "inline": inline,
                        "expansions": len(sites)}
        if guarded:
            totals[name]["guarded"] = guarded
    return totals


def coverage(baseline, modules, *, mact=False):
    """Move a complete qualified library set to the source totals once."""
    field, expected = ("mact_modules", mact_layout.MODULES) if mact else ("audio_modules", SOURCE_MODULES)
    if field in baseline or set(modules) != set(expected):
        raise ValueError(f"Invalid or already counted {field}")
    data = dict(baseline)
    # The 10.0b compiler is supplied with the Apogee tools. Count its math
    # objects here, while keeping the runtime and audio providers distinct.
    extra = {}
    if not mact:
        extra = data.pop("watcom100b_runtime_sections", {})
        if (sorted(r["member"] for r in extra.values()) != sorted(runtime_layout.WATCOM_100B)
                or extra.keys() & data["runtime_sections"].keys()):
            raise ValueError("Invalid or duplicate Watcom 10.0b runtime members")
        data["runtime_sections"] = data["runtime_sections"] | extra
    for name, row in (*modules.items(), *extra.items()):
        guarded = row.get("guarded", 0)
        layout = audio_layout.FRAMES.get(name)
        charge = len(layout.sites) * audio_layout.FRAME_MOV if layout else 0
        if guarded != charge or row["bytes"] != row["compiler"] + row["inline"] + row["assembly"] + guarded:
            raise ValueError("Inconsistent library counts")
        data["standalone_code_bearing_bytes"] += row["bytes"]
        data["pinned_object_code_bytes_unattributed"] -= row["bytes"]
        data["compiler_bytes_lower_bound"] += row["compiler"]
        data["patch_bytes_upper_bound"] += guarded
        data["verified_inline_bytes"] += row["inline"]
        data["assembly_source_bytes_upper_bound"] += row["assembly"]
    data[field] = modules
    data["scope"] = ("Complete Build and Apogee 1.1 with restored MACT modules" if mact else
                     "Complete Build and Apogee 1.1 source profile with remaining registered units")
    for group in ("whole", "standalone"):
        total = data[group + "_code_bearing_bytes"]
        data[group + "_assembly_percent_upper_bound"] = (
            100 * (total - data["compiler_bytes_lower_bound"]) / total)
    return data


@dataclass(frozen=True)
class NativeBuild:
    engine: dict
    audio: dict
    runtime: dict
    mact: dict | None
    game: dict | None
    audio_counts: dict
    mact_counts: dict | None
    trial: dict


def build(watcom, audio, original, dosbox, rekit, *, mact=None, audit=False, write=False):
    """Return the same verified objects for the full image. Never link marker objects."""
    if write and not audit:
        raise ValueError("Writing measurements requires the complete audit")
    verify_inputs()
    expanded = mact is not None
    src = sources(mact=expanded)
    kit = kit_files(watcom, audio, mact)
    with TemporaryDirectory(prefix="deer-wlink-") as directory:
        work = Path(directory)
        objects = produce(work, dosbox, src, kit, audit=audit)
        result = verify(work, original, objects, rekit)
        result.update(target=TARGET, sources_sha256=engine110.source_id(src),
                      trial_sha256=sha256((work / "DEERLE.EXE").read_bytes()).hexdigest())
        read_trial(result, src)
        print(f"Verified {len(result['modules'])} native code modules, "
              f"{sum(r['sites'] for r in result['modules'].values()):,} original LE sites", flush=True)
        measured = measure(work, dosbox, src, objects) if audit else None
        measured_mact = mact_layout.measure(work, dosbox, src, objects) if audit and expanded else None
    if src != sources(mact=expanded) or kit != kit_files(watcom, audio, mact):
        raise ValueError("Native trial inputs changed during compilation")
    totals = read_measurements(measured, src)
    counts = mact_layout.read_measurements(measured_mact, src) if expanded else None
    records = {LEDGER: measured}
    if expanded:
        records[mact_layout.LEDGER] = measured_mact
    if write:
        if expanded:
            records[TRIAL] = result
        for path, data in records.items():
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="ascii", newline="\n")
    else:
        if expanded:
            read_trial(src=src)
        for path, data in records.items():
            if audit and data != json.loads(path.read_bytes()):
                raise ValueError(f"Inline audit differs from {path.name}")
    engine = {m.name: objects[m.name] for m in engine110.MODULES}
    if expanded:
        engine["A"] = objects["RASTER"]
    return NativeBuild(engine,
                       {k: objects[k] for k in audio_layout.SOURCE_OBJECTS},
                       {k.lower(): objects[k] for k in RUNTIME_INPUTS},
                       {k: objects[k] for k in mact_layout.MODULES} if expanded else None,
                       {stem: objects[tag] for tag, stem in game_layout.SOURCES.items()}
                       if expanded else None, totals, counts, result)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--watcom110", type=Path, required=True)
    parser.add_argument("--apogee", type=Path, required=True, help="Watcom 10.0b and Turbo Assembler 3.1")
    parser.add_argument("--mact", type=Path, help="Watcom 10.0 GA kit for MACT")
    parser.add_argument("--reference", type=Path, default=ROOT / "work/reference.exe")
    parser.add_argument("--dosbox", type=Path, default=engine110.STAGING)
    parser.add_argument("--rekit", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    original = Image(args.reference.read_bytes())
    native = build(args.watcom110, args.apogee, original, args.dosbox, args.rekit,
                   mact=args.mact, audit=True, write=args.write)
    for library, rows in (("Apogee", native.audio_counts), ("MACT", native.mact_counts)):
        if rows is not None:
            for key in ("compiler", "guarded", "assembly", "inline", "expansions"):
                print(f"{library} {key}: {sum(row.get(key, 0) for row in rows.values()):,}")


if __name__ == "__main__":
    main()
