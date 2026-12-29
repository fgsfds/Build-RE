"""Verify native OMF contributions in an independently linked DOS/4G subsystem."""
import re
from struct import unpack_from

from le import PAGE, target_operand
from omf_fixups import read_externals, read_fixups, same_data_targets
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


def part_key(name, size):
    # With an explicit BSS definition WCC may emit a second, empty _BSS.
    # Keep its extent and location in the proof independently of the data.
    return (name, 0) if name == "_BSS" and size == 0 else name


def contributions(text, source, *, required=frozenset({"_TEXT", "CONST", "CONST2", "_DATA"})):
    """Read the contiguous verbose map rows for one source module."""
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
            # WCC records a full DOS path. The assemblers store a basename.
            expected = source if source.endswith(".asm") else "c:\\" + source
            active = owner.lower() == expected.lower()
        if active:
            key = part_key(section, int(size, 16))
            require(key not in rows, f"Duplicate section {source} {section}")
            rows[key] = int(obj, 16), int(offset, 16), int(size, 16)
    if ("_BSS", 0) in rows and "_BSS" in rows:
        require(rows["_BSS", 0][:2] == rows["_BSS"][:2], "Empty BSS and storage disagree")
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


def debug_only(section):
    return (section["name"], section.get("cls")) in {("$$SYMBOLS", "DEBSYM"), ("$$TYPES", "DEBTYP")}


def object_parts(sections):
    return {i: part_key(s["name"], len(s["data"]))
            for i, s in enumerate(sections) if s and not debug_only(s)}


def native_records(image, start, size):
    return sorted((page * PAGE + disp, kind, flags, obj, page)
                  for page, records in enumerate(image.fixup_pages)
                  for kind, flags, disp, obj in records
                  if start <= page * PAGE + disp < start + size)


