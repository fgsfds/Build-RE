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
    for target, alias in aliases:
        matches = [(section, offset, alias) for section, offset, s in publics
                   if s == target and section == 1]
        if len(matches) != 1 or any(s == alias for _, _, s in labels):
            raise ValueError(f"Invalid public alias {alias} for {name}")
        publics.extend(matches)
        labels.extend(matches)
    externals = read_externals(blob)
    fields = [f for f in read_fixups(blob) if f.segment in real]
    return ([sections[i] for i in sorted(real)], [row for row in labels if row[0] in real],
            publics, Counter(externals), symbolic(fields, externals))


def qualify(name, original, candidate, *, data_section=None, aliases=()):
    before = contributions(name, original)
    after = contributions(name, candidate, data_section=data_section, aliases=aliases)
    for label, a, b in zip(("sections", "local labels", "publics", "externals", "fixups"),
                           before, after, strict=True):
        if a != b:
            raise ValueError(f"{name} {label} differ")
    return candidate
