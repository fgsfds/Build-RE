"""Verify native OMF contributions in an independently linked DOS/4G subsystem."""
import re
from struct import unpack_from

from le import PAGE, target_operand
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object


def require(condition, message):
    if not condition:
        raise ValueError(message)


def map_publics(text):
    """Use the actual linker map to locate every public."""
    symbols = {}
    for obj, offset, name in re.findall(r"^([0-9a-f]{4}):([0-9a-f]{8})[+* ]\s+(\w+)\s*$",
                                         text, re.MULTILINE | re.IGNORECASE):
        require(name not in symbols, f"Duplicate public {name}")
        symbols[name] = int(obj, 16), int(offset, 16)
    return symbols


def contributions(text, source, *, required=frozenset({"_TEXT", "CONST", "CONST2", "_DATA"})):
    """Read the contiguous verbose map rows for a single WCC or WASM source."""
    pattern = re.compile(r"^(\S*)\s+(\w+)\s+\w+\s+([0-9a-f]{4}):([0-9a-f]{8})\s+!\s+([0-9a-f]{8})\s*$", re.I)
    rows = {}
    active = False
    for line in text.splitlines():
        match = pattern.match(line)
        if not match:
            active = False
            continue
        owner, section, obj, offset, size = match.groups()
        if owner:
            # WCC records a full DOS path. WASM stores the input basename.
            expected = source if source.endswith(".asm") else "c:\\" + source
            active = owner.lower() == expected.lower()
        if active:
            require(section not in rows, f"Duplicate section {source} {section}")
            rows[section] = int(obj, 16), int(offset, 16), int(size, 16)
    require(required <= rows.keys(), f"Missing {source} sections")
    return rows


def verify_layout(debug, symbols, source, part, fields):
    """Match each public and its size within the same complete release data group."""
    obj, start, size = part
    require(obj == 2 and size == sum(width for _, width in fields), "Data group extent differs")
    origin = debug.symbol(source, fields[0][0], 3)
    offset = 0
    for label, width in fields:
        require(width > 0 and debug.symbol(source, label, 3) == origin + offset
                and symbols.get(label) == (obj, start + offset), f"Wrong {source} layout at {label}")
        offset += width


def verify_object(image, symbols, parts, blob):
    """Check public entries and every initialized data byte against actual placements."""
    sections, pubs = read_object(blob)
    require({s["name"] for s in sections if s} == parts.keys(), "Map and OMF sections differ")
    for section in filter(None, sections):
        name = section["name"]
        obj, at, size = parts[name]
        require(obj == (1 if name == "_TEXT" else 2), f"Wrong object for {name}")
        require(size == len(section["data"]) and at + size <= image.objects[obj - 1][0],
                f"Wrong extent of {name}")
        start = image.object_offset(obj) + at
        if name == "_BSS" or section.get("cls") == "BSS":
            require(start >= len(image.payload), "BSS overlaps initialized data")
        elif name != "_TEXT":
            require(image.payload[start:start + size] == section["data"], f"Wrong {name} contents")
    for idx, offset, name in pubs:
        obj, start, size = parts[sections[idx]["name"]]
        require(offset < size and symbols.get(name) == (obj, start + offset), f"Wrong placement of {name}")


def compare_operands(image, symbols, parts, reference, raw, fixups, externals, names):
    """Check relative calls and absolute LE references without changing either image."""
    _, placed, size = parts["_TEXT"]
    require(len(raw) == len(reference) == size, "Code extent differs")
    native = image.payload[placed:placed + size]
    require(len(native) == size, "Truncated linked code")
    expected = []
    calls = pos = 0
    for fixup in sorted(fixups, key=lambda item: item.offset):
        off = fixup.offset
        require(names[fixup.segment] == "_TEXT" and (fixup.location, fixup.width) == (9, 4)
                and pos <= off <= size - 4, "Unsupported or overlapping OMF fixup")
        require(reference[pos:off] == native[pos:off], "Linked instruction mismatch")
        method, idx = fixup.target
        if method == 2:
            obj, base = symbols[externals[idx]]
        else:
            require(method == 0 and names[idx] == "CONST", "Unexpected local data reference")
            obj, base, _ = parts["CONST"]
        target = base + unpack_from("<i", raw, off)[0] + fixup.displacement
        site = placed + off
        if fixup.relative:
            require(obj == 1 and off and native[off - 1] == 0xe8
                    and site + 4 + unpack_from("<i", native, off)[0] == target, "Wrong relative call")
            calls += 1
        else:
            require(obj == 2 and target_operand(native, off) == target, "Wrong data target")
            for page in range(site // PAGE, (site + 3) // PAGE + 1):
                expected.append((site, 7, 16 if target > 0xffff else 0, obj, page))
        pos = off + 4
    require(reference[pos:] == native[pos:], "Linked instruction tail differs")
    actual = sorted((page * PAGE + disp, kind, flags, obj, page)
                    for page, records in enumerate(image.fixup_pages)
                    for kind, flags, disp, obj in records
                    if placed <= page * PAGE + disp < placed + size)
    require(actual == expected, "Native relocation sites, classes or widths differ")
    return calls, len(expected)


def compare_object(image, symbols, parts, reference, blob):
    sections, _ = read_object(blob)
    names = {idx: s["name"] for idx, s in enumerate(sections) if s}
    raw, = (s["data"] for s in sections if s and s["name"] == "_TEXT")
    return compare_operands(image, symbols, parts, reference, raw,
                            read_fixups(blob), read_externals(blob), names)