def absolute_records(site, obj, target):
    return [(site, 7, 16 if target > 0xffff else 0, obj, page)
            for page in range(site // PAGE, (site + 3) // PAGE + 1)]


def initialized_data(image, parts, start, raw, fixups, names, named=None):
    """Check initialized bytes and native pointers into this module's CONST and _DATA."""
    native = image.payload[start:start + len(raw)]
    pos = 0
    expected = []
    for fixup in sorted(fixups, key=lambda f: f.offset):
        off = fixup.offset
        method, idx = fixup.target
        require(not fixup.relative and (fixup.location, fixup.width) == (9, 4)
                and pos <= off <= len(raw) - 4, "Unexpected data fixup")
        addend = unpack_from("<i", raw, off)[0] + fixup.displacement
        if method == 2 and named and idx in named:
            segment, offset, _ = named[idx]
            require(fixup.segment == segment and addend == 0, "Wrong named data pointer")
            obj, base, size = parts["_DATA"]
            addend = offset
        else:
            require(method == 0 and names.get(idx) == "CONST", "Unexpected data fixup")
            obj, base, size = parts["CONST"]
        require(native[pos:off] == raw[pos:off] and 0 <= addend < size
                and target_operand(native, off) == base + addend, "Wrong initialized pointer")
        expected.extend(absolute_records(start + off, obj, base + addend))
        pos = off + 4
    require(native[pos:] == raw[pos:], "Wrong initialized contents")
    require(native_records(image, start, len(raw)) == expected, "Wrong initialized data relocations")


def verify_object(image, symbols, parts, blob):
    """Check public entries and every initialized data byte against actual placements."""
    private = []
    sections, pubs = read_object(blob, local_publics=private)
    names = object_parts(sections)
    require(set(names.values()) == parts.keys() and len(names) == len(parts), "Map and OMF sections differ")
    fixups = read_fixups(blob)
    named = {}
    if any(f.target[0] == 2 and names.get(f.segment) == "_DATA" for f in fixups):
        local = set()
        externals = read_externals(blob, local_indices=local)
        named = same_data_targets(sections, pubs + private, private, externals, local, fixups)
    for idx, name in names.items():
        section = sections[idx]
        obj, at, size = parts[name]
        require(obj == (1 if name == "_TEXT" else 2), f"Wrong object for {name}")
        require(size == len(section["data"]) and at + size <= image.objects[obj - 1][0],
                f"Wrong extent of {name}")
        start = image.object_offset(obj) + at
        local = [f for f in fixups if f.segment == idx]
        if section["name"] == "_BSS" or section.get("cls") == "BSS":
            require(not any(section["data"]), "Nonzero BSS initializer")
            require(start >= len(image.payload) and not local, "BSS overlaps initialized data or has fixups")
        elif name != "_TEXT":
            initialized_data(image, parts, start, section["data"], local, names, named)
    for idx, offset, name in pubs:
        obj, start, size = parts[names[idx]]
        require(offset < size and symbols.get(name) == (obj, start + offset), f"Wrong placement of {name}")


def local_symbols(symbols, parts, names, local_publics):
    """Resolve each LPUBDEF against its own contribution. Do not export it to other objects."""
    result = symbols.copy()
    for idx, offset, name in local_publics:
        obj, start, size = parts[names[idx]]
        require(name not in result and offset < size, f"Unexpected local symbol {name}")
        result[name] = obj, start + offset
    return result


def compare_operands(image, symbols, parts, reference, raw, fixups, externals, names, *,
                     local_indices=frozenset(), private=None, tail_targets=()):
    """Check relative calls, declared tail jumps and absolute LE references."""
    _, placed, size = parts["_TEXT"]
    require(len(raw) == len(reference) == size, "Code extent differs")
    native = image.payload[placed:placed + size]
    require(len(native) == size, "Truncated linked code")
    expected = []
    calls = pos = 0
    tails = []
    for fixup in sorted(fixups, key=lambda item: item.offset):
        off = fixup.offset
        require(names[fixup.segment] == "_TEXT" and (fixup.location, fixup.width) == (9, 4)
                and pos <= off <= size - 4, "Unsupported or overlapping OMF fixup")
        require(reference[pos:off] == native[pos:off], "Linked instruction mismatch")
        method, idx = fixup.target
        if method == 2:
            # LPUBDEF and a public from another object can have the same
            # spelling. Only LEXTDEF indices may use this object's local.
            scope = private if idx in local_indices else symbols
            require(0 < idx < len(externals) and scope is not None and externals[idx] in scope,
                    "Unresolved external in its OMF scope")
            obj, base = scope[externals[idx]]
        else:
            section = names.get(idx)
            require(method == 0 and section in ("CONST", "CONST2", "_TEXT", "_DATA", "_BSS")
                    and section in parts, "Unexpected local reference")
            obj, base, length = parts[section]
            if section != "_TEXT":
                require(obj == 2 and not fixup.relative, "Invalid private data reference")
        target = base + unpack_from("<i", raw, off)[0] + fixup.displacement
        if method == 0:
            require(base <= target < base + length, "Local target outside contribution")
        site = placed + off
        if fixup.relative:
            require(obj == 1 and off > pos and raw[off - 1] == native[off - 1]
                    and site + 4 + unpack_from("<i", native, off)[0] == target, "Wrong relative target")
            # A conditional tail has an explicit fall-through RET. Require
            # the exact condition in the declaration as well as both images.
            conditional = (off - pos >= 2 and raw[off - 2:off] == b"\x0f\x85"
                           and native[off - 2:off] == b"\x0f\x85"
                           and raw[off + 4:off + 5] == native[off + 4:off + 5] == b"\xc3")
            if native[off - 1] == 0xe9 or conditional:
                # A terminal jump transfers control to the exact public entry.
                # Never accept an interior label or count a jump as a call.
                require(method == 2 and idx not in local_indices and target == base,
                        "Wrong tail jump target")
                tails.append(("jne " if conditional else "") + externals[idx])
            else:
                require(native[off - 1] == 0xe8, "Wrong relative call opcode")
                calls += 1
        else:
            require(obj in (1, 2) and target_operand(native, off) == target, "Wrong absolute target")
            expected.extend(absolute_records(site, obj, target))
        pos = off + 4
    require(sorted(tails) == sorted(tail_targets), "Unexpected tail jumps")
    require(reference[pos:] == native[pos:], "Linked instruction tail differs")
    actual = native_records(image, placed, size)
    require(actual == expected, "Native relocation sites, classes or widths differ")
    return calls, len(expected)


def compare_object(image, symbols, parts, reference, blob, *, tail_targets=()):
    private = []
    sections, _ = read_object(blob, local_publics=private)
    names = object_parts(sections)
    local = local_symbols({}, parts, names, private)
    indices = set()
    externals = read_externals(blob, local_indices=indices)
    raw, = (s["data"] for s in sections if s and s["name"] == "_TEXT")
    fixups = [f for f in read_fixups(blob) if names.get(f.segment) == "_TEXT"]
    return compare_operands(image, symbols, parts, reference, raw, fixups, externals, names,
                            local_indices=indices, private=local, tail_targets=tail_targets)
