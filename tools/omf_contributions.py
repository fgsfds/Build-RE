"""Compare loaded OMF sections and symbol references before placement."""
from collections import Counter
from dataclasses import replace

from omf_fixups import Fixup, read_externals, read_fixups
from omf_sections import read_object


def symbolic(fields, externals):
    """Watcom can reorder external declarations. Preserve every symbolic operand."""
    def resolve(item):
        return (2, externals[item[1]]) if item[0] == 2 else item
    return [replace(f, frame=resolve(f.frame), target=resolve(f.target)) for f in fields]


def contributions(name, blob, *, data_section=None, aliases=()):
    sections, labels = read_object(blob, include_static=True)
    real = {i for i, seg in enumerate(sections) if i and seg["cls"] not in ("DEBSYM", "DEBTYP")}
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
    fields = [f for f in read_fixups(blob) if f.segment in real]
    return ([sections[i] for i in sorted(real)], [row for row in labels if row[0] in real],
            publics, Counter(externals), symbolic(fields, externals))


def qualify(name, original, candidate, *, data_section=None, aliases=(), near_calls=(),
            group_by_segment=False):
    before = contributions(name, original)
    after = contributions(name, candidate, data_section=data_section, aliases=aliases)
    if group_by_segment:
        # LEDATA blocks in separate segments may be emitted in either order.
        # Preserve the entire sequence of symbolic fields within each segment.
        for fields in (before[-1], after[-1]):
            fields.sort(key=lambda f: f.segment)
    # For the listed near calls, Watcom uses the target frame and NASM
    # uses the caller's _TEXT. Both links verify the same relative operand
    # with no loader relocation. Keep every other fixup field exact.
    for offset, target in near_calls:
        expected = Fixup(1, offset, 4, 9, True, (5, None), (2, target), 0)
        if before[-1].count(expected) != 1:
            raise ValueError(f"{name} expected near call missing")
        index = before[-1].index(expected)
        if after[-1][index:index+1] == [replace(expected, frame=(0, 1))]:
            after[-1][index] = expected
    for label, a, b in zip(("sections", "local labels", "publics", "externals", "fixups"),
                           before, after, strict=True):
        if a != b:
            raise ValueError(f"{name} {label} differ")
    return candidate
