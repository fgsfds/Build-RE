"""Validate source-defined spans and MZ load-segment relocations in the DOS stub."""
from hashlib import sha256
import json
from pathlib import Path
from struct import pack, unpack_from
from dos_dgroup_data import dgroup_data

CATALOG = Path(__file__).resolve().parent / "inputs" / "stub-spans.json"
STUB_SIZE, LOAD_BASE, LOAD_SIZE = 10832, 96, 10734
HEADER_SHA256 = "cd44e1b6cefa494f694a616a4c86c1f4f4676b1cb468f4fd990f55f6fb3e4abf"
STUB_DATA = {
    "watcom_copyright": ("WATCOM C Run-Time system code is provided on an \"as is\" basis and is "
                          "(c) Copyright by WATCOM International Corp. 1988-1993. All rights reserved.").encode("ascii"),
    "null_assignment_message": b"\r\n*** NULL assignment detected\r\n\0",
    "not_enough_memory_message": b"Not enough memory\r\n\0",
    "console_device_name": b"con\0",
    "begtext_pointer": pack("<H", 3),
    "stack_overflow_message": b"Stack Overflow!\r\n\0",
    "exec_error_messages": (b"Bad format on exec\r\n$Bad environment on exec\r\n$"
                            b"Not enough memory on exec\r\n$"),
    "exec_transfer_record": pack("<4H", 0, 0, 0, 0),  # SS, SP, CS, IP.
}


def verify_stub_data(span, code=None):
    named_data = STUB_DATA | dgroup_data(span)
    ranges = span["data_ranges"]
    if not isinstance(ranges, list):
        raise ValueError("Invalid DOS stub data ranges")
    end, total = 0, 0
    for row in ranges:
        if not isinstance(row, dict):
            raise ValueError("Unknown DOS stub data field")
        alignment = row.get("kind") == "zero_alignment"
        allowed = {"offset", "size", "kind"} | ({"boundary"} if alignment else set())
        if set(row) != allowed or (not alignment and row["kind"] not in named_data):
            raise ValueError("Unknown DOS stub data field")
        offset, size = row["offset"], row["size"]
        if alignment:
            boundary = row["boundary"]
            if boundary not in (2, 4, 16) or size != (-(span["load_offset"] + offset)) % boundary:
                raise ValueError("DOS alignment must minimally reach its declared boundary")
            expected = bytes(size)
        else:
            expected = named_data[row["kind"]]
        if (type(offset) is not int or type(size) is not int or not end <= offset < offset + size <= span["size"] or
                size != len(expected) or (code is not None and code[offset:offset + size] != expected)):
            raise ValueError("DOS stub data differs from its named fields")
        if any(site < offset + size and site + 2 > offset for site, _, _ in span["mz_relocations"]):
            raise ValueError("MZ relocation overlaps immutable DOS startup data")
        end, total = offset + size, total + size
    if total + span["instruction_bytes"] != span["size"]:
        raise ValueError("DOS instruction and data accounting differs from source extent")


def stub_source_spans():
    spans = json.loads(CATALOG.read_text(encoding="ascii"))
    if not isinstance(spans, list) or not spans:
        raise ValueError("DOS stub source catalog must be a nonempty list")
    end = 0
    for span in spans:
        if not isinstance(span, dict) or set(span) != {"source", "load_offset", "size", "sha256", "bindings", "mz_relocations", "instruction_bytes", "data_ranges"}:
            raise ValueError("Invalid DOS stub source fields")
        start, size, instructions = span["load_offset"], span["size"], span["instruction_bytes"]
        if (type(start) is not int or type(size) is not int or not end <= start < start + size <= LOAD_SIZE or
                type(instructions) is not int or not 0 <= instructions <= size or span["bindings"].get("CODE_ORG") != start):
            raise ValueError("Overlapping or invalid DOS stub source extent")
        end = start + size
        rows = span["mz_relocations"]
        if not isinstance(rows, list) or rows != sorted(rows):
            raise ValueError("Invalid DOS stub relocation list")
        sites = set()
        for row in rows:
            if (not isinstance(row, list) or len(row) != 3 or any(type(value) is not int for value in row) or
                    not 0 <= row[0] <= size - 2 or not 0 <= row[1] <= 65535 or not 0 <= row[2] <= 65535 or row[0] in sites):
                raise ValueError("Invalid DOS stub relocation descriptor")
            sites.add(row[0])
        verify_stub_data(span)
    return spans


