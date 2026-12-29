"""Link source and pinned Build OMF sections against the RDH symbol layout."""
import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from omf_fixups import read_externals, read_fixups
from omf_sections import read_object
from rdh import Image, OBJECTS, ROOT


@dataclass(frozen=True)
class Module:
    name: str
    sha256: str
    object_number: int
    base: int
    size: int
    data_sections: tuple = ()
    assembly_source: str | None = None


MODULES = (
    Module("CACHE1D", "8a0c46b724c4e1333c33108cab3c50e94d9538be3e01af0857616766743506c0",
           1, 0x307FF, 5754, ((2, 0x3AA4, 404), (4, 0x9E44, 553))),
    Module("ENGINE", "1465155528825ebc831a824bd9e206a43213b3ffbd4b6b1bcbee2d6a109557c8",
           1, 0x31E79, 127326, ((2, 0x3C38, 380), (4, 0xA070, 485))),
    Module("A", "5b790e4fa43991ab33766170137dda140b0e89467e43886f7c91ef715c96091e",
           4, 0x300000, 6995, assembly_source="enginera/raster.asm"),
)


def qualify_raster(original, candidate, *, wasm=False):
    """Check the complete writable segment, including C-overlaid entry points."""
    if wasm and candidate != original:
        raise ValueError("WASM rasterizer differs from the complete A.OBJ")
    expected, entries = read_object(original)
    sections, publics = read_object(candidate)
    if (len(sections) != 2 or sections[1]["name"] != "CODE"
            or sections[1]["cls"] != "DATA"
            or sections[1]["attributes"] != expected[1]["attributes"]):
        raise ValueError("Unexpected rasterizer segment layout")
    if sections[1]["data"] != expected[1]["data"]:
        raise ValueError("Rasterizer instructions or alignment differ")
    if publics != entries:
        raise ValueError("Rasterizer public entries differ")
    if read_externals(candidate) != read_externals(original):
        raise ValueError("Rasterizer external declarations differ")
    # Compare the complete ordered fixups, including frames, target methods
    # and displacements. Identical linked values alone can hide an alias.
    if read_fixups(candidate) != read_fixups(original):
        raise ValueError("Rasterizer OMF fixups differ")
    return read_section(candidate, 1)


def assemble_raster(nasm, source, original):
    with tempfile.TemporaryDirectory(prefix="deer-raster-") as tmp:
        path = Path(tmp) / "raster.obj"
        subprocess.run([str(nasm), "-f", "obj", "-Ox", "-Werror",
                        "-o", str(path), str(source)], check=True, timeout=30)
        return qualify_raster(original, path.read_bytes())


def module_coverage(module, replacements):
    """Return disjoint counts for registered spans and the source ASM remainder."""
    end = module.base + module.size
    cursor, registered = module.base, 0
    for start, size in sorted((address, size) for _, address, size, _ in replacements
                              if address < end and address + size > module.base):
        if start < cursor or size <= 0 or start + size > end:
            raise ValueError(f"Invalid coverage interval in {module.name}")
        cursor = start + size
        registered += size
    assembly = module.size - registered if module.assembly_source else 0
    return registered, assembly


def comparable_records(blob):
    """Ignore only the build directory, dependency timestamps and DOS name case."""
    records = []
    cursor = 0
    while cursor < len(blob):
        if cursor + 3 > len(blob):
            raise ValueError("Truncated Build OMF record header")
        kind, size = struct.unpack_from("<BH", blob, cursor)
        record = blob[cursor:cursor + 3 + size]
        if not size or len(record) != size + 3 or sum(record) & 255:
            raise ValueError(f"Invalid Build OMF record at {cursor:#x}")
        body = record[3:-1]
        # THEADR has only the source name. Watcom's class E9 dependency
        # records also carry a four-byte timestamp. Keep the end marker.
        if kind == 0x80 or (kind == 0x88 and body.startswith(b"\x80\xe9") and len(body) > 2):
            start = 0 if kind == 0x80 else 6
            if len(body) <= start or not body[start] or len(body) != start + 1 + body[start]:
                raise ValueError("Malformed Build source or dependency name")
            name = body[start + 1:].replace(b"/", b"\\").rsplit(b"\\", 1)[-1].lower()
            body = (body[:2] if start else b"", name)
        records.append((kind, body))
        cursor += len(record)
    return records


def qualify_compilation(original, compiled, name):
    """Require the same records, including every byte of every FIXUPP."""
    expected = comparable_records(original)
    actual = comparable_records(compiled)
    if len(expected) != len(actual):
        raise ValueError(f"OMF record count differs in {name}")
    for index, (before, after) in enumerate(zip(expected, actual)):
        if before != after:
            raise ValueError(f"OMF record {index} ({before[0]:#x}) differs in {name}")
    return compiled


