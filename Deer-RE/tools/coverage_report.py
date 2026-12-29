"""Measure the verified RDH object spans and check linker page padding."""
import argparse
import json
from pathlib import Path

import animlib_layout
import memcheck_layout
from link_enginera import MODULES
from rdh import Image, OBJECTS, ROOT
from verify_control import (CODE, CONFIG_TEXT_ADDRESS, CONFIG_TEXT_SIZE, GAME_STATE_LAYOUTS,
                            STRING_TABLES, static_data_spans)


def object_spans(manifest):
    # Whole Build intervals below already include both standalone C overlays
    # and the NASM rasterizer. Count each interval under its real LE object.
    for _, address, size, _ in CODE:
        if any(m.base <= address < address + size <= m.base + m.size for m in MODULES):
            continue
        yield 1, address, size
    yield 1, memcheck_layout.PATTERN_BASE, len(memcheck_layout.GUARD_PATTERN)
    yield 3, CONFIG_TEXT_ADDRESS, CONFIG_TEXT_SIZE
    for _, address, size in animlib_layout.DATA:
        yield 3, address, size
    for address, size, _ in GAME_STATE_LAYOUTS.values():
        yield 3, address, size
    for _, layout in STRING_TABLES.values():
        for _, address, size in layout:
            yield 3, address, size
    for _, address, data, _ in static_data_spans():
        yield (1 if address < OBJECTS[2].base else 3), address, len(data)
    for module in MODULES:
        yield module.object_number, module.base, module.size
        for _, offset, size in module.data_sections:
            yield 3, OBJECTS[2].base + offset, size
    for library in manifest.values():
        initialized = library.get("data", [])
        for data in initialized:
            yield 3, OBJECTS[2].base + int(data["offset"], 16), data["size"]
        for row in library["sections"]:
            yield row.get("object", 1), int(row["address"], 16), row["size"]
        # Both CODE and data-only members may also own XI or YI records.
        for row in library["sections"] + initialized:
            for data in row.get("data", []):
                yield 3, OBJECTS[2].base + int(data["offset"], 16), data["size"]


def coverage(image, manifest):
    spans = list(object_spans(manifest))
    results = []
    for number, obj in enumerate(OBJECTS, 1):
        raw = image.file_offset(obj.base)
        stored = min(obj.pages * image.page_size, len(image.blob) - raw)
        size = min(stored, obj.size)
        cursor = obj.base
        gaps = []
        matched = 0
        for start, length in sorted((a, n) for owner, a, n in spans if owner == number):
            end = start + length
            if length <= 0 or start < cursor or end > obj.base + size:
                raise ValueError(f"Overlapping or out-of-bounds span at {start:#x}")
            if start > cursor:
                gaps.append((cursor, start))
            matched += length
            cursor = end
        if cursor < obj.base + size:
            gaps.append((cursor, obj.base + size))
        padding = stored - size
        if image.blob[raw + size:raw + stored] != bytes(padding):
            raise ValueError(f"Nonzero page padding in object {number}")
        results.append({
            "object": number,
            "stored_payload_bytes": size,
            "bytes_in_verified_spans": matched,
            "zero_padding_bytes": padding,
            "unmatched_payload_bytes": size - matched,
            "unmatched_ranges": [[hex(start), hex(end)] for start, end in gaps],
        })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    args = parser.parse_args()
    image = Image(args.original.read_bytes())
    manifest = json.loads((ROOT / "tools/data/library-layout.json").read_text(encoding="utf-8"))
    print(json.dumps(coverage(image, manifest), indent=2))


if __name__ == "__main__":
    main()
