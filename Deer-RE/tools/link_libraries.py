"""Verify linked CODE sections from the pinned Watcom and Rides Again libraries."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PureWindowsPath
import struct

import audio_layout
import emu387
import runtime_layout
import mact_layout
from link_enginera import MODULES, apply_fixups, read_section, verify_span
from rdh import Image, OBJECTS, ROOT


def members(archive):
    kind, length, stop = struct.unpack_from("<BHI", archive)
    page = length + 3
    if kind != 0xF0 or not 7 <= page <= stop <= len(archive):
        raise ValueError("Invalid OMF archive header")
    cursor = page
    while cursor < stop and archive[cursor] != 0xF1:
        start = cursor
        if archive[start] not in (0x80, 0x82):
            raise ValueError(f"Invalid member header at {start:#x}")
        name = archive[start + 4:start + 4 + archive[start + 3]].decode("ascii")
        while cursor + 3 <= stop:
            kind, length = struct.unpack_from("<BH", archive, cursor)
            cursor += 3 + length
            if length < 1 or cursor > stop:
                raise ValueError(f"Invalid record in {name}")
            if kind in (0x8A, 0x8B):
                break
        else:
            raise ValueError(f"Missing module end in {name}")
        yield name, archive[start:cursor]
        cursor = (cursor + page - 1) // page * page


def awe_data_bytes(image, rows):
    """Tie the Creative switch tables to the exact members and their LE fields."""
    archive = ROOT / "tools/inputs/rides-again/AUDIO_WF.LIB"
    objects = {name: blob for name, blob in members(archive.read_bytes())
               if name in audio_layout.AWE_SWITCHES}
    counts = {}
    for row in rows:
        name = row["member"]
        if name not in audio_layout.AWE_SWITCHES:
            continue
        blob = objects.get(name)
        if (not blob or name in counts or hashlib.sha256(blob).hexdigest() != row["sha256"]
                or row["section"] != 1 or row.get("object", 1) != 1):
            raise ValueError(f"Unexpected AWE member {name}")
        code, fields, publics, _ = read_section(blob, 1)
        if len(code) != row["size"]:
            raise ValueError(f"Unexpected AWE size in {name}")
        counts[name] = audio_layout.awe_switch_data(name, code, fields, publics)
        base = int(row["address"], 16)
        symbols = {s: [num, int(off, 16)] for s, (num, off) in row["bindings"].items()}
        fixes = apply_fixups(code, fields, publics, 1, base, symbols)
        verify_span(image, name, base, code, fixes)
    if counts.keys() != audio_layout.AWE_SWITCHES.keys():
        raise ValueError("Missing AWE switch member")
    return sum(counts.values())


def verify(image, libraries, manifest, output, generated_fixups=None, *, collect=None,
           audio_objects=None, runtime_objects=None, mact_objects=None):
    mact = {} if mact_objects is None else dict(mact_objects)
    if mact_objects is not None and (set(mact) != set(mact_layout.MODULES) or "mact" not in libraries):
        raise ValueError("Expected the complete source-built MACT set")
    if runtime_objects is not None:
        members_expected = runtime_layout.BUNDLED_SOURCES if audio_objects is None else runtime_layout.SOURCES
        if (set(runtime_objects) != set(members_expected)
                or not {"watcom", "math", "emu"} <= libraries.keys()):
            raise ValueError("Expected the complete source-built Watcom runtime set")
        emu387.placements(manifest["emu"])
        runtime_layout.placements(manifest["watcom"]["sections"])
        runtime_layout.data_placements(manifest["watcom"]["data"])
        runtime_layout.math_placements(manifest["math"]["sections"])
        runtime_layout.data_placements(manifest["math"]["data"], runtime_layout.MATH_DATA)
    pending = {} if audio_objects is None else dict(audio_objects)
    if audio_objects is not None and set(pending) != set(audio_layout.SOURCE_OBJECTS):
        raise ValueError("Expected the complete Apogee driver and mixer set")
    frames = pending.pop(audio_layout.FRAME_OBJECT, None)
    spans = [(m.base, m.base + m.size, m.name) for m in MODULES]
    data_base = OBJECTS[2].base
    spans.extend((data_base + offset, data_base + offset + size, m.name)
                 for m in MODULES for _, offset, size in m.data_sections)

    def link_data(row, blob, source=None):
        section = row["section"]
        payload, fixes, publics, sections = (
            audio_layout.data_section(blob, section, source) if source else read_section(blob, section)
        )
        expected_class = "BEGDATA" if (row["member"], section) == ("cstrt386", 4) else "DATA"
        if sections[section]["cls"] != expected_class or len(payload) != row["size"]:
            raise ValueError(f"Unexpected initialized DATA section: {row['member']}")
        address = data_base + int(row["offset"], 16)
        if address < data_base or address + len(payload) > data_base + OBJECTS[2].pages * 4096:
            raise ValueError(f"DATA outside stored pages: {row['member']}")
        symbols = {symbol: [number, int(offset, 16)] for symbol, (number, offset)
                   in row.get("bindings", {}).items()}
        expected = apply_fixups(payload, fixes, publics, 3, address, symbols)
        emit(row["member"], address, payload, expected)
        counts.update(data_sections=1, data_bytes=len(payload), data_fixups=len(expected))

    def emit(name, address, payload, expected):
        verify_span(image, name, address, payload, expected)
        if collect is not None:
            collect(address, payload)
        if generated_fixups is not None:
            generated_fixups.update(expected)
        spans.append((address, address + len(payload), name))
        (output / f"{address:05x}.bin").write_bytes(payload)

    output.mkdir(parents=True, exist_ok=True)
    report = {}
    for library, path in libraries.items():
        entry = manifest[library]
        archive = path.read_bytes()
        if hashlib.sha256(archive).hexdigest() != entry["sha256"]:
            raise ValueError(f"Unexpected library: {path}")
        blobs = {hashlib.sha256(blob).hexdigest(): (name, blob) for name, blob in members(archive)}
        if library == "watcom" and runtime_objects is not None:
            originals = dict(blobs.values())
            for name in runtime_layout.LINK_ONLY:
                runtime_layout.qualify(name, originals[name], runtime_objects[name])
        counts = Counter(sections=0, code_bytes=0, le_fixups=0, data_sections=0,
                         data_bytes=0, data_fixups=0)
        for row in entry["sections"]:
            name, blob = blobs[row["sha256"]]
            if name != row["member"]:
                raise ValueError(f"Unexpected member name: {name}")
            source = partial = None
            if runtime_objects is not None and (
                    (library == "watcom" and name in runtime_layout.CLIB_MEMBERS)
                    or (library == "math" and name in runtime_layout.MATH_MEMBERS and name in runtime_objects)
                    or library == "emu"):
                # Use this object for the nested DATA contribution as well.
                blob = runtime_layout.qualify(name, blob, runtime_objects[name])
            if library == "mact" and mact_objects is not None:
                stem = PureWindowsPath(name).stem.upper()
                if stem not in mact:
                    raise ValueError(f"Missing source-built MACT member: {name}")
                blob = mact_layout.qualify(stem, blob, mact.pop(stem))
            if library == "audio" and audio_objects is not None:
                stem = PureWindowsPath(name).stem.upper()
                if stem in audio_layout.AUDIO:
                    source = stem
                    blob = audio_layout.qualify(stem, blob, pending.pop(stem))
                elif stem in audio_layout.GUARDED_C:
                    if row["section"] != 1:
                        raise ValueError(f"Unexpected {stem} section")
                    source, original = stem, blob
                    blob = pending.pop(stem)
                    partial = audio_layout.guarded_section(stem, original, blob, frames)
                elif stem in audio_layout.PARTIAL_ASM:
                    if row["section"] != 1:
                        raise ValueError(f"Unexpected {stem} section")
                    # Only CODE is replaced. The original member still owns DATA.
                    partial = audio_layout.port_section(stem, blob, pending.pop(stem))
            if partial is None:
                payload, fixes, publics, _ = read_section(blob, row["section"])
            else:
                payload, fixes, publics = partial
            if len(payload) != row["size"]:
                raise ValueError(f"Unexpected CODE size: {name}")
            base = int(row["address"], 16)
            object_number = row.get("object", 1)
            owner = OBJECTS[object_number - 1]
            if not owner.base <= base <= owner.base + owner.size - len(payload):
                raise ValueError(f"Section outside LE object: {name}")
            symbols = {symbol: [number, int(offset, 16)] for symbol, (number, offset) in row["bindings"].items()}
            expected = apply_fixups(payload, fixes, publics, object_number, base, symbols)
            emit(name, base, payload, expected)
            counts.update(sections=1, code_bytes=len(payload), le_fixups=len(expected))
            for data_row in row.get("data", []):
                link_data(dict(data_row, member=name), blob, source)
        for row in entry.get("data", []):
            name, blob = blobs[row["sha256"]]
            if name != row["member"]:
                raise ValueError(f"Unexpected member name: {name}")
            if runtime_objects is not None and (
                    (library == "watcom" and name in runtime_layout.CLIB_DATA)
                    or (library == "math" and name in runtime_layout.MATH_DATA)):
                blob = runtime_layout.qualify(name, blob, runtime_objects[name])
            link_data(row, blob)
            for data_row in row.get("data", []):
                link_data(dict(data_row, member=name), blob)
        report[library] = dict(counts)
    if mact:
        raise ValueError(f"Unused MACT objects: {sorted(mact)}")
    if pending:
        raise ValueError(f"Unused audio objects: {sorted(pending)}")
    spans.sort()
    for previous, following in zip(spans, spans[1:]):
        if previous[1] > following[0]:
            raise ValueError(f"Overlapping linked sections: {previous[2]} and {following[2]}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("upstream", type=Path, help="pinned Redneck-Rampage-RE checkout")
    parser.add_argument("clib", type=Path, help="Watcom 10.5 LIB386/DOS/CLIB3R.LIB")
    parser.add_argument("--math", type=Path, help="Watcom 10.5 LIB386/MATH387R.LIB")
    parser.add_argument("--emu", type=Path, help="Watcom 10.5 LIB386/DOS/EMU387.LIB")
    args = parser.parse_args()
    image = Image(args.original.read_bytes())
    manifest = json.loads((ROOT / "tools/data/library-layout.json").read_text(encoding="utf-8"))
    libraries = {"watcom": args.clib, "audio": args.upstream / "AUDIO_WF.LIB",
                 "mact": args.upstream / "mact/MACT386.LIB"}
    if args.math:
        libraries["math"] = args.math
    if args.emu:
        libraries["emu"] = args.emu
    print(json.dumps(verify(image, libraries, manifest, ROOT / "work/libraries"), indent=2))


if __name__ == "__main__":
    main()
