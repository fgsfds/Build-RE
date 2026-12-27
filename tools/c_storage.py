"""Compare complete OMF data contributions with the release catalogs."""
from dataclasses import replace
from hashlib import sha256
from struct import pack, unpack_from

from c_literals import module_at
from watcom_demand import address_ranges


def data_fields(spans):
    for row in spans["extra_object_sources"]:
        if row["object"] == 3:
            yield row
    # This early source registration stores a payload offset and a separate
    # DGROUP binding. The caller needs its object-relative position.
    if "angle_table.asm" in spans:
        _, size, digest = spans["angle_table.asm"]
        yield dict(source="angle_table.asm", offset=spans["bindings"]["ANG_TABLE"],
                   size=size, sha256=digest, relocations=[])


def check_initializers(spans, base, data, fixups, constants, records):
    """Require contiguous pinned fields, checking pointers relative to each field."""
    limit = base + len(data)
    fields = (row for row in data_fields(spans)
              if row["offset"] < limit
              and base < row["offset"] + row["size"])
    cursor = base
    pending = iter(sorted(fixups, key=lambda f: f.offset))
    fixup = next(pending, None)
    for row in sorted(fields, key=lambda f: f["offset"]):
        begin, end = row["offset"], row["offset"] + row["size"]
        if begin != cursor or not begin < end <= limit:
            raise ValueError("Initializer fields overlap or leave gaps")
        body = data[begin - base:end - base]
        local = []
        while fixup is not None and base + fixup.offset < end:
            local.append(replace(fixup, offset=base + fixup.offset - begin))
            fixup = next(pending, None)
        if records is not None and records(begin, len(body)) != row["relocations"]:
            raise ValueError("Data relocations differ from the LE loader")
        if local or row["relocations"]:
            if records is None or not local or not row["relocations"]:
                raise ValueError("Initializer needs matching OMF and LE relocations")
            check_pointer_field(row, body, local, constants)
        elif sha256(body).hexdigest() != row["sha256"]:
            raise ValueError(f"Initializer mismatch in {row['source']} at {begin:#x}")
        cursor = end
    if cursor != limit or fixup is not None:
        raise ValueError("Incomplete initializer coverage")


def verified_alignment(spans, base, size, section, has_pointers):
    """CONST and pointer tables can end before a pinned linker alignment field."""
    end = base + len(section["data"])
    gap = base + size - end
    names = ("_DATA",) if has_pointers else ("CONST", "CONST2")
    if (section["name"] not in names or section["cls"] != "DATA"
            or not 0 < gap < 4 or (end + gap) % 4):
        return False
    rows = [field for field in data_fields(spans)
            if field["offset"] < end + gap and end < field["offset"] + field["size"]]
    if len(rows) != 1:
        return False
    field = rows[0]
    ranges = field.get("data_ranges", [])
    return (field["offset"] == end and field["size"] == gap and not field["relocations"]
            and field["sha256"] == sha256(bytes(gap)).hexdigest()
            and len(ranges) == 1 and ranges[0].get("kind") == "zero_alignment"
            and ranges[0].get("boundary") == 4 and ranges[0].get("offset") == 0
            and ranges[0].get("size") == gap)


def verify_table(debug, spans, code_start, sections, fixups, records):
    """Bind a private, pointer-free CONST2 by its complete field and module."""
    indices = [i for i, s in enumerate(sections)
               if s and s["name"] == "CONST2" and s["data"]]
    if len(indices) != 1:
        raise ValueError("Expected a single nonempty CONST2")
    index, = indices
    section = sections[index]
    if section["cls"] != "DATA" or any(f.segment == index for f in fixups):
        raise ValueError("Expected fixed CONST2 bytes")
    owner = module_at(debug, 1, code_start, 1)
    data = section["data"]
    digest = sha256(data).hexdigest()
    starts = {f["offset"] for f in data_fields(spans)
              if f["size"] == len(data) and f["sha256"] == digest and not f["relocations"]}
    matches = []
    for _, (module, obj, base, size) in address_ranges(debug.segments):
        if module != owner or obj != 3 or base not in starts:
            continue
        if base + size > spans["other_object_stored_sizes"]["3"]:
            continue
        if size == len(data) or verified_alignment(spans, base, size, section, False):
            matches.append((base, size))
    if len(matches) != 1:
        raise ValueError("Expected one matching CONST2 contribution")
    base, size = matches[0]
    check_initializers(spans, base, data, (), {}, records)
    if records is not None and records(base, size):
        raise ValueError("Unexpected relocation in CONST2")
    return {index: base}


