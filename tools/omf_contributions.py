"""Compare loaded OMF sections and symbol references before placement."""
from collections import Counter
from dataclasses import replace

from omf_fixups import read_externals, read_fixups
from omf_sections import read_object


def symbolic(fields, externals):
    """Watcom can reorder external declarations. Preserve every symbolic operand."""
    def resolve(item):
        return (2, externals[item[1]]) if item[0] == 2 else item
    return [replace(f, frame=resolve(f.frame), target=resolve(f.target)) for f in fields]


def check_empty_suffix(name, sections, labels, fields, first, expected):
    """Require an exact declaration with no storage, symbols or references."""
    end = first + len(expected)
    ids = range(first, end)
    suffix = tuple((s["name"], s["cls"], s["attributes"]) for s in sections[first:])
    # Watcom 10.5 /d1+ appends these non-loadable records after GF1ISR's
    # empty FAR_DATA segment. No loaded field may point into the suffix.
    debug = (("$$SYMBOLS", "DEBSYM", 0x20), ("$$TYPES", "DEBTYP", 0x20),
             ("$$TYPES", "DEBTYP", 0x20))
    valid = (expected, expected + debug) if name == "GF1ISR" else (expected,)

    def refers_to_suffix(f):
        return any(method == 0 and (index in ids or (f.segment < first and index >= end))
                   for method, index in (f.frame, f.target))

    if (first > len(sections) or suffix not in valid
            or any(sections[i]["data"] for i in ids)
            or any(i >= first for i, _, _ in labels)
            or any(f.segment in ids or refers_to_suffix(f) for f in fields)):
        raise ValueError(f"Unexpected or referenced empty segment in {name}")
    return ids


def contributions(name, blob, *, data_section=None, aliases=(), empty_suffix=None):
    sections, labels = read_object(blob, include_static=True)
    real = {i for i, seg in enumerate(sections) if i and seg["cls"] not in ("DEBSYM", "DEBTYP")}
    fixups = read_fixups(blob)
    if empty_suffix:
        real.difference_update(check_empty_suffix(name, sections, labels, fixups, *empty_suffix))
    if sections[1]["cls"] != "CODE" or any(sections[i]["cls"] not in ("DATA", "BSS")
                                            for i in real - {1}):
        raise ValueError(f"Unexpected loaded segment in {name}")
    if data_section:
        for i in real:
            if sections[i]["cls"] == "DATA" and sections[i]["data"]:
                sections[i]["data"] = data_section(blob, i, name)[0]
    publics = read_object(blob)[1]
    # Heap members publish DATA or BSS after their code entry. Keep the
    # alternate names adjacent to that entry in the original order.
    tails = {}
    for target, alias in aliases:
        matches = [row for row in publics if row[0] == 1 and row[2] == target]
        if len(matches) != 1 or any(s == alias for _, _, s in labels):
            raise ValueError(f"Invalid public alias {alias} for {name}")
        anchor = tails.get(target, matches[0])
        entry = (*anchor[:2], alias)
        for table in (publics, labels):
            table.insert(table.index(anchor) + 1, entry)
        tails[target] = entry
    externals = read_externals(blob)
    fields = [f for f in fixups if f.segment in real]
    return ([sections[i] for i in sorted(real)], [row for row in labels if row[0] in real],
            publics, Counter(externals), symbolic(fields, externals))


def qualify(name, original, candidate, *, data_section=None, aliases=(), group_by_segment=False,
            empty_suffix=None):
    before = contributions(name, original, empty_suffix=empty_suffix)
    after = contributions(name, candidate, data_section=data_section, aliases=aliases,
                          empty_suffix=empty_suffix)
    if group_by_segment:
        # LEDATA blocks in separate segments may be emitted in either order.
        # Preserve the entire sequence of symbolic fields within each segment.
        for fields in (before[-1], after[-1]):
            fields.sort(key=lambda f: f.segment)
    for label, a, b in zip(("sections", "local labels", "publics", "externals", "fixups"),
                           before, after, strict=True):
        if a != b:
            raise ValueError(f"{name} {label} differ")
    return candidate
