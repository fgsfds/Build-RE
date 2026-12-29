"""Serialize the restored Watcom v3 demand catalog without reference images.

Schemas follow the Open Watcom Debugger Developers Guide and wdbginfo.h.
The catalog stores locals, types and source-line fields, including typed
location expressions. Record lengths and demand links are generated.
"""
from hashlib import sha256
import json
from pathlib import Path
from struct import error as StructError, pack

CATALOG = Path(__file__).resolve().parent / "inputs" / "debug-demand.json"
EXPECTED = {
    "powerslave-us-retail": (48342, "f54226e815fd4ecaba4f41ddccf991ff3aea5db64cce983139eadb59dc494374"),
    "exhumed-eu-retail": (48342, "5ceb726b4a5a4031602565e4928e94f290cd631f30ea469d38a5fc195f7a487f"),
    "powerslave-1996-09-24-modified": (48342, "002c4514fc490da8e098edcd44e0becb75f75b21c710f7556c852913acaf14e7"),
}

LOCAL = {
    0x11: ('local_variable', 'location:l type_index:x name:n'),
    0x12: ('module_variable_386', 'offset:I selector:H type_index:x name:n'),
    0x24: ('near_routine_386', 'start_offset:I code_size:I parent_block:H '
           'prolog_size:B epilog_size:B return_address_offset:i type_index:x '
           'return_value:l register_parameters:L name:n'),
    0x32: ('set_base_386', 'offset:I selector:H'),
}
TYPE = {
    0x10: ('scalar', 'scalar_type:B name:n'),
    0x11: ('scope', 'name:n'),
    0x12: ('type_name', 'scope_index:x type_index:x name:n'),
    0x20: ('byte_indexed_array', 'upper_bound:B base_type_index:x'),
    0x46: ('near_pointer_386', 'base_type_index:x optional_base_location:?'),
    0x47: ('far_pointer_386', 'base_type_index:x'),
    0x60: ('structure', 'field_count:H optional_byte_size:!'),
    0x61: ('structure_field_byte', 'byte_offset:B type_index:x name:n'),
    0x72: ('near_procedure_386', 'return_type_index:x parameter_types:X'),
}
LOCATION = {
    0x00: ('no_location', ''),
    0x10: ('bp_offset_byte', 'offset:b'),
    0x11: ('bp_offset_word', 'offset:h'),
    0x12: ('bp_offset_dword', 'offset:i'),
    0x20: ('address_constant_286', 'offset:H selector:H'),
    0x21: ('address_constant_386', 'offset:I selector:H'),
    0x22: ('constant_byte', 'value:b'),
    0x23: ('constant_word', 'value:h'),
    0x24: ('constant_dword', 'value:i'),
    0x50: ('caller_near_return_area', 'register:B'),
    0x51: ('caller_far_return_area', 'register:B segment_register:B'),
    0x52: ('callee_near_return_area', 'register:B'),
    0x53: ('callee_far_return_area', 'register:B segment_register:B'),
    0x60: ('indirect_word', ''),
    0x61: ('indirect_dword', ''),
    0x62: ('indirect_address_286', ''),
    0x63: ('indirect_address_386', ''),
    0x64: ('zero_extend_byte', ''),
    0x65: ('zero_extend_word', ''),
    0x66: ('make_far_pointer', ''),
    0x67: ('pop', ''),
    0x68: ('exchange', 'stack_index:B'),
    0x69: ('add', ''),
    0x6A: ('duplicate', ''),
    0x6B: ('no_operation', ''),
}


def exact_keys(value, expected):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError("Unexpected demand record fields")


def integer_bytes(kind, value):
    if type(value) is not int:
        raise ValueError("Demand integer field requires an integer")
    try:
        return pack("<" + kind, value)
    except (StructError, OverflowError) as error:
        raise ValueError("Demand integer field out of range") from error


def field_bytes(kind, value):
    if kind == "n":
        if not isinstance(value, str) or any(not 0x20 <= ord(c) < 0x7f for c in value):
            raise ValueError("Demand name must be printable ASCII")
        return value.encode("ascii")
    if kind == "x":
        if type(value) is not int or not 0 <= value <= 0x7fff:
            raise ValueError("OMF index out of range")
        return integer_bytes("B", value) if value < 0x80 else pack(">H", 0x8000 | value)
    if kind in ("L", "X"):
        if not isinstance(value, list):
            raise ValueError("Demand sequence must be a list")
        return integer_bytes("B", len(value)) + b"".join(field_bytes(kind.lower(), item) for item in value)
    if kind in ("?", "!"):
        return b"" if value is None else field_bytes({"?": "l", "!": "I"}[kind], value)
    if kind == "l":
        exact_keys(value, ("form", "operations"))
        operations = value["operations"]
        if not isinstance(operations, list) or not operations:
            raise ValueError("Location expression needs operations")
        encoded = b"".join(operation_bytes(op) for op in operations)
        if value["form"] == "list":
            if len(encoded) > 126:
                raise ValueError("Location expression is too long")
            return integer_bytes("B", 0x81 + len(encoded)) + encoded
        if value["form"] != "single" or len(operations) != 1:
            raise ValueError("Invalid single location expression")
        return encoded
    return integer_bytes(kind, value)


def operation_bytes(operation):
    if not isinstance(operation, dict):
        raise ValueError("Invalid location operation")
    if operation.get("kind") == "register":
        exact_keys(operation, ("kind", "register"))
        register = operation["register"]
        if type(register) is not int or not 0 <= register < 16:
            raise ValueError("Compact register out of range")
        return integer_bytes("B", 0x40 | register)
    if operation.get("kind") == "register_tuple":
        exact_keys(operation, ("kind", "registers"))
        registers = operation["registers"]
        if not isinstance(registers, list) or not 1 <= len(registers) <= 16 or any(
                type(reg) is not int or not 0 <= reg <= 37 for reg in registers):
            raise ValueError("Register tuple out of range")
        return integer_bytes("B", 0x30 | (len(registers) - 1)) + b"".join(
            integer_bytes("B", reg) for reg in registers)
    return record_bytes(LOCATION, operation)


