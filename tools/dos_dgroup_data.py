"""Validate named 16-bit DOS data fields without a historical executable.

Layout evidence and upstream attribution: docs/DOS-DGROUP.md.
Only the nine proved intervals are described; four stored bytes remain unknown.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

CATALOG = Path(__file__).resolve().parent / "inputs" / "dos-dgroup.json"
PARTS = (("strings", 0x000, 0x1c2), ("pointers", 0x1c4, 0x1ee),
         ("state", 0x1f0, 0x336), ("file_mode", 0x337, 0x339),
         ("heap", 0x33c, 0x36e), ("exec", 0x370, 0x3ce),
         ("errno_bound", 0x1c2, 0x1c4), ("tmpfile", 0x336, 0x337),
         ("stream_head", 0x339, 0x33c))
FILE_KEYS = ("_ptr", "_cnt", "_base", "_flag", "_handle", "_bufsize", "_ungotten")


def field_bytes(row, data_offsets, code_offsets):
    kind, value = row["kind"], row["value"]
    if kind == "ascii_z":
        if "\0" in value:
            raise ValueError("Embedded NUL in DOS DGROUP string")
        return value.encode("ascii") + b"\0"
    if kind == "u16_repeat":
        if (row["symbol"], value) != ("watcom_null_area", {"count": 16, "value": 0x0101}):
            raise ValueError("Unexpected DOS null sentinel")
        return pack("<H", value["value"]) * value["count"]
    if kind == "alignment":
        if value != 0 or row["offset"] % 2 != 1 or row["size"] != 1:
            raise ValueError("Nonminimal DOS DGROUP alignment")
        return b"\0"
    if kind in ("u8", "u16", "near_pointer_null"):
        if kind == "near_pointer_null" and value != 0:
            raise ValueError("Non-null DOS pointer initializer")
        return pack("<B" if kind == "u8" else "<H", value)
    if kind == "far_pointer":
        if value != {"offset": 0, "segment": 0}:
            raise ValueError("Unexpected DOS far pointer initializer")
        return pack("<HH", value["offset"], value["segment"])
    if kind == "near_data_pointer":
        return pack("<H", data_offsets[value])
    if kind == "near_code_pointer":
        return pack("<H", code_offsets[value])
    if kind == "watcom_FILE":
        if set(value) != set(FILE_KEYS) or value["_flag"] not in (0, 1, 2, 3):
            raise ValueError("Unexpected DOS FILE initializer")
        return pack("<HhHHhHH", *(value[name] for name in FILE_KEYS))
    if kind == "i8_dos_to_errno":
        return pack("<b", value["index"])
    if kind == "watcom_priority_record":
        if value["kind"] != "near" or value["segment"] != 0 or value["priority"] not in (1, 32):
            raise ValueError("Unexpected DOS priority record")
        return pack("<BBHH", 0, value["priority"], code_offsets[value["offset"]], 0)
    raise ValueError("Unknown DOS DGROUP field kind")


def dgroup_data(span):
    """Return typed expected fields and enforce the entire named span layout.

    In-span DS pointers are local assembler expressions; out-of-span DS and CS
    pointers are explicit bindings. Neither path patches an assembled operand.
    """
    parts = {f"dos_dgroup_{part}.s": (start, stop) for part, start, stop in PARTS}
    if span["source"] not in parts:
        return {}
    catalog = json.loads(CATALOG.read_text(encoding="ascii"))
    if (catalog["dgroup_load_offset"], catalog["stored_size"], catalog["verified_size"]) != (0x2620, 974, 970):
        raise ValueError("DOS DGROUP extent changed")
    offsets = {row["symbol"]: row["offset"] for row in catalog["fields"]}
    if len(offsets) != len(catalog["fields"]):
        raise ValueError("Duplicate DOS DGROUP field")
    offsets.update(catalog["aliases"])
    encoded, end = {}, 0
    for row in catalog["fields"]:
        name = row["symbol"]
        if not re.fullmatch(r"[a-z][a-z0-9_]+", name):
            raise ValueError("Invalid DOS DGROUP field symbol")
        data = field_bytes(row, offsets, catalog["code_symbols"])
        if (row["offset"] < end or
                (len(data), sha256(data).hexdigest()) != (row["size"], row["sha256"])):
            raise ValueError("DOS DGROUP field failed independent pin")
        encoded[name] = data
        end = row["offset"] + len(data)

    start, stop = parts[span["source"]]
    reference = next(row for row in catalog["verified_spans"] if row["offset"] == start)
    rows = [row for row in catalog["fields"] if start <= row["offset"] < stop]
    bindings, ranges, expected, payload = {"CODE_ORG": 0x2620 + start}, [], {}, bytearray()
    position = start
    for row in rows:
        if row["offset"] != position:
            raise ValueError("Hole in named DOS DGROUP fields")
        position += row["size"]
        kind = "zero_alignment" if row["kind"] == "alignment" else "dgroup_" + row["symbol"]
        field = dict(offset=row["offset"] - start, size=row["size"], kind=kind)
        if kind == "zero_alignment":
            field["boundary"] = 2
        else:
            expected[kind] = encoded[row["symbol"]]
        ranges.append(field)
        payload.extend(encoded[row["symbol"]])
        if row["kind"] == "near_data_pointer" and not start <= offsets[row["value"]] < stop:
            bindings["ds_offset_" + row["value"]] = offsets[row["value"]]
        if row["kind"] in ("near_code_pointer", "watcom_priority_record"):
            target = row["value"] if row["kind"] == "near_code_pointer" else row["value"]["offset"]
            bindings["cs_offset_" + target] = catalog["code_symbols"][target]
    if (position, len(payload), sha256(payload).hexdigest()) != (stop, reference["size"], reference["sha256"]):
        raise ValueError("DOS DGROUP part failed independent pin")
    wanted = dict(source=span["source"], load_offset=0x2620 + start, size=stop - start,
                  sha256=reference["sha256"], bindings=bindings, mz_relocations=[],
                  instruction_bytes=0, data_ranges=ranges)
    if span != wanted:
        raise ValueError("DOS DGROUP span differs from named data layout")
    return expected
