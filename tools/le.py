"""Re-encode the three archived DOS Linear Executable loaders."""
from dataclasses import dataclass
from struct import iter_unpack, pack, pack_into, unpack_from

PAGE = 4096
HEADER_SIZE = 0xC4


@dataclass(frozen=True)
class Image:
    entry: int
    last_page: int
    objects: tuple
    name: bytes
    payload_offset: int
    payload: bytes
    debug: bytes
    fixup_pages: tuple

    def object_offset(self, selector):
        return (self.objects[selector - 1][3] - 1) * PAGE


def read_image(blob, stub, *, object_count=3):
    if blob[:len(stub)] != stub or unpack_from("<I", blob, 60)[0] != len(stub):
        raise ValueError("Unexpected DOS stub")
    le = len(stub)

    def field(offset):
        return unpack_from("<I", blob, le + offset)[0]

    if object_count not in (2, 3) or (field(0), field(0x44), field(0x28)) != (0x454C, object_count, PAGE):
        raise ValueError(f"Expected {object_count} LE objects with 4 KiB pages")
    page_count = field(0x14)
    object_at = le + field(0x40)
    objects = tuple(iter_unpack("<6I", blob[object_at:object_at + 24 * object_count]))
    names_at = le + field(0x58)
    name = blob[names_at + 1:names_at + 1 + blob[names_at]]
    payload_at = field(0x80)
    payload_end = payload_at + (page_count - 1) * PAGE + field(0x2C)
    payload = blob[payload_at:payload_end]
    fixup_offsets = le + field(0x68)
    records_at = le + field(0x6C)
    pages = []
    for index in range(page_count):
        start, end = unpack_from("<II", blob, fixup_offsets + 4 * index)
        cursor = records_at + start
        limit = records_at + end
        if not records_at <= cursor <= limit <= le + field(0x70):
            raise ValueError("Invalid LE fixup page")
        records = []
        while cursor < limit:
            kind, flags, source, obj = unpack_from("<BBhB", blob, cursor)
            width = target_width(kind, flags, source, obj)
            if obj > object_count:
                raise ValueError("LE fixup references a missing object")
            site = index * PAGE + source
            if site < 0 or site >= len(payload):
                raise ValueError("Fixup operand lies outside the stored pages")
            if width:
                expected = int.from_bytes(blob[cursor + 5:cursor + 5 + width], "little")
                if target_operand(payload, site) != expected:
                    raise ValueError(f"Fixup and stored operand disagree at {site:#x}")
            records.append((kind, flags, source, obj))
            cursor += 5 + width
        if cursor != limit:
            raise ValueError("Fixup crosses a record page boundary")
        pages.append(tuple(records))
    return Image(field(0x1C), field(0x2C), objects, name, payload_at,
                 payload, blob[payload_end:], tuple(pages))


def target_width(kind, flags, source, obj):
    if not -3 <= source < PAGE or not 1 <= obj <= 3:
        raise ValueError("Invalid LE fixup source or object")
    if kind == 2 and flags == 0:  # Selector-only relocation.
        return 0
    if kind == 7 and flags in (0, 16):
        return 4 if flags else 2
    raise ValueError(f"Unsupported LE fixup {kind:#x}/{flags:#x}")


def target_operand(payload, site):
    # int.from_bytes supplies the implicit high zero in a short final page.
    return int.from_bytes(payload[site:site + 4], "little")


def encode_loader(stub, image, payload):
    """Use the generated payload for fixup targets, preserving declared order."""
    return encode_loader_targets(stub, image, lambda site: target_operand(payload, site))


def encode_loader_targets(stub, image, operand_at):
    """Serialize named layout fields and an offset-target reader, never code bytes.

    Metadata-only verification supplies declared targets directly. Production
    supplies a reader over assembled payload operands through encode_loader.
    """
    offsets = bytearray(4)
    records = bytearray()
    for index, page in enumerate(image.fixup_pages):
        for kind, flags, source, obj in page:
            width = target_width(kind, flags, source, obj)
            records.extend(pack("<BBhB", kind, flags, source, obj))
            if width:
                operand = operand_at(index * PAGE + source)
                records.extend(operand.to_bytes(width, "little"))
        offsets.extend(pack("<I", len(records)))

    objects = b"".join(pack("<6I", *obj) for obj in image.objects)
    count = sum(obj[4] for obj in image.objects)
    if count != len(image.fixup_pages):
        raise ValueError("Object pages and relocation pages disagree")
    page_map = b"".join(pack(">I", number << 8) for number in range(1, count + 1))
    names = bytes([len(image.name)]) + image.name + bytes(4)
    names_at = HEADER_SIZE + len(objects) + len(page_map)
    offsets_at = names_at + len(names)
    records_at = offsets_at + len(offsets)
    imports_at = records_at + len(records)
    end = imports_at + 1
    data_at = (len(stub) + end + 511) // 512 * 512
    if data_at != image.payload_offset:
        raise ValueError("Generated payload offset changed")

    header = bytearray(HEADER_SIZE)
    fields = {
        0x00: 0x454C, 0x08: 0x10002, 0x10: 0x200, 0x14: count,
        0x18: 1, 0x1C: image.entry, 0x20: 3, 0x24: image.objects[2][0],
        0x28: PAGE, 0x2C: image.last_page, 0x30: end - offsets_at,
        0x38: end - HEADER_SIZE, 0x40: HEADER_SIZE, 0x44: len(image.objects),
        0x48: HEADER_SIZE + len(objects), 0x50: names_at, 0x58: names_at,
        0x5C: offsets_at - 1, 0x68: offsets_at, 0x6C: records_at,
        0x70: imports_at, 0x78: imports_at, 0x80: data_at, 0x94: 3,
    }
    for offset, value in fields.items():
        pack_into("<I", header, offset, value)
    return b"".join((stub, header, objects, page_map, names, offsets, records,
                     bytes(data_at - len(stub) - imports_at)))
