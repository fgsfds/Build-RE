"""Build the complete Build engine and disk cache with Watcom C32 11.0."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import link_enginera as link
from rdh import ROOT
import verify_control as control


MODULES = tuple(m for m in link.MODULES if m.name in ("ENGINE", "CACHE1D"))
SOURCES = ROOT / "src/build"
FILES = ("ENGINE.C", "CACHE1D.C", "BUILD.H", "PRAGMAS.H", "VES2.H")
LEDGER = ROOT / "tools/data/build110.json"
STAGING = ROOT / "work/dosbox-staging/dosbox.exe"
KIT = ("BINW/WCC386.EXE", "BINW/W32RUN.EXE") + tuple(sorted(
    "H/" + p + ".H" for p in ("_COMDEF", "LIMITS", "STRING", "MALLOC", "STDIO", "STDLIB",
                              "DOS", "FCNTL", "IO", "SYS/TYPES", "SYS/STAT", "CONIO", "I86")))
KIT_SHA256 = "cfe5284d7d39b7b998a6b33694156c4172ab4115511c8e194c10cd6eb70eacf6"
FLAGS = "/5r /s /orb /bt=dos"
INLINE = re.compile(r'(#pragma\s+aux\s+(\w+)\s*=[ \t]*\\\n)((?:[ \t]*"[^"\n]*",?\\\n)+)')
GAP = b"\x99\x43\x2b\xef\x55"


def sources():
    """Normalize line endings only. Preserve filenames for Watcom dependencies."""
    return {p: (SOURCES / p.lower()).read_text(encoding="ascii") for p in FILES}


def fingerprint(files):
    digest = sha256()
    for name, data in files.items():
        digest.update(name.encode("ascii") + b"\0" + sha256(data).digest())
    return digest.hexdigest()


def kit_files(root):
    contents = {name: (root / name).read_bytes() for name in KIT}
    if fingerprint(contents) != KIT_SHA256:
        raise ValueError("Unexpected Watcom C32 11.0 tools or headers")
    return contents


def run(work, dosbox, names):
    """One synchronous, windowless Staging process. Only the scratch tree is mounted."""
    commands = ["@echo off", "set WATCOM=C:\\", "set INCLUDE=C:\\H", "set PATH=C:\\BINW;Z:\\"]
    marker = work / "RESULT.TXT"
    marker.unlink(missing_ok=True)
    for name in names:
        if not re.fullmatch("[A-Z0-9]{1,8}", name) or (work / f"{name}.OBJ").exists():
            raise ValueError("Invalid or stale Build compiler output")
        commands += [f"echo {name} > ACTIVE.TXT",
                     f"wcc386 {name}.C {FLAGS} /fo={name}.obj > {name}.log",
                     "if errorlevel 1 goto failed"]
    commands += ["echo PASS > RESULT.TXT", "goto done", ":failed", "echo FAIL > RESULT.TXT",
                 ":done"]
    (work / "COMPILE.BAT").write_text("\r\n".join(commands) + "\r\n", encoding="ascii", newline="")
    conf = work / "build.conf"
    conf.write_text("\n".join(("[sdl]", "fullscreen=false", "output=surface", "[dosbox]",
                               "memsize=48", "[cpu]", "core=dynamic", "cycles=max",
                               "[mixer]", "nosound=true", "[midi]", "mididevice=none",
                               "[autoexec]", f'mount c "{work}"', "c:", "call compile.bat",
                               "exit", "")), encoding="ascii")
    environment = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    with control.compiler_slot():
        result = subprocess.run([str(dosbox.resolve(strict=True)), "-conf", str(conf), "-noconsole"],
                                cwd=work, env=environment, capture_output=True, timeout=240,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode or not marker.is_file() or marker.read_text().strip() != "PASS":
        active = work / "ACTIVE.TXT"
        unit = active.read_text().strip() if active.exists() else ""
        log = work / f"{unit}.LOG" if unit in names else None
        detail = log.read_text(errors="replace") if log and log.is_file() else ""
        raise ValueError(f"Watcom 11.0 failed in {unit}: {detail[-900:]}")
    return {name: (work / f"{name}.OBJ").read_bytes() for name in names}


def helpers(src):
    """Recover every active assembly definition, including unused helpers."""
    result = {}
    for text in src.values():
        # VES2.H includes an inactive 64-bit alternative in a block comment.
        code = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
        for match in INLINE.finditer(code):
            name, body = match[2], match[3]
            if result.setdefault(name, body) != body:
                raise ValueError(f"Conflicting inline bodies for {name}")
        remaining = INLINE.sub("", code)
        if re.search(r"#\s*pragma\s+aux[^\n=]*=|\b(?:__asm|_asm|asm)\b", remaining):
            raise ValueError("Unmeasured inline assembly in Build sources")
    if not 0 < len(result) <= 255:
        raise ValueError("Unsupported number of Build inline bodies")
    return result


def calibration(bodies):
    """Assemble each helper by itself, separated by unique diagnostic delimiters."""
    signature = " ".join(f"0x{b:02x}" for b in GAP)
    definitions = ['#include "ENGINE.C"', f"#pragma aux gap_mark = {signature} modify exact []"]
    calls = ["void check_helper_sizes(void)", "{", "    gap_mark();"]
    for index, body in enumerate(bodies.values()):
        definitions.append(f"#pragma aux assess{index} =\\\n{body}    modify exact []")
        calls += [f"    assess{index}();", "    gap_mark();"]
    return "\n".join(definitions + calls + ["}", ""])


def widths(blob, bodies):
    code, _, publics, _ = link.read_section(blob, 1)
    start, = [pos for pos, label in publics if label == "check_helper_sizes_"]
    parts = bytes(code[start:]).split(GAP)
    if len(parts) != len(bodies) + 2 or not all(parts[1:-1]):
        raise ValueError("Isolated inline calibration differs")
    return dict(zip(bodies, map(len, parts[1:-1]), strict=True))


def mark(text, sizes, mask):
    ids = {name: i for i, name in enumerate(sizes, 1)}

    def substitute(match):
        name = match[2]
        value = ids[name] ^ mask
        return match[1] + "    " + f"0x{value:02x} " * sizes[name] + "\\\n"

    return INLINE.sub(substitute, text)


def measure(normal, first, second, sizes):
    """Locate inline expansions and prove all other instructions and operands invariant."""
    code, refs, labels, _ = link.read_section(normal, 1)
    a, a_refs, a_labels, _ = link.read_section(first, 1)
    b, b_refs, b_labels, _ = link.read_section(second, 1)
    if not (len(code) == len(a) == len(b) and labels == a_labels == b_labels):
        raise ValueError("Inline probes changed a public entry or section size")
    names = tuple(sizes)
    covered, sites = {}, []
    pos = 0
    while pos < len(code):
        if a[pos] == b[pos]:
            if code[pos] != a[pos]:
                raise ValueError(f"Non-inline instruction changed at {pos:#x}")
            pos += 1
            continue
        if a[pos] ^ b[pos] != 128 or not 1 <= a[pos] <= len(names):
            raise ValueError(f"Unknown inline mark at {pos:#x}")
        name = names[a[pos] - 1]
        width = sizes[name]
        for sample in (a, b):
            if sample[pos:pos + width] != bytes([sample[pos]]) * width:
                raise ValueError(f"Partial {name} marker at {pos:#x}")
        sites.append((pos, name))
        covered.update(dict.fromkeys(range(pos, pos + width), pos))
        pos += width
    outside = []
    for ref in refs:
        field = set(range(ref[0], ref[0] + 4))
        if field.isdisjoint(covered):
            outside.append(ref)
        elif len({covered.get(byte) for byte in field}) != 1:
            raise ValueError("Inline coverage splits an OMF field")
    if not a_refs == b_refs == outside:
        raise ValueError("Non-inline OMF references changed")
    return sites


def source_id(src):
    return fingerprint({k: v.encode("ascii") for k, v in src.items()})


def write_inputs(work, files):
    for name, content in files.items():
        (work / name).write_text(content, encoding="ascii", newline="\r\n")


def audit(work, dosbox, src, objects, calibration_object):
    sizes = widths(calibration_object, helpers(src))
    variants = {}
    for tag, mask in (("A", 0), ("B", 128)):
        for name in ("ENGINE.C", "CACHE1D.C", "PRAGMAS.H", "VES2.H"):
            text = mark(src[name], sizes, mask)
            for header in ("pragmas.h", "ves2.h"):
                text = text.replace(f'"{header}"', f'"{header[0].upper()}{tag}.H"')
            variants[f"{name[0]}{tag}.{name[-1]}"] = text
    write_inputs(work, variants)
    probes = run(work, dosbox, ["CA", "CB", "EA", "EB"])
    result = {"sources_sha256": source_id(src), "kit_sha256": KIT_SHA256,
              "flags": FLAGS, "widths": sizes, "modules": {}}
    for module in MODULES:
        prefix = module.name[0]
        sites = measure(objects[module.name], probes[prefix + "A"], probes[prefix + "B"], sizes)
        result["modules"][module.name] = {
            "object_sha256": module.sha256,
            "sites_sha256": sha256(json.dumps(sites).encode("ascii")).hexdigest(),
            "helpers": dict(sorted(Counter(name for _, name in sites).items())),
        }
    return result


def compile_sources(root, dosbox, *, with_audit=False):
    """Generate fresh objects. Use two extra marker builds only for measurement."""
    src = sources()
    kit = kit_files(root)
    with TemporaryDirectory(prefix="deer-build110-") as temp:
        work = Path(temp)
        for name, content in kit.items():
            path = work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        write_inputs(work, src)
        names = [m.name for m in MODULES]
        if with_audit:
            write_inputs(work, {"CALIB.C": calibration(helpers(src))})
            names.append("CALIB")
        objects = run(work, dosbox, names)
        # The verifier, never the compiler, reads the pinned Build objects.
        if with_audit:
            for m in MODULES:
                link.read_module(control.INPUTS / "rides-again/enginera", m, compiled=objects[m.name])
            calibration_object = objects.pop("CALIB")
            ledger = audit(work, dosbox, src, objects, calibration_object)
        else:
            ledger = read_ledger(src)
    if sources() != src or kit_files(root) != kit:
        raise ValueError("Build compiler inputs changed during compilation")
    return objects, ledger


def read_ledger(src=None):
    """CI can validate the measured source identity without possessing 11.0."""
    if src is None:
        src = sources()
    data = json.loads(LEDGER.read_text(encoding="ascii"))
    if (data["sources_sha256"] != source_id(src) or data["kit_sha256"] != KIT_SHA256
            or data["flags"] != FLAGS or set(data["widths"]) != set(helpers(src))
            or set(data["modules"]) != {m.name for m in MODULES}):
        raise ValueError("Stale Build source measurements. Re-run engine110.py with --write")
    for module in MODULES:
        row = data["modules"][module.name]
        if (row["object_sha256"] != module.sha256 or not row["helpers"]
                or any(n <= 0 or data["widths"].get(key, 0) <= 0
                       for key, n in row["helpers"].items())):
            raise ValueError(f"Invalid inline measurement for {module.name}")
    return data


def coverage(baseline, ledger):
    """Replace the complete modules, removing each old C overlay exactly once."""
    if "compiled_modules" in baseline:
        raise ValueError("Full modules already counted")
    result = dict(baseline)
    generated = {}
    spans = {r["span"]: r for r in baseline["c_spans"]}
    if len(spans) != len(baseline["c_spans"]):
        raise ValueError("Duplicate bundled source measurements")
    for m in MODULES:
        registered, assembly = link.module_coverage(m, control.CODE)
        old = Counter()
        for name, address, _, _ in control.CODE:
            if m.base <= address < m.base + m.size:
                old.update({k: v for k, v in spans.pop(name).items() if k != "span"})
        if assembly or sum(old.values()) != registered:
            raise ValueError(f"Unaccounted original replacements for {m.name}")
        helpers_used = ledger["modules"][m.name]["helpers"]
        inline = sum(ledger["widths"][k] * n for k, n in helpers_used.items())
        if not 0 < inline < m.size:
            raise ValueError(f"Invalid inline totals for {m.name}")
        for key, value in old.items():
            result[key] -= value
        generated[m.name] = {"bytes": m.size, "compiler": m.size - inline, "inline": inline,
                             "expansions": sum(helpers_used.values())}
        result["compiler_bytes_lower_bound"] += m.size - inline
        result["verified_inline_bytes"] += inline
        result["registered_pinned_object_bytes"] += m.size - registered
        result["standalone_code_bearing_bytes"] += m.size - registered
        result["pinned_object_code_bytes_unattributed"] -= m.size - registered
    result["compiled_modules"] = generated
    result["c_spans"] = list(spans.values())
    result["scope"] = "Watcom 11.0 Build modules with remaining registered sources and libraries"
    for scope, key in (("whole", "whole_code_bearing_bytes"),
                       ("standalone", "standalone_code_bearing_bytes")):
        result[scope + "_assembly_percent_upper_bound"] = (
            100 * (result[key] - result["compiler_bytes_lower_bound"]) / result[key])
    return result


def main():
    parser = ArgumentParser(description="Check or renew full Build inline measurements")
    parser.add_argument("watcom110", type=Path)
    parser.add_argument("--dosbox", type=Path, default=STAGING)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    _, data = compile_sources(args.watcom110, args.dosbox, with_audit=True)
    if args.write:
        LEDGER.write_text(json.dumps(data, indent=2) + "\n", encoding="ascii", newline="\n")
    if data != read_ledger():
        raise ValueError("Build inline measurements differ")
    for name, row in data["modules"].items():
        inline = sum(data["widths"][k] * n for k, n in row["helpers"].items())
        print(f"{name} matches its complete original object, {inline:,} inline bytes")


if __name__ == "__main__":
    main()
