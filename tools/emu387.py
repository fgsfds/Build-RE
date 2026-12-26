"""The Watcom 10.5 EMU387 module contributes both initialized state and CODE."""
from dataclasses import replace
from hashlib import sha256
import struct

from omf_fixups import METAWARE_386, read_externals, read_fixups
from omf_sections import read_object


NAME = "emu387"
STARTUP = "386inite"
SECTIONS = {STARTUP: 7, NAME: 2}
MEMBERS = tuple(SECTIONS)
# Constants and near pointers within _TEXT. The two bytes before the first
# dispatch table are an alignment instruction, outside both adjacent ranges.
TABLES = (
    (0x0000, 10), (0x000a, 172),                         # +0.0, stack and status
    (0x00b8, 48 * 4), (0x0178, 64 * 4), (0x0278, 64 * 4),  # address and opcode
    (0x0f4d, 32), (0x108c, 32), (0x110d, 32),            # secondary dispatch
    (0x1328, 32), (0x1432, 32), (0x154a, 32),
    (0x15d3, 32), (0x17dc, 32), (0x1991, 32),
    (0x239f, 32 * 4), (0x2552, 90),                     # masks and atan
    (0x294e, 30), (0x296c, 40),                         # log
    (0x2bc2, 90), (0x2c1c, 90), (0x2c76, 18),           # sin, cos, term counts
    (0x2ea4, 40),                                       # powers of two
)
DATA_BYTES = sum(size for _, size in TABLES)


def placements(entry):
    rows = entry["sections"]
    if len(rows) != 2 or entry.get("data") or {r["member"] for r in rows} != set(MEMBERS):
        raise ValueError("Expected both EMU387 placements")
    for row in rows:
        name = row["member"]
        tables = [(d["section"], int(d["offset"], 16), d["size"]) for d in row["data"]]
        if (row["section"] != SECTIONS[name] or row.get("object", 1) != 1
                or row["size"] != (12838 if name == NAME else 10)
                or tables != ([(1, 0x14880, 122)] if name == NAME
                              else [(2, 0x14e74, 6), (5, 0x14e9e, 6)])):
            raise ValueError("Unexpected EMU387 code or state layout")
    return rows


def contribution(name, blob):
    """Move an in-place addend into its OMF field, preserving the addressing method."""
    groups = []
    sections, labels = read_object(blob, track_data=True, groups=groups)
    code = SECTIONS[name]
    if (len(sections) != code + 1 or groups != [("DGROUP", tuple(range(1, code)))]
            or sections[code]["name"] != "_TEXT" or sections[code]["cls"] != "CODE"
            or not all(all(s["initialized"]) for s in sections[1:])):
        raise ValueError("Unexpected EMU387 segments or initialization")
    # 386inite uses the older Phar Lap convention. Its 80386 comment
    # fills the role of USE32 on the NASM segment definitions.
    if name == STARTUP and METAWARE_386 in blob:
        for segment in sections[1:]:
            segment["attributes"] |= 1
    fields = []
    ends = {}
    for fix in read_fixups(blob):
        if (fix.segment not in ((2,) if name == NAME else (2, 5, 7))
                or fix.location != 9 or fix.width != 4):
            raise ValueError("Unexpected EMU387 fixup layout")
        data = sections[fix.segment]["data"]
        if not ends.get(fix.segment, 0) <= fix.offset <= len(data) - 4:
            raise ValueError("Overlapping or out-of-range EMU387 fixup")
        # The two startup jumps are relative to the target's frame in
        # 386inite and to the caller's _TEXT in NASM. Both system entries
        # must share the caller's code object in each verified link.
        if name == STARTUP and fix.segment == code and fix.frame == (5, None):
            fix = replace(fix, frame=(0, code))
        # NASM stores local offsets in LEDATA. The archive uses FIXUPP
        # displacements instead. Compare their sum and all other fields.
        operand = struct.unpack_from("<i", data, fix.offset)[0]
        fields.append(replace(fix, displacement=fix.displacement + operand))
        end = ends[fix.segment] = fix.offset + 4
        data[fix.offset:end] = bytes(4)
    # NASM emits PUBDEFs in address order.
    return sections, sorted(labels), read_externals(blob), fields


def qualify(name, original, candidate):
    parts = ("sections", "publics", "externals", "fixups")
    for part, old, new in zip(parts, contribution(name, original),
                              contribution(name, candidate), strict=True):
        if old != new:
            raise ValueError(f"EMU387 {part} differ")
    return candidate


def measure(image, row):
    if row["member"] == STARTUP:
        return {"member": STARTUP, "bytes": row["size"], "data_bytes": 0,
                "compiler": 0, "inline": 0, "assembly": row["size"]}
    address = int(row["address"], 16)
    start = image.file_offset(address)
    tables = b"".join(image.blob[start + o:start + o + n] for o, n in TABLES)
    if sha256(tables).hexdigest() != "94305880743fb4f6fde220b727e3bd36ef821954b57085895846adc8d273a3b7":
        raise ValueError("EMU387 embedded tables differ")
    return {"member": NAME, "bytes": row["size"], "data_bytes": DATA_BYTES,
            "compiler": 0, "inline": 0, "assembly": row["size"] - DATA_BYTES}