def read_module(directory, module, *, nasm=None, compiled=None):
    path = directory / f"{module.name}.OBJ"
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != module.sha256:
        raise ValueError(f"Unexpected upstream object: {path}")
    if compiled is not None:
        if module.assembly_source:
            return qualify_raster(blob, compiled, wasm=True)
        blob = qualify_compilation(blob, compiled, module.name)
    if nasm is not None and module.assembly_source:
        # The original module is an independent comparison input only.
        return assemble_raster(nasm, ROOT / "src" / module.assembly_source, blob)
    code, fixups, publics, sections = read_section(blob, 1)
    if len(code) != module.size:
        raise ValueError(f"Unexpected section size: {path}")
    data_indices = {section for section, _, _ in module.data_sections}
    if any(fix.segment in data_indices for fix in read_fixups(blob)):
        raise ValueError(f"Unexpected DATA relocation in {module.name}")
    return code, fixups, publics, sections


def read_section(blob, section):
    sections, publics = read_object(blob)
    code = sections[section]["data"]
    external = read_externals(blob)
    fixups = []
    for fix in read_fixups(blob):
        if fix.segment != section:
            continue
        if fix.location != 9 or fix.width != 4 or fix.target[0] not in (0, 2):
            raise ValueError(f"Unsupported OMF relocation in section {section} at {fix.offset:#x}")
        index = fix.target[1]
        symbol = external[index] if fix.target[0] == 2 else f"@segment:{sections[index]['name']}"
        addend = (struct.unpack_from("<i", code, fix.offset)[0] + fix.displacement)
        fixups.append((fix.offset, fix.relative, symbol, addend))
    return code, fixups, [(offset, symbol) for seg, offset, symbol in publics if seg == section], sections


def compose_sources(code, fixups, units):
    """Collect disjoint compiler OMF bodies and their own symbolic fixups."""
    cursor = 0
    output = bytearray()
    refs = list(fixups)
    for unit in units:
        if not cursor <= unit.start < unit.stop <= len(code):
            raise ValueError(f"Invalid compiler interval in {unit.stem}")
        if any(off < unit.start < off + 4 or off < unit.stop < off + 4
               for off, *_ in refs):
            raise ValueError(f"Split relocation in {unit.stem}")
        if any(not 0 <= off <= len(unit.code) - 4 for off, *_ in unit.fixups):
            raise ValueError(f"Out-of-bounds compiler reference in {unit.stem}")
        refs = [f for f in refs if not unit.start <= f[0] < unit.stop]
        refs.extend((unit.start + off, relative, symbol, addend)
                    for off, relative, symbol, addend in unit.fixups)
        output.extend(code[cursor:unit.start])
        output.extend(unit.code)
        cursor = unit.stop
    output.extend(code[cursor:])
    return output, sorted(refs, key=lambda f: f[0])


def link(directory, module, symbols, *, nasm=None, engine_units=(), source_object=None):
    code, fixups, publics, sections = read_module(directory, module, nasm=nasm,
                                                 compiled=source_object)
    if module.name == "ENGINE" and engine_units:
        original = code
        code, compiled = compose_sources(original, fixups, engine_units)
        baseline = apply_fixups(original, fixups, publics, module.object_number, module.base, symbols)
        expected = apply_fixups(code, compiled, publics, module.object_number, module.base, symbols)
        if code != original or baseline != expected or len(compiled) != len(fixups):
            raise ValueError("Source-built ENGINE bytes or LE relocations differ")
    else:
        expected = apply_fixups(code, fixups, publics, module.object_number, module.base, symbols)
    data = []
    for section, offset, size in module.data_sections:
        payload = sections[section]["data"]
        if len(payload) != size:
            raise ValueError(f"Unexpected DATA size in {module.name}")
        data.append((offset, payload))
    return code, expected, len(fixups), data


def apply_fixups(code, fixups, publics, object_number, base, symbols, *, objects=OBJECTS):
    object_base = objects[object_number - 1].base
    for offset, symbol in publics:
        if symbol in symbols and symbols[symbol] != [object_number, base + offset - object_base]:
            raise ValueError(f"Unexpected binding for {symbol} at {base:#x}")
    expected = {}
    for offset, relative, symbol, addend in fixups:
        target_object, target = symbols[symbol]
        target = (target + addend) & 0xFFFFFFFF
        address = base + offset
        value = target
        if relative and target_object == object_number:
            value = object_base + target - (address + 4)
        else:
            kind = 8 if relative else 7
            expected[address] = (kind, 16 if target > 0xFFFF else 0, target_object, target)
            if relative:
                value = 0
        struct.pack_into("<I", code, offset, value & 0xFFFFFFFF)
    return expected


