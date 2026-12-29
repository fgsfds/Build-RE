"""Measure inline assembly using separate, verification-only Watcom objects.

Ordinary builds verify a digest of the source, CODE, public offsets and
measured ranges. Regeneration additionally needs matching-decomp and Capstone.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

from omf_sections import read_object


MALLOC_HEADER_SHA256 = "d269c7807424c126231a7e2196058fd067148c4505fc29b91c0308830a941a30"
MALLOC_INCLUDE = re.compile(r'^[ \t]*#\s*include\s*<malloc\.h>[ \t]*$', re.M)
CATALOG = Path(__file__).resolve().parent / "inputs" / "c-inline.json"
LOCAL = re.compile(r'^[ \t]*#\s*include\s*"([\w.-]+)"[ \t]*$', re.M)
COMMENTS = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)
RAW = re.compile(r"\b(?:__asm|_asm|asm)\b", re.I)
AUX = re.compile(r"#\s*pragma\s+aux\b", re.I)


def expanded_source(path, parents=(), *, watcom=None):
    """Include local headers and the pinned DOS stack helper in inline proofs."""
    if path in parents:
        raise ValueError(f"Recursive inline audit include in {path.name}")
    text = path.read_text(encoding="utf-8")
    text = LOCAL.sub(lambda m: expanded_source(path.with_name(m[1]), parents + (path,),
                                               watcom=watcom), text)
    if MALLOC_INCLUDE.search(text):
        if watcom is None:
            raise ValueError("Inline audit requires Watcom malloc.h")
        header = (Path(watcom) / "H" / "malloc.h").read_bytes()
        if sha256(header).hexdigest() != MALLOC_HEADER_SHA256:
            raise ValueError("Unexpected Watcom malloc.h")
        text = MALLOC_INCLUDE.sub(lambda m: header.decode("ascii").replace("\r\n", "\n"), text)
    return text


# Watcom register contracts, external name aliases and non-returning
# declarations have no instructions. Recognize only the full forms in use.
# Any other aux directive still needs a measured object.
REGISTER_ONLY = re.compile(
    r"^[ \t]*#pragma aux \w+ (?:aborts|"
    r'"[a-zA-Z_]\w*"|'
    r"= \"\" parm nomemory \[(e?[abcd]x|[abcd][lh]|esi|edi)\] value \[\1\] modify exact (?:nomemory )?\[\]"
    r"|parm \[eax\] \[edx\] \[ebx\] value \[dx eax\] modify exact \[eax edx ebx ecx\]"
    r"|modify exact \[eax ebx ecx edx esi edi\]"
    r"|modify \[edx\]"
    r");[ \t]*$", re.M,
)


# Only elide an entire single-line aux definition with a simple, inactive
# release guard. Unknown flags, continuations and compound guards still
# require evidence. The certificate always covers the full source.
RELEASE_AUX = re.compile(
    r"^#ifdef (RELEASE_(?:US|EU|SEPT))\n#pragma aux [^\\\n]+\n#endif[ \t]*$", re.M,
)
REDEFINED_RELEASE = re.compile(r"^[ \t]*#\s*(?:define|undef)\s+RELEASE_(?:US|EU|SEPT)\b", re.M)


def has_inline_asm(source, define=""):
    clean = COMMENTS.sub("", source)
    if (define in ("/dRELEASE_US", "/dRELEASE_EU", "/dRELEASE_SEPT")
            and not REDEFINED_RELEASE.search(clean)):
        clean = RELEASE_AUX.sub(lambda m: m[0] if define[2:] == m[1] else "", clean)
    return bool(RAW.search(clean) or AUX.search(REGISTER_ONLY.sub("", clean)))


def code_layout(blob):
    sections, publics = read_object(blob)
    idx, = [i for i, section in enumerate(sections) if section and section["cls"] == "CODE"]
    entries = sorted((name, off) for sec, off, name in publics if sec == idx)
    return bytes(sections[idx]["data"]), entries


def certificate(source, blob, ranges):
    """Exclude variable OMF timestamps. Never use audit data for linking."""
    code, entries = code_layout(blob)
    end = 0
    if not ranges:
        raise ValueError("Empty inline measurement")
    for start, stop in ranges:
        if type(start) is not int or type(stop) is not int or not end <= start < stop <= len(code):
            raise ValueError("Invalid or overlapping inline measurement")
        end = stop
    evidence = json.dumps([source, entries, ranges], separators=(",", ":")).encode()
    return dict(ranges=ranges, sha256=sha256(evidence + b"\0" + code).hexdigest())


def measured_sites(source, blob, proof, selection, matched):
    """Translate measured OMF sites only within independently matched code."""
    if not proof or proof != certificate(source, blob, proof["ranges"]):
        raise ValueError("Missing or stale inline measurement. Run tools/c_inline.py")
    if selection is None:
        starts = [0]
    else:
        _, entries = code_layout(blob)
        positions = dict(entries)
        starts = [positions[name] for name in selection]
    sites = set()
    for start, (site, size) in zip(starts, matched, strict=True):
        for lo, hi in proof["ranges"]:
            if lo < start + size and start < hi:
                if not start <= lo < hi <= start + size:
                    raise ValueError("Inline instructions cross a matched boundary")
                sites.update(range(site + lo - start, site + hi - start))
    return sites


def marker_options(name):
    if name == "wad.c":
        return {"dword_markers": True}
    return {"unique_ends": True}


WORD_OUT = '#pragma aux koutpw = "out dx,ax" parm [edx][eax] modify exact'
WORD_PROBE = WORD_OUT.replace('"out dx,ax"', '"in ax,dx"')


def word_port_sites(ordinary, diagnostic, decode):
    """Find complete word OUTs using a same-width probe. Never run the probe."""
    from omf_fixups import read_externals, read_fixups

    def layout(blob):
        locals_ = []
        sections, publics = read_object(blob, local_publics=locals_)
        code, = [s for s in sections if s and s["cls"] == "CODE"]
        data = bytes(code.pop("data"))
        local_indices = set()
        externals = read_externals(blob, local_indices=local_indices)
        return data, (sections, publics, locals_, externals, local_indices, read_fixups(blob))

    code, original = layout(ordinary)
    probe, measured = layout(diagnostic)
    if original != measured or len(code) != len(probe):
        raise ValueError("Word port probe changed OMF layout or fixups")
    ranges = []
    end = 0
    for start, size, *_ in decode(code, 0):
        if start != end or not 0 < size <= len(code) - start:
            raise ValueError("Incomplete word port probe")
        end = start + size
        if code[start:end] != probe[start:end]:
            if code[start:end] != b"\x66\xef" or probe[start:end] != b"\x66\xed":
                raise ValueError("Word port probe changed another instruction")
            ranges.append([start, end])
    if not ranges or end != len(code):
        raise ValueError("Incomplete word port probe")
    return ranges


def diagnostic_sources(name, source, instrument):
    """Mark each helper once, keeping every copy a complete translation unit."""
    # Three marker bytes change the padding after WAD_AddFile. Use a
    # four-byte pair to preserve the next public and all branch widths.
    marked, count = instrument(source, **marker_options(name))
    if not count:
        raise ValueError(f"No measurable inline helpers in {name}")
    if name != "engine.c":
        return [marked]

    # Instrumenting the port writes and screen fills together widens the
    # short JE in qsetmode640350. Keep its exact encoding in both checks.
    left, sep, rest = source.partition("#pragma aux setvmode ")
    right = sep + rest
    # Extra bytes at each word write also change setxmode's branch layout.
    # Leave that one helper untouched in both marker passes. The third
    # copy substitutes an equal-width IN only in its aux declaration.
    if WORD_PROBE in source:
        raise ValueError("Ambiguous word port definition")
    before, word, after = left.partition(WORD_OUT)
    first, a = instrument(before, unique_ends=True)
    tail, b = instrument(after, unique_ends=True) if word else ("", 0)
    second, c = instrument(right, unique_ends=True)
    if not (a + b) or not c or a + b + c + bool(word) != count:
        raise ValueError("Incomplete engine helper partition")
    copies = [first + word + tail + right, left + second]
    if word:
        if source.count(WORD_OUT) != 1:
            raise ValueError("Ambiguous word port definition")
        copies.append(source.replace(WORD_OUT, WORD_PROBE))
    return copies


def refresh(cr, scripts, build_dir, watcom, dosbox):
    """Compile matched/marked pairs together. Never execute a marked object."""
    sys.path.insert(0, str(scripts.resolve()))
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    from mark_watcom_aux import instrument
    from marker_branches import review_branches

    decode = Cs(CS_ARCH_X86, CS_MODE_32).disasm_lite
    manifest = cr.load_manifest()
    units, pairs = [], []
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        for header in cr.C_SRC.glob("*.h"):
            shutil.copyfile(header, scratch / header.name)
        for unit in manifest["units"]:
            path = cr.C_SRC / unit["source"]
            source = expanded_source(path, watcom=watcom)
            if not has_inline_asm(source):
                continue
            if RAW.search(COMMENTS.sub("", source)):
                raise ValueError(f"Unmeasured raw inline assembly in {path.name}")
            shutil.copyfile(path, scratch / path.name)
            units.append(unit)
            shadows = []
            for marked in diagnostic_sources(path.name, source, instrument):
                name = f"m{len(units):05d}"
                shadow = dict(unit, name=name, source=name + ".c")
                (scratch / shadow["source"]).write_text(marked, encoding="ascii")
                units.append(shadow)
                shadows.append((name, path.name == "engine.c" and WORD_PROBE in marked))
            pairs.append((unit, shadows, source))
        objects = cr.compile_units(units, build_dir, watcom, dosbox, manifest, source_dir=scratch)
    result = {}
    for unit, shadows, source in pairs:
        for release, stem, define in cr.compile_targets_for_unit(unit):
            ordinary = objects[unit["name"], release].read_bytes()
            if not has_inline_asm(source, define):
                for name, _ in shadows:
                    marked = objects[name, release].read_bytes()
                    if (code_layout(ordinary) != code_layout(marked)
                            or cr.read_fixups(ordinary) != cr.read_fixups(marked)
                            or cr.read_externals(ordinary) != cr.read_externals(marked)):
                        raise ValueError(f"{stem}: unexpected active inline helper")
                continue
            ranges = []
            checks = set()
            for name, word_probe in shadows:
                marked = objects[name, release].read_bytes()
                if word_probe:
                    ranges.extend(word_port_sites(ordinary, marked, decode))
                    continue
                review = review_branches(ordinary, marked, show_inline=True,
                                         **marker_options(unit["source"]))
                if review["mismatches"] or review["inline"]["split_prefixes"]:
                    raise ValueError(f"{stem}: incomplete inline proof")
                ranges.extend(review["inline"]["ranges"])
                checks.add(review["checked_local_branches"])
            if len(checks) != 1:
                raise ValueError(f"{stem}: inconsistent branch coverage")
            # All offsets refer to the same ordinary object. The certificate
            # rejects overlaps, including duplicates from different copies.
            result[stem] = certificate(source, ordinary, sorted(ranges))
            size = sum(hi - lo for lo, hi in ranges)
            print(f"{stem}: {size} inline bytes, {checks.pop()} local branches checked "
                  f"across {len(shadows)} diagnostic build{'s' if len(shadows) != 1 else ''}")
    return result


def main():
    import c_restoration as cr

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scripts", type=Path, required=True)
    parser.add_argument("--build", type=Path, default=cr.ROOT / "work" / "inline-audit")
    parser.add_argument("--watcom", type=Path, default=cr.DEFAULT_WATCOM)
    parser.add_argument("--dosbox", type=Path, default=cr.DEFAULT_DOSBOX)
    parser.add_argument("--write", action="store_true", help="Refresh the tracked measurements")
    args = parser.parse_args()
    proof = refresh(cr, args.scripts, args.build, args.watcom, args.dosbox)
    if args.write:
        CATALOG.write_text(json.dumps(proof, indent=2) + "\n", encoding="ascii")
    elif proof != json.loads(CATALOG.read_text(encoding="ascii")):
        raise ValueError("Inline audit differs from the recorded measurements")


if __name__ == "__main__":
    main()
