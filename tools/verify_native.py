"""Check the independent WLINK trial against qualified source and original placements."""

from pathlib import Path
import re
from struct import unpack_from

from build_c import REPLACEMENTS, extract_compiled, template_bytes
from build_native import UNITS

# One linked function cannot stand in for several distinct originals.
ALIASES = {"absolute": "absolute_integer", "empty_callback": "runtime_noop",
           "runtime_zero_result": "runtime_zero_result", "buffer_emit_byte": "buffer_emit_byte"}


def trial_code(blob):
    """Accept the trial's single initialized page of executable code, without relocations."""
    if blob[:2] != b"MZ" or len(blob) < 64:
        raise ValueError("Missing native trial MZ header")
    base = unpack_from("<I", blob, 60)[0]
    if blob[base:base+4] != b"LE\0\0" or len(blob) < base + 0xc4:
        raise ValueError("Missing native trial LE header")

    def field(offset):
        return unpack_from("<I", blob, base + offset)[0]

    if (field(0x14), field(0x18), field(0x1c), field(0x28), field(0x44)) != (1, 1, 0, 4096, 3):
        raise ValueError("Unexpected native trial pages or entry")
    at, size = field(0x80), field(0x2c)
    table, pages, fixups = [base + field(i) for i in (0x40, 0x48, 0x68)]
    if (not 0 < size <= 4096 or at + size != len(blob) or not base+0xc4 <= table <= at-72
            or blob[pages:pages+4] != b"\0\0\1\0" or blob[fixups:fixups+8] != bytes(8)
            or field(0x6c) != field(0x68)+8
            or unpack_from("<6I", blob, table) != (size, 0x10000, 0x2045, 1, 1, 0)):
        raise ValueError("Wrong native CODE object, page or fixup layout")
    return blob[at:]


def linked_symbols(text):
    result, names = {}, set()
    for line in text.splitlines():
        heading = re.fullmatch(r"Module: (\w+)\.obj\(.+\)", line)
        public = re.fullmatch(r"0001:([0-9a-fA-F]{8})\*?\s+(\w+)", line)
        if heading:
            name = heading[1]
            if name in result:
                raise ValueError("Duplicate WLINK module")
            result[name] = {}
        elif public:
            if not result or public[2] in names:
                raise ValueError("Unowned or duplicate WLINK public")
            result[name][public[2]] = int(public[1], 16)
            names.add(public[2])
    return result


ASSEMBLY_SPANS = {
    "rtfill": ("fill_pattern", 140, {"fill_pattern": 0, "fill_pattern_dwords": 49}),
    "rtcmp": ("compare_strings_words", 161, {"compare_strings_words": 0}),
    "intslot": ("interrupt_stubs", 768, {"interrupt_stubs": 0, "interrupt_breakpoint": 9}),
}


def wasm_code(blob, module):
    """Require a single complete CODE stream and its public offsets. No OMF fixups."""
    def name(text):
        return bytes([len(text)]) + text.encode("ascii")

    _, size, exports = ASSEMBLY_SPANS[module]
    header = [
        (0x80, name(module + ".asm")),
        (0x96, b"\0\4FLAT\4CODE\5_TEXT\4DATA\5_DATA"),
        (0x99, b"\x69" + size.to_bytes(4, "little") + b"\4\3\1"),
        (0x99, b"\xa9" + bytes(4) + b"\6\5\1"),
        (0x9a, b"\2"),
        (0x90, b"\0\1" + b"".join(name(k) + v.to_bytes(2, "little") + b"\0" for k, v in exports.items())),
    ]
    code = bytearray()
    while len(blob) >= 4:
        n = int.from_bytes(blob[1:3], "little") + 3
        if n < 4 or n > len(blob) or sum(blob[:n]) & 255:
            raise ValueError("Bad WASM record length or checksum")
        tag, body, blob = blob[0], blob[3:n-1], blob[n:]
        if header:
            if (tag, body) != header.pop(0):
                raise ValueError("Unexpected WASM segment or public")
        elif tag == 0xa0 and body[:3] == b"\1" + len(code).to_bytes(2, "little") and len(body) > 3:
            code.extend(body[3:])
        elif tag == 0x8a and body == b"\0" and not blob and len(code) == size:
            return bytes(code)
        elif tag != 0x88:
            raise ValueError("Noncontiguous or relocatable WASM object")
    raise ValueError("Incomplete WASM object")


def check_interrupt_slots(code):
    if len(code) != 768:
        raise ValueError("Unexpected interrupt slot table size")
    for vector in range(256):
        expected = b"\xcc\x90\xc3" if vector == 3 else bytes((0xcd, vector, 0xc3))
        if code[3*vector:3*vector+3] != expected:
            raise ValueError(f"Wrong interrupt slot {vector}")


def verify(directory, compiled):
    code = trial_code((directory / "TRIAL.EXE").read_bytes())
    symbols = linked_symbols((directory / "TRIAL.MAP").read_text(encoding="ascii"))
    modules = {name: stem for _, sources in UNITS.values() for name, stem in sources.items()}
    if (list(symbols) != ["start", *ASSEMBLY_SPANS, *modules] or symbols["start"] != {"trial_start": 0}
            or code[:7] != bytes.fromhex("b8004c0000cd21")):
        raise ValueError("Unexpected set or order of WLINK modules")
    spans, occupied = {}, set()

    def claim(source, start, size):
        addresses = set(range(start, start + size))
        if (source in spans or not 7 <= start <= len(code)-size or occupied.intersection(addresses)):
            raise ValueError(f"Invalid or overlapping WLINK span for {source}")
        occupied.update(addresses)
        spans[source] = code[start:start + size]

    for module, (stem, size, exports) in ASSEMBLY_SPANS.items():
        source = f"src/game/{stem}.asm"
        begin = symbols[module].get(stem)
        if begin is None or symbols[module] != {k: begin+v for k, v in exports.items()}:
            raise ValueError("Displaced WASM public")
        claim(source, begin, size)
        fresh = wasm_code((directory / (module.upper() + ".OBJ")).read_bytes(), module)
        if spans[source] != fresh:
            raise ValueError(f"WLINK changed {source}")
        if module == "intslot":
            check_interrupt_slots(fresh)
    for name, stem in modules.items():
        entries = {s: e for s, e in REPLACEMENTS.items()
                   if e["source"] == f"src/c/{stem}.c" and Path(s).stem == ALIASES.get(stem, Path(s).stem)}
        if not entries:
            raise ValueError(f"Missing source registration {stem}")
        obj = (directory / (name.upper() + ".OBJ")).read_bytes()
        for source, entry in entries.items():
            fresh = extract_compiled(obj, entry)
            if fresh != compiled[source] or any(k in entry for k in ("rel32", "abs32", "mixed32")):
                raise ValueError(f"Unverified native object for {source}")
            claim(source, symbols[name][entry["symbol"]], entry["size"])
            if spans[source] != template_bytes(fresh):
                raise ValueError(f"WLINK changed {source}")
    return spans
