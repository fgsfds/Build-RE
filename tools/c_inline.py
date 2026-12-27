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


CATALOG = Path(__file__).resolve().parent / "inputs" / "c-inline.json"
LOCAL = re.compile(r'^[ \t]*#\s*include\s*"([\w.-]+)"[ \t]*$', re.M)
COMMENTS = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)
RAW = re.compile(r"\b(?:__asm|_asm|asm)\b", re.I)
AUX = re.compile(r"#\s*pragma\s+aux\b", re.I)


def expanded_source(path, parents=()):
    """Include local headers in both the audit and its source fingerprint."""
    if path in parents:
        raise ValueError(f"Recursive inline audit include in {path.name}")
    text = path.read_text(encoding="utf-8")
    return LOCAL.sub(lambda m: expanded_source(path.with_name(m[1]), parents + (path,)), text)


def has_inline_asm(source):
    clean = COMMENTS.sub("", source)
    return bool(RAW.search(clean) or AUX.search(clean))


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


def refresh(cr, scripts, build_dir, watcom, dosbox):
    """Compile matched/marked pairs together. Never execute a marked object."""
    sys.path.insert(0, str(scripts.resolve()))
    from mark_watcom_aux import instrument
    from marker_branches import review_branches

    manifest = cr.load_manifest()
    units, pairs = [], []
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        for header in cr.C_SRC.glob("*.h"):
            shutil.copyfile(header, scratch / header.name)
        for unit in manifest["units"]:
            path = cr.C_SRC / unit["source"]
            source = expanded_source(path)
            if not has_inline_asm(source):
                continue
            if RAW.search(COMMENTS.sub("", source)):
                raise ValueError(f"Unmeasured raw inline assembly in {path.name}")
            marked, count = instrument(source, unique_ends=True)
            if not count:
                raise ValueError(f"No measurable inline helpers in {path.name}")
            name = f"m{len(pairs):05d}"
            shadow = dict(unit, name=name, source=name + ".c")
            shutil.copyfile(path, scratch / path.name)
            (scratch / shadow["source"]).write_text(marked, encoding="ascii")
            units.extend((unit, shadow))
            pairs.append((unit, shadow, source))
        objects = cr.compile_units(units, build_dir, watcom, dosbox, manifest, source_dir=scratch)
    result = {}
    for unit, shadow, source in pairs:
        for release, stem, _ in cr.compile_targets_for_unit(unit):
            ordinary = objects[unit["name"], release].read_bytes()
            marked = objects[shadow["name"], release].read_bytes()
            review = review_branches(ordinary, marked, unique_ends=True, show_inline=True)
            if review["mismatches"] or review["inline"]["split_prefixes"]:
                raise ValueError(f"{stem}: incomplete inline proof")
            inline = review["inline"]
            result[stem] = certificate(source, ordinary, inline["ranges"])
            print(f"{stem}: {inline['bytes']} inline bytes, "
                  f"{review['checked_local_branches']} local branches checked")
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