def record_bytes(table, record):
    if not isinstance(record, dict):
        raise ValueError("Invalid demand record")
    match = next(((opcode, layout) for opcode, (name, layout) in table.items()
                  if name == record.get("kind")), None)
    if match is None:
        raise ValueError("Unknown demand record kind")
    opcode, layout = match
    fields = [word.split(":") for word in layout.split()]
    exact_keys(record, ["kind", *(name for name, _ in fields)])
    return integer_bytes("B", opcode) + b"".join(field_bytes(kind, record[name]) for name, kind in fields)


def address_value(value, adjustments):
    if isinstance(value, dict):
        exact_keys(value, ("base", "adjustment"))
        if value["adjustment"] not in adjustments or type(value["base"]) is not int:
            raise ValueError("Invalid local address binding")
        value = value["base"] + adjustments[value["adjustment"]]
    integer_bytes("I", value)
    return value


def encode_block(block, adjustments):
    exact_keys(block, ("class", "module", "module_name", "records"))
    integer_bytes("H", block["module"])
    field_bytes("n", block["module_name"])
    if not isinstance(block["records"], list) or not block["records"]:
        raise ValueError("Demand block must contain records")
    if block["class"] == "lines":
        chunks = []
        for segment in block["records"]:
            exact_keys(segment, ("address_range_offset", "entries"))
            entries = segment["entries"]
            if not isinstance(entries, list):
                raise ValueError("Line entries must be a list")
            chunks.append(integer_bytes("I", segment["address_range_offset"]) + integer_bytes("H", len(entries)))
            for entry in entries:
                exact_keys(entry, ("source_line", "code_offset"))
                if type(entry["source_line"]) is not int or not 0 <= entry["source_line"] < 0x8000:
                    raise ValueError("Unsupported source-file cue or line number")
                chunks.append(integer_bytes("H", entry["source_line"]) + integer_bytes("I", entry["code_offset"]))
        return b"".join(chunks)
    if block["class"] not in ("locals", "types"):
        raise ValueError("Unknown demand class")
    table = LOCAL if block["class"] == "locals" else TYPE
    chunks = []
    for record in block["records"]:
        if not isinstance(record, dict):
            raise ValueError("Invalid demand record")
        if block["class"] == "locals" and record.get("kind") in ("set_base_386", "module_variable_386"):
            record = dict(record, offset=address_value(record["offset"], adjustments))
            if record["selector"] not in (1, 2, 3):
                raise ValueError("Invalid local address selector")
        encoded = record_bytes(table, record)
        chunks.append(integer_bytes("B", len(encoded) + 1) + encoded)
    return b"".join(chunks)


def address_ranges(segments):
    at = 0
    for base, selector, _, ranges in segments:
        at += 8
        for size, module in ranges:
            yield at, (module, selector, base, size)
            at += 6
            base += size


def validate_ownership(blocks, metadata):
    ranges = dict(address_ranges(metadata.segments))
    expected = {(module, kind): (fields[1 + 2 * index], fields[2 + 2 * index])
                for module, (fields, _) in enumerate(metadata.modules)
                for index, kind in enumerate(("locals", "types", "lines")) if fields[2 + 2 * index]}
    seen = set()
    for index, block in enumerate(blocks):
        module, kind = block["module"], block["class"]
        key = module, kind
        if key in seen or expected.get(key) != (18 + 4 * index, 1):
            raise ValueError("Demand block link/owner differs from module descriptor")
        seen.add(key)
        if metadata.modules[module][1].decode("ascii") != block["module_name"]:
            raise ValueError("Demand module name mismatch")
        if kind == "lines":
            for segment in block["records"]:
                owner = ranges.get(segment["address_range_offset"])
                if owner is None or owner[0] != module or any(
                        entry["code_offset"] > owner[3] for entry in segment["entries"]):
                    raise ValueError("Line entry outside its owning address range")
    if seen != set(expected):
        raise ValueError("Missing demand block")


def build_demand(blocks, adjustments, metadata=None):
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("Missing demand blocks")
    encoded = [encode_block(block, adjustments) for block in blocks]
    if metadata is not None:
        validate_ownership(blocks, metadata)
    offset = 18 + 4 * (len(encoded) + 1)
    links = []
    for block in encoded:
        links.append(integer_bytes("I", offset))
        offset += len(block)
    links.append(integer_bytes("I", offset))
    return b"".join(links + encoded)


def restored_demand(release, metadata=None, catalog=None):
    if release not in EXPECTED:
        raise ValueError("Unknown demand release")
    if catalog is None:
        catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    exact_keys(catalog, ("format_version", "address_adjustments", "blocks"))
    if catalog["format_version"] != 1 or set(catalog["address_adjustments"]) != set(EXPECTED):
        raise ValueError("Invalid demand catalog version/releases")
    adjustments = catalog["address_adjustments"][release]
    exact_keys(adjustments, ("code", "globals", "profile"))
    if any(type(value) is not int for value in adjustments.values()):
        raise ValueError("Invalid demand address adjustment")
    encoded = build_demand(catalog["blocks"], adjustments, metadata)
    if (len(encoded), sha256(encoded).hexdigest()) != EXPECTED[release]:
        raise ValueError("Restored demand records failed pinned verification")
    return encoded