def verify_span(image, name, address, payload, expected):
    if image is None:
        return
    end = address + len(payload)
    actual = {a: (f.kind, f.flags, f.target_object, f.target_offset)
              for a, f in image.fixups.items() if address <= a < end}
    if actual != expected:
        differing = actual.keys() ^ expected.keys() or {
            a for a, value in actual.items() if value != expected[a]
        }
        raise ValueError(f"{name} LE relocation differs at {min(differing):#x}")
    raw = image.file_offset(address)
    if payload != image.blob[raw:raw + len(payload)]:
        raise ValueError(f"{name} linked bytes differ at {address:#x}")


def split_registered_code(module, code, fixups, replacements):
    """Keep pinned code outside registered replacements, with disjoint LE sites."""
    end = module.base + module.size
    selected = []
    for name, address, size, declared in replacements:
        stop = address + size
        if stop <= module.base or address >= end:
            continue
        if size <= 0 or not module.base <= address < stop <= end:
            raise ValueError(f"Replacement crosses pinned module boundary: {name}")
        expected = {site: value for site, value in fixups.items()
                    if address <= site < stop}
        if expected != declared:
            raise ValueError(f"Replacement LE identities differ from pinned module: {name}")
        if any(site < stop and address < site + 4
               and not address <= site < site + 4 <= stop for site in fixups):
            raise ValueError(f"Replacement splits a pinned relocation operand: {name}")
        selected.append((address, stop, name))
    selected.sort()
    cursor = module.base
    pieces = []
    for address, stop, name in selected:
        if address < cursor:
            raise ValueError(f"Overlapping pinned module replacements: {name}")
        if cursor < address:
            pieces.append((cursor, code[cursor - module.base:address - module.base]))
        cursor = stop
    if cursor < end:
        pieces.append((cursor, code[cursor - module.base:]))
    retained = {site: value for site, value in fixups.items()
                if not any(address <= site < stop for address, stop, _ in selected)}
    return pieces, retained


def complete_c_modules(build_objects):
    """A.OBJ supplies only the gaps between independently rebuilt C routines."""
    return tuple(m for m in MODULES if not m.assembly_source and m.name in (build_objects or {}))


def verify(image, directory, bindings, output, generated_fixups=None, *, collect=None,
           replacements=(), nasm=None, engine_units=(), build_objects=None):
    sources = build_objects or {}
    whole = complete_c_modules(sources)
    if sources and (engine_units or set(sources) - {"A"} != {"ENGINE", "CACHE1D"}
                    or any(not blob for blob in sources.values())):
        raise ValueError("Require both complete C modules without partial overlays")
    if collect is not None and nasm is None and "A" not in sources:
        raise ValueError("Collecting rasterizer bytes requires NASM or a verified WASM object")
    output.mkdir(parents=True, exist_ok=True)
    reports = []
    for module in MODULES:
        code, expected, count, data = link(directory, module, bindings[module.name],
                                           nasm=nasm, engine_units=engine_units,
                                           source_object=sources.get(module.name))
        verify_span(image, module.name, module.base, code, expected)
        # Always validate the registered boundaries and identities. With a
        # complete compiler provider the whole section has just one owner.
        pieces, retained = split_registered_code(module, code, expected, replacements)
        if module in whole:
            pieces, retained = [(module.base, code)], expected
            source = f"build/{module.name.lower()}.c"
        elif module.name in sources:
            source = "build/a.asm"
        else:
            source = module.assembly_source if nasm else None
        if collect is not None:
            for address, payload in pieces:
                collect(address, payload)
        if generated_fixups is not None:
            generated_fixups.update(retained)
        (output / f"{module.name}.bin").write_bytes(code)
        for offset, payload in data:
            address = OBJECTS[2].base + offset
            verify_span(image, module.name, address, payload, {})
            if collect is not None:
                collect(address, payload)
            (output / f"{module.name}-{offset:04x}.bin").write_bytes(payload)
        reports.append({"module": module.name, "object": module.object_number,
                        "address": hex(module.base), "bytes": len(code),
                        "source": source,
                        "omf_fixups": count, "le_fixups": len(expected),
                        "data_bytes": sum(len(payload) for _, payload in data)})
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("enginera", type=Path)
    args = parser.parse_args()
    image = Image(args.original.read_bytes())
    bindings = json.loads((ROOT / "tools/data/enginera-bindings.json").read_text(encoding="utf-8"))
    print(json.dumps(verify(image, args.enginera, bindings, ROOT / "work/enginera"), indent=2))


if __name__ == "__main__":
    main()
