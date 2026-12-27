"""Compare complete OMF data contributions with the release catalogs."""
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


def check_initializers(spans, base, data):
    """Require a contiguous union of complete pinned fields, without fixups."""
    limit = base + len(data)
    fields = (row for row in data_fields(spans)
              if row["offset"] < limit
              and base < row["offset"] + row["size"])
    cursor = base
    for row in sorted(fields, key=lambda f: f["offset"]):
        begin, end = row["offset"], row["offset"] + row["size"]
        if begin != cursor or not begin < end <= limit or row["relocations"]:
            raise ValueError("Initializer fields overlap, leave gaps or contain pointers")
        if sha256(data[begin - base:end - base]).hexdigest() != row["sha256"]:
            raise ValueError(f"Initializer mismatch in {row['source']} at {begin:#x}")
        cursor = end
    if cursor != limit:
        raise ValueError("Incomplete initializer coverage")


def const_alignment(spans, base, size, section):
    """A Watcom CONST block can end before a catalogued linker alignment field."""
    end = base + len(section["data"])
    gap = base + size - end
    if (section["name"] != "CONST" or section["cls"] != "DATA"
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


def check_pointer_field(spans, base, data, fixups, constants, records):
    """Check a whole initializer with pointers into its own verified CONST."""
    fields = [field for field in data_fields(spans)
              if field["offset"] < base + len(data) and base < field["offset"] + field["size"]]
    if len(fields) != 1 or fields[0]["offset"] != base or fields[0]["size"] != len(data):
        raise ValueError("Expected one complete pointer field")
    field = fields[0]
    if records is None or records(base, len(data)) != field["relocations"]:
        raise ValueError("Data relocations differ from the LE loader")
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


def verify_storage(debug, spans, code_start, sections, publics, fixups, *, records=None):
    """Use CODE ownership to disambiguate duplicate basenames and public names."""
    owner = module_at(debug, 1, code_start, 1)
    groups = sorted((base, size) for _, (module, obj, base, size) in address_ranges(debug.segments)
                    if module == owner and obj == 3 and size)
    actual = [(i, s) for i, s in enumerate(sections)
              if s and s["cls"] in ("DATA", "BSS") and s["data"]]
    if not groups or len(groups) != len(actual):
        raise ValueError("Data contribution count differs")
    if any(a + n > b for (a, n), (b, _) in zip(groups, groups[1:])):
        raise ValueError("Overlapping data contributions")
    stored = spans["other_object_stored_sizes"]["3"]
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
        if base + size > extent or (
                len(data) != size and not const_alignment(spans, base, size, section)):
            raise ValueError(f"Data extent differs in {section['name']}")
        if base >= stored:
            if section["cls"] != "BSS" or any(data):
                raise ValueError("Expected zero-filled BSS")
        else:
            if section["cls"] != "DATA" or base + size > stored:
                raise ValueError("Expected initialized data")
            if index in pointers:
                check_pointer_field(spans, base, data, pointers[index], constants, records)
            else:
                check_initializers(spans, base, data)
        for seg, off, name in publics:
            if seg == index:
                if not 0 <= off < len(data):
                    raise ValueError(f"Invalid public offset for {name}")
                locations.append((base + off, name))
    expected = [(address, name.decode("ascii")) for address, obj, module, _, name in debug.globals
                if module == owner and obj == 3]
    if sorted(locations) != sorted(expected):
        raise ValueError("Public data names or offsets differ")
