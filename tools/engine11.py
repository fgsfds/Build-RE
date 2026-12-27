"""Build matching 11.0c engine units without changing the bundled toolchain."""

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from link_enginera import MODULES, Module, read_module, read_section
from omf_fixups import read_fixups
from omf_sections import read_object
from rdh import ROOT
from verify_control import CACHE_HEADER, CODE, link_c_span, parse_c_object


ENGINE = next(m for m in MODULES if m.name == "ENGINE")
CACHE = next(m for m in MODULES if m.name == "CACHE1D")
SOURCES = ROOT / "src/enginera"
TOOLS = {
    "wcc386.exe": "61b3b0e0084522c8f9e9f9673f19a45b4f17fdd20cf06bbf39d11c9f9a187db2",
    "wccd386.dll": "30f8b9bdbac0b413e574f805e706c6cca7b9e76d36051551e32691200805eca3",
}
FLAGS = ("/5r", "/s", "/orb", "/bt=dos", "/zq")
# Adjacent original entries covered by each compilation. Derive sizes from
# the input OMF. The last palette entry is also a one-byte C overlay.
UNITS = {
    "vbe_transfer": ("VBE_callESDI_",),
    "vbe_palette": ("VBE_setPalette_", "VBE_getPalette_", "loadvoxel_"),
    "video_modes": ("qsetmode640350_", "qsetmode640480_", "clear2dscreen_"),
    "clippoly4": ("clippoly4_",),
    "drawmapview": ("drawmapview_",),
    "stereo_interrupt": ("stereohandler1_",),
    "stereo_install": ("installbistereohandlers_",),
}
# Totals come from the two independent marker builds. Treat changed
# expansions as a review boundary, including complete marker loss.
INLINE_BYTES = {
    "vbe_transfer": 42, "vbe_palette": 24, "video_modes": 132,
    "clippoly4": 16, "drawmapview": 812,
    "stereo_interrupt": 8, "stereo_install": 0,
}
# Compile these registered C intervals without patched bytes under 11.0c.
# Their bundled 10.5 counterparts remain an independent build check.
REGISTERED = {
    ENGINE: ("uninitvesa", "setdacbits", "uninstallbistereohandlers",
             "raytrace", "lintersect", "getpalookup", "bunchfront",
             "getflorzofslope", "alignceilslope", "getclosestcol",
             "animateoffs", "inside", "lastwall", "loopnumofsector",
             "deletespritesect", "deletespritestat", "drawline256", "clearallviews",
             "setgamemode", "setview", "loadtables", "loadpalette", "setviewtotile",
             "allocatepermanenttile", "vbe_getmodeinfo"),
    CACHE: ("initgroupfile", "initcache", "kfilelength", "kclose", "allocache",
            "compress", "uncompress", "kread", "klseek", "uninitgroupfile"),
}
REGISTERED_NAMES = {name for names in REGISTERED.values() for name in names}
# Some 10.5 sources use different primitives or control flow. Keep the
# 11.0c structured implementations alongside the other engine sources.
# Pin their inline counts independently of the bundled measurement.
ALTERNATES = {
    "allocache": 63, "compress": 4, "uncompress": 2, "klseek": 0,
    "loadtables": 10, "loadpalette": 24, "setviewtotile": 122,
}
PUBLICS = {"vbe_getmodeinfo": "VBE_getModeInfo_"}
# Local declarations distinguish historical calls from runtime intrinsics.
# Check the exact original spelling/addend and independently link each alias
# through the registered C bindings and LE sites.
ALIASES = {
    "_previous_point2": ("_wall", -26),
    "_cache_open": ("open_", 0),
    "_cache_printf": ("printf_", 0),
    "cache_read_": ("read_", 0),
    "cache_close_": ("close_", 0),
    "cache_alloc_": ("kmalloc_", 0),
    "cache_exit_": ("exit_", 0),
    "cache_filelength_": ("filelength_", 0),
    "cache_report_": ("reportandexit_", 0),
    "cache_free_": ("kfree_", 0),
    "cache_lseek_": ("lseek_", 0),
    "cache_min_": ("min_", 0),
}
MESSAGES = {
    "_cache_size_format": b"Cachesize: %ld\n\0",
    "_cache_request_format": b"*Newhandle: 0x%x, Newbytes: %ld, *Newlock: %d\n\0",
    "_cache_too_big": b"BUFFER TOO BIG TO FIT IN CACHE!\0",
    "_cache_zero_lock": b"ALLOCACHE CALLED WITH LOCK OF 0!\0",
    "_cache_all_locked": b"CACHE SPACE ALL LOCKED UP!\0",
    "_cache_too_many": b"Too many objects in cache! (cacnum > MAXCACHEOBJECTS)\0",
    "_setgamemode_nice_try": b"Nice try.\n\0",
    "_setgamemode_message": (b"!!!! BUILD engine&tools programmed by Ken Silverman of E.G. RI.  "
                             b"(c) Copyright 1995 Ken Silverman.  Summary:  BUILD = Ken. !!!!\0"),
    "_tables_path": b"tables.dat\0",
    "_palette_path": b"palette.dat\0",
    "_cache_group_memory_error": b"Not enough memory for file grouping system\n\0",
    "_allocate_real_segment_message": b"DPMI_allocRealSeg failed!\n\0",
    "_low_memory_error": b"Couldn't allocate conventional memory.\n\0",
}