def verify_stub_code(code, span):
    if (len(code), sha256(code).hexdigest()) != (span["size"], span["sha256"]):
        raise ValueError("DOS stub assembly failed independent span pin")
    verify_stub_data(span, code)
    for site, _, initializer in span["mz_relocations"]:
        if int.from_bytes(code[site:site + 2], "little") != initializer:
            raise ValueError("DOS stub segment initializer differs from descriptor")


def restored_mz_header(spans):
    """Serialize named MZ fields and the linked source relocation sites.

    The original six records are in descending load-site order. This emits
    metadata only; it does not write or relocate any instruction operand.
    """
    records = []
    for span in spans:
        for relative, segment, _ in span["mz_relocations"]:
            site = span["load_offset"] + relative
            offset = site - 16 * segment
            if not 0 <= offset <= 65535:
                raise ValueError("MZ source offset does not fit its segment")
            records.append((site, offset, segment))
    if len(records) != 6 or len({site for site, _, _ in records}) != 6:
        raise ValueError("Expected all six source-defined MZ relocations")
    relocations = b"".join(pack("<HH", offset, segment) for _, offset, segment in sorted(records, reverse=True))
    file_size = LOAD_BASE + LOAD_SIZE
    pages, last = (file_size + 511) // 512, file_size % 512
    fields = dict(signature=0x5a4d, last_page_bytes=last, page_count=pages,
                  relocation_count=len(records), header_paragraphs=LOAD_BASE // 16,
                  minimum_extra_paragraphs=0x87, maximum_extra_paragraphs=0xffff,
                  initial_ss=0x2a5, initial_sp=0x800, checksum=0,
                  entry_ip=0x30e, entry_cs=0, relocation_table_offset=0x40, overlay=0)
    header = (pack("<14H", *fields.values()) +
              bytes(32) + pack("<I", STUB_SIZE) + relocations + bytes(8))
    if len(header) != LOAD_BASE or sha256(header).hexdigest() != HEADER_SHA256:
        raise ValueError("Generated MZ header failed independent metadata pin")
    return header


def stub_source_bytes(spans):
    return LOAD_BASE + sum(span["size"] for span in spans) + len(restored_le_padding())


def restored_le_padding():
    """Zero-fill the gap from the DOS file end to the next 16-byte boundary."""
    dos_end = LOAD_BASE + LOAD_SIZE
    padding = bytes((-dos_end) % 16)
    if dos_end + len(padding) != STUB_SIZE:
        raise ValueError("DOS-to-LE alignment disagrees with the LE header position")
    return padding


def verify_stub_relocations(stub, spans):
    if len(stub) != STUB_SIZE or stub[:2] != b"MZ":
        raise ValueError("Unexpected DOS stub size or signature")
    count, paragraphs = unpack_from("<HH", stub, 6)
    table = unpack_from("<H", stub, 24)[0]
    if paragraphs * 16 != LOAD_BASE or table < 28 or table + 4 * count > LOAD_BASE:
        raise ValueError("Unexpected MZ header or relocation table")
    actual = []
    for index in range(count):
        offset, segment = unpack_from("<HH", stub, table + 4 * index)
        site = segment * 16 + offset
        if not 0 <= site <= LOAD_SIZE - 2:
            raise ValueError("MZ relocation lies outside stored load image")
        initializer = unpack_from("<H", stub, LOAD_BASE + site)[0]
        actual.append((site, segment, initializer))
    for span in spans:
        start, stop = span["load_offset"], span["load_offset"] + span["size"]
        rows = []
        for site, segment, initializer in actual:
            if site < stop and site + 2 > start:
                if not start <= site <= stop - 2:
                    raise ValueError("MZ relocation crosses a DOS source boundary")
                rows.append([site - start, segment, initializer])
        if sorted(rows) != span["mz_relocations"]:
            raise ValueError("DOS stub source MZ relocation sites differ")
