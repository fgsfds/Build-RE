"""Measure only matched instructions in the complete objects that WLINK placed."""
from c_restoration import (
    code_entries, code_span, instruction_sites, link_code_section, read_object,
    resolve_functions_for_release,
)
from wlink_verification import compare_object, native_records, require


def selected_sites(entries, size, functions, ranges, sites):
    """Map complete verified public functions into a differently ordered object."""
    names = {name: off for off, name in entries}
    require(entries and entries == sorted(entries) and entries[0][0] == 0 and entries[-1][0] < size
            and len(names) == len({off for off, _ in entries}) == len(entries),
            "Ambiguous public entries")
    require(functions and len(set(functions)) == len(functions) == len(ranges)
            and set(functions) <= names.keys(), "Invalid function selection")
    ends = [off for off, _ in entries[1:]] + [size]
    lengths = {name: end - off for (off, name), end in zip(entries, ends)}
    result = set()
    source = set()
    for name, (start, length) in zip(functions, ranges, strict=True):
        require(lengths[name] == length, f"Partial match for {name}")
        covered = sites.intersection(range(start, start + length))
        require(source.isdisjoint(covered), "Overlapping instruction credit")
        source.update(covered)
        result.update(names[name] + i - start for i in covered)
    require(source == sites, "Missing instruction credit")
    return result


def verify_module(image, symbols, blob, parts, unit, release, info, spans, debug, *,
                  partial=False, tail_targets=()):
    """Check the complete native object. Credit only original verified instruction ranges."""
    ranges = []
    linked, matched = link_code_section(blob, unit, release, info, spans, debug, matched_ranges=ranges)
    span = code_span(unit, release, spans)
    _, base, size = parts["_TEXT"]
    sections, publics = read_object(blob)
    entries = sorted((off, name) for idx, off, name in publics if sections[idx]["cls"] == "CODE")
    sites = instruction_sites(ranges, spans)
    if partial:
        functions = resolve_functions_for_release(unit, release)
        offsets = selected_sites(entries, size, functions, ranges, sites)
    else:
        require(size == span["size"] and entries == code_entries(debug, span["offset"], size),
                f"Moved entries in {unit['name']}")
        offsets = {a - span["offset"] for a in sites}
    if partial or matched != size:
        # The C verifier returns selected functions in manifest order. Check
        # WLINK against the entire WCC object, including uncredited functions.
        linked, = [s["data"] for s in sections if s and s["cls"] == "CODE"]
    calls, count = compare_object(image, symbols, parts, linked, blob, tail_targets=tail_targets)
    records = native_records(image, base, size)
    credited = sum(all(pos in offsets for pos in range(at - base, at - base + 4)) for at, *_ in records)
    return len(offsets), credited, calls, count