# A second and third compile mark each inline helper with two distinct
# same-width byte patterns. Neither diagnostic object can supply output.
WIDTHS = {
    "clearbuf": 2, "divscale28": 10, "dmulscale10": 18, "dmulscale16": 18,
    "dmulscale28": 18, "getclipmask": 24, "mulscale": 5, "mulscale4": 6,
    "mulscale8": 6, "mulscale10": 6, "mulscale12": 6, "mulscale16": 6,
    "nsqrtasm": 47, "setgotpic": 44, "swapshort": 12, "scale": 4,
    "backupsegs": 21, "restoresegs": 21, "vesasetpalette": 6, "koutp": 1,
    "kinp": 1, "koutpw": 2, "setvmode": 2, "fillscreen16": 27,
    "klabs": 6, "divscale24": 10, "mulscale24": 6, "dmulscale3": 18,
    "divscale12": 10, "drawpixel": 2, "clearbufbyte": 61,
    "cache_high_product": 2, "copybuf": 2, "copybufbyte": 61,
    "divscale32": 4, "divscale16": 10, "divscale30": 10,
    "getkensmessagecrc": 19, "kkmalloc": 5, "kkfree": 5,
}
PRAGMA = re.compile(r'(#pragma\s+aux\s+(\w+)\s*=\\\n)((?:[ \t]*"[^"\n]*",?\\\n)+)')

SINGLE_LINE = re.compile(r'(#pragma\s+aux\s+(\w+)\s*=\s*)((?:"[^"\n]*"[ \t]*)+)(?=parm)')