def check_pointer_field(field, data, fixups, constants):
    """Check a whole initializer with pointers into its own verified CONST."""
    # A page crossing has two records for the same four-byte operand.
    expected = {off: (kind, flags, obj, target)
                for off, kind, flags, obj, target, page in field["relocations"]}
    digest = sha256()
    pos = 0
    for fixup in sorted(fixups, key=lambda f: f.offset):
        method, index = fixup.target
        off = fixup.offset
        if (fixup.relative or (fixup.location, fixup.width) != (9, 4)
                or method != 0 or index not in constants or not pos <= off <= len(data) - 4):
            raise ValueError("Invalid CONST pointer fixup")
        start, block = constants[index]
        addend = unpack_from("<i", data, off)[0] + fixup.displacement
        if not 0 <= addend < len(block):
            raise ValueError("Pointer outside CONST")
        address = start + addend
        if expected.pop(off, None) != (7, 16 if address > 0xffff else 0, 3, address):
            raise ValueError("Incorrect initializer pointer")
        digest.update(data[pos:off])
        digest.update(pack("<I", address))
        pos = off + 4
    digest.update(data[pos:])
    if expected or digest.hexdigest() != field["sha256"]:
        raise ValueError("Incomplete or incorrect pointer field")


def verify_storage(debug, spans, code_start, sections, publics, fixups, *,
                   records=None, initialized_only=False):
    """Use CODE ownership to disambiguate duplicate basenames and public names."""
    owner = module_at(debug, 1, code_start, 1)
    stored = spans["other_object_stored_sizes"]["3"]
    groups = sorted((base, size) for _, (module, obj, base, size) in address_ranges(debug.segments)
                    if module == owner and obj == 3 and size
                    and (not initialized_only or base < stored))
    actual = [(i, s) for i, s in enumerate(sections)
              if s and s["cls"] in ("DATA", "BSS") and s["data"]]
    if not groups or len(groups) != len(actual):
        raise ValueError("Data contribution count differs")
    if any(a + n > b for (a, n), (b, _) in zip(groups, groups[1:])):
        raise ValueError("Overlapping data contributions")
    extent = spans["other_object_sizes"]["3"]
    locations = []
    indices = {i for i, _ in actual}
    code = {i for i, s in enumerate(sections) if s and s["cls"] == "CODE"}
    if any(s and s["data"] and i not in indices | code for i, s in enumerate(sections)):
        raise ValueError("Unexpected storage section")
    constants = {i: (base, s["data"]) for (base, _), (i, s) in zip(groups, actual, strict=True)
                 if s["name"] == "CONST" and s["cls"] == "DATA"}
    pointers = {}
    for fixup in fixups:
        if fixup.segment in code:
            continue
        if (records is None or fixup.segment not in indices
                or sections[fixup.segment]["name"] != "_DATA" or sections[fixup.segment]["cls"] != "DATA"):
            raise ValueError("Unexpected data fixup")
        pointers.setdefault(fixup.segment, []).append(fixup)
    if any(i not in indices | code for i, _, _ in publics):
        raise ValueError("Public outside a data contribution")
    for (base, size), (index, section) in zip(groups, actual, strict=True):
        data = section["data"]
        if base + size > extent:
            raise ValueError(f"Data outside DGROUP in {section['name']}")
        if len(data) != size:
            if not verified_alignment(spans, base, size, section, index in pointers):
                raise ValueError(f"Data extent differs in {section['name']}")
            if records is not None and records(base + len(data), size - len(data)):
                raise ValueError("Unexpected relocation in linker alignment")
        if base >= stored:
            if section["cls"] != "BSS" or any(data):
                raise ValueError("Expected zero-filled BSS")
        else:
            if section["cls"] != "DATA" or base + size > stored:
                raise ValueError("Expected initialized data")
            check_initializers(spans, base, data, pointers.get(index, ()), constants, records)
        for seg, off, name in publics:
            if seg == index:
                if not 0 <= off < len(data):
                    raise ValueError(f"Invalid public offset for {name}")
                locations.append((base + off, name))
    expected = [(address, name.decode("ascii")) for address, obj, module, _, name in debug.globals
                if module == owner and obj == 3 and (not initialized_only or address < stored)]
    if sorted(locations) != sorted(expected):
        raise ValueError("Public data names or offsets differ")
    return {index: base for index, (base, _) in constants.items()}