def check_kit(root):
    for file, digest in TOOLS.items():
        if sha256((root / "binnt" / file).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected Watcom 11.0c tool: {file}")


def source_text(stem):
    """Inline the shared declarations for the production and marker builds."""
    directory = SOURCES if stem in UNITS or stem in ALTERNATES else SOURCES.parent
    text = (directory / (stem + ".c")).read_text(encoding="ascii")
    if stem == "initcache":
        for source, alias in CACHE_HEADER:
            text = text.replace(f'#include "{alias}"',
                                (SOURCES.parent / source).read_text(encoding="ascii"))
    for name in ("../vesregs.h", "vga_io.h", "copybufbyte.h"):
        token = '#include "' + name + '"'
        if token in text:
            text = text.replace(token, (SOURCES / name).read_text(encoding="ascii"))
    if re.search(r'^\s*#\s*include|\b(?:__asm|_asm)\b', text, re.M):
        raise ValueError(f"Untracked input or assembly in {stem}")
    return text


def mark(text, base):
    def replace(match):
        key = match[2]
        if key not in WIDTHS:
            raise ValueError(f"Unmeasured inline helper {key}")
        value = base + list(WIDTHS).index(key)
        end = "" if match.re is SINGLE_LINE else "\\\n"
        return match[1] + "    " + f"0x{value:02x} " * WIDTHS[key] + end

    marked = PRAGMA.sub(replace, SINGLE_LINE.sub(replace, text))
    # FP_SEG is a register selection with no instruction body.
    bodies = PRAGMA.sub("", SINGLE_LINE.sub("", text))
    if re.search(r'^\s*#pragma\s+aux\s+(?!FP_SEG\s*=\s*parm\b)[^\n=]*=', bodies, re.M):
        raise ValueError("Unmarked inline body")
    return marked


def align_markers(original, first, second):
    """Find every expansion and reject any unrelated code or fixup change."""
    code, refs, entries, _ = read_section(original, 1)
    a, afix, aentries, _ = read_section(first, 1)
    b, bfix, bentries, _ = read_section(second, 1)
    if not (len(code) == len(a) == len(b) and entries == aentries == bentries):
        raise ValueError("Marker build changed code layout")
    covered = set()
    counts = Counter()
    keys = tuple(WIDTHS)
    i = 0
    while i < len(code):
        if a[i] == b[i]:
            if a[i] != code[i]:
                raise ValueError(f"Unmarked instruction changed at {i:#x}")
            i += 1
            continue
        key = a[i] - 64
        if not 0 <= key < len(keys) or b[i] != a[i] + 128:
            raise ValueError(f"Unknown expansion at {i:#x}")
        helper = keys[key]
        end = i + WIDTHS[helper]
        if (a[i:end] != bytes([a[i]]) * WIDTHS[helper]
                or b[i:end] != bytes([b[i]]) * WIDTHS[helper]):
            raise ValueError(f"Partial expansion of {helper} at {i:#x}")
        counts[helper] += 1
        covered.update(range(i, end))
        i = end
    outside = []
    for ref in refs:
        field = set(range(ref[0], ref[0] + 4))
        if field.isdisjoint(covered):
            outside.append(ref)
        elif not field <= covered:
            raise ValueError("Partial inline relocation")
    if not (afix == bfix == outside):
        raise ValueError("Marker build changed non-inline references")
    return covered, dict(sorted(counts.items()))


@dataclass(frozen=True)
class Unit:
    stem: str
    start: int
    code: bytes
    fixups: tuple
    shared: int
    inline: int
    counts: dict
    module: Module = ENGINE
    linked: bytes | None = None

    @property
    def stop(self):
        return self.start + len(self.code)

    def metrics(self):
        return {
            "source": self.stem + ".c",
            "module": self.module.name,
            "address": hex(self.module.base + self.start),
            "bytes": len(self.code),
            "shared": self.shared,
            "omf_fixups": len(self.fixups),
            "inline": self.inline,
            "compiler": len(self.code) - self.shared - self.inline,
            "helpers": self.counts,
        }


def normalized_fixups(fixups, constants):
    """Resolve the two named messages back to their proven CONST offsets."""
    result = []
    for offset, relative, symbol, addend in fixups:
        if symbol in ALIASES:
            if addend:
                raise ValueError(f"Unexpected alias addend for {symbol}")
            symbol, addend = ALIASES[symbol]
        elif symbol in MESSAGES:
            message = MESSAGES[symbol]
            if relative or addend or constants.count(message) != 1:
                raise ValueError(f"Unexpected constant reference for {symbol}")
            symbol, addend = "@segment:CONST", constants.index(message)
        result.append((offset, relative, symbol, addend))
    return result


def bounds(stem, publics, size):
    """Return original entry positions including secondary/shared labels."""
    points = sorted(publics)
    names = UNITS[stem] if stem in UNITS else (PUBLICS.get(stem, stem + "_"),)
    first = next(i for i, (_, name) in enumerate(points) if name == names[0])
    group = points[first:first + len(names)]
    if tuple(name for _, name in group) != names:
        raise ValueError(f"Noncontiguous public group in {stem}")
    stop = (points + [(size, "")])[first + len(names)][0]
    start = group[0][0]
    return start, stop, [(offset - start, name) for offset, name in group]


def qualify(stem, triple, original, module=ENGINE):
    original_code, original_refs, publics, sections = original
    start, stop, labels = bounds(stem, publics, len(original_code))
    blob, first, second = triple
    code, refs, entries, parts = read_section(blob, 1)
    if (parts[1]["name"] != "_TEXT" or parts[1]["cls"] != "CODE"
            or parts[1]["attributes"] != sections[1]["attributes"]
            or any(part["data"] for part in parts[2:])
            or any(seg != 1 for seg, _, _ in read_object(blob)[1])):
        raise ValueError(f"Unexpected compiler sections in {stem}")
    if len(code) != stop - start:
        raise ValueError(f"Compiler instructions differ in {stem}")
    for fix in read_fixups(blob):
        if (fix.segment != 1 or fix.frame != (1, 2) or fix.target[0] != 2
                or fix.displacement != 0):
            raise ValueError(f"Unexpected relocation frame or target in {stem}")
    refs = normalized_fixups(refs, sections[2]["data"])
    expected = [(off - start, rel, symbol, addend)
                for off, rel, symbol, addend in original_refs if start <= off < stop]
    if refs != expected or any(off < 0 or off + 4 > len(code) for off, *_ in refs):
        raise ValueError(f"Compiler references differ in {stem}")
    # The original CONST addend lives in the operand. Named externals
    # carry zero instead. Compare instructions around each checked field.
    pos = 0
    for off, *_ in refs:
        if off < pos or code[pos:off] != original_code[start + pos:start + off]:
            raise ValueError(f"Compiler instructions differ in {stem} at {pos:#x}")
        pos = off + 4
    if code[pos:] != original_code[start + pos:stop]:
        raise ValueError(f"Compiler instructions differ in {stem} at {pos:#x}")
    covered, counts = align_markers(blob, first, second)
    expected_inline = INLINE_BYTES.get(stem, ALTERNATES.get(stem))
    if expected_inline is not None and len(covered) != expected_inline:
        raise ValueError(f"Unexpected inline coverage in {stem}")
    shared = 0
    address = module.base + start
    overlaps = [(name, pos - address, size, fields)
                for name, pos, size, fields in CODE
                if pos < module.base + stop and address < pos + size]
    linked = None
    if stem in REGISTERED_NAMES:
        if (stem not in REGISTERED[module] or len(overlaps) != 1
                or overlaps[0][:3] != (stem, 0, len(code))):
            raise ValueError(f"Unowned registered interval in {stem}")
        # Link the untouched compiler object. Never call the 10.5 patch path.
        raw, fixes, externals, _, _ = parse_c_object(stem, blob)
        linked = link_c_span(stem, address, raw, fixes, externals, overlaps[0][3])
    elif stem == "vbe_palette":
        # Only this RET is owned by the registered loadvoxel C replacement.
        ret, entry = labels.pop()
        if (entry != "loadvoxel_" or code[ret] != 0xc3 or ret in covered
                or overlaps != [("loadvoxel", ret, 1, {})]):
            raise ValueError("Changed loadvoxel return ownership")
        shared = 1
    elif overlaps:
        raise ValueError(f"Overlapping registered unit in {stem}")
    if entries != labels:
        raise ValueError(f"Compiler public offsets differ in {stem}")
    return Unit(stem, start, bytes(code), tuple(refs), shared, len(covered), counts,
                module, linked)


def compile_one(root, directory, name, text):
    source = directory / (name + ".c")
    output = source.with_suffix(".obj")
    source.write_text(text, encoding="ascii")
    environment = dict(os.environ, WATCOM=str(root), INCLUDE=str(directory))
    environment.pop("WCC386", None)
    command = [str(root / "binnt/wcc386.exe"), source.name, *FLAGS, "/fo=" + output.name]
    subprocess.run(command, cwd=directory, env=environment, check=True, timeout=45,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return output.read_bytes()


def compile_units(root, directory):
    """Compile in isolation. Read the reference objects only on the verifier side."""
    root = root.resolve(strict=True)
    check_kit(root)
    units = []
    with TemporaryDirectory(prefix="deer-engine11-") as tmp:
        for module, registered in REGISTERED.items():
            baseline = read_module(directory, module)
            names = (*UNITS, *registered) if module == ENGINE else registered
            for name in names:
                text = source_text(name)
                blob = compile_one(root, Path(tmp), name, text)
                first = mark(text, 64)
                if first == text:
                    triple = (blob, blob, blob)
                else:
                    triple = (blob, compile_one(root, Path(tmp), name + "_first", first),
                              compile_one(root, Path(tmp), name + "_second", mark(text, 192)))
                units.append(qualify(name, triple, baseline, module))
    check_kit(root)
    return tuple(sorted(units, key=lambda unit: (unit.module.base, unit.start)))


def coverage(units, baseline):
    """Replace each bundled measurement exactly once, after the full link."""
    if Counter(u.stem for u in units) != Counter(set(UNITS) | REGISTERED_NAMES):
        raise ValueError("Incomplete Watcom 11.0c profile")
    rows = []
    registered = []
    guards = 0
    inline_delta = 0
    spans = {row["span"]: row for row in baseline["c_spans"]}
    for unit in units:
        row = unit.metrics()
        if unit.stem in UNITS:
            if unit.linked is not None:
                raise ValueError(f"Unexpected registered payload for {unit.stem}")
            rows.append(row)
            continue
        old = spans[unit.stem]
        previous = old["patch_bytes_upper_bound"]
        old_inline = old["verified_inline_bytes"]
        if (unit.linked is None or len(unit.linked) != row["bytes"] or unit.shared
                or old["inline_containing_bytes_unattributed"]
                or ALTERNATES.get(unit.stem, old_inline) != row["inline"]
                or previous + old["compiler_bytes_lower_bound"] + old_inline != row["bytes"]):
            raise ValueError(f"Inconsistent registered coverage for {unit.stem}")
        row["removed_guard_bytes"] = previous
        row["inline_change"] = row["inline"] - old_inline
        row["compiler_gain"] = previous - row["inline_change"]
        guards += previous
        inline_delta += row["inline_change"]
        registered.append(row)
    added = sum(r["compiler"] + r["inline"] for r in rows)
    inline = sum(r["inline"] for r in rows) + inline_delta
    extra = added - inline + guards
    total = baseline["whole_code_bearing_bytes"]
    compiler = baseline["compiler_bytes_lower_bound"] + extra
    return {
        "compiler": "Watcom C32 11.0c (binnt)",
        "tools": TOOLS,
        "flags": list(FLAGS),
        "units": rows,
        "registered": registered,
        "extra_source_bytes": added,
        "removed_guard_bytes": guards,
        "patch_bytes_upper_bound": baseline["patch_bytes_upper_bound"] - guards,
        "extra_compiler_bytes": extra,
        "extra_inline_bytes": inline,
        "compiler_bytes_lower_bound": compiler,
        "verified_inline_bytes": baseline["verified_inline_bytes"] + inline,
        "pinned_object_code_bytes_unattributed":
            baseline["pinned_object_code_bytes_unattributed"] - added,
        "whole_code_bearing_bytes": total,
        "whole_assembly_percent_upper_bound": 100 * (total - compiler) / total,
    }
