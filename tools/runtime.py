"""Relink independently supplied Watcom 10.0 DOS library code."""
from collections import defaultdict
import hashlib
import json
from pathlib import PureWindowsPath
from struct import pack_into, unpack_from

from omf_fixups import read_externals, read_fixups
from omf_sections import read_object

CLIB_SHA256 = "8241274ed4fd62f81b1524025cf0207245690241a340ba7388624145518a3eca"


def members(archive):
    """Read OMF library members using the Deer-RE archive layout."""
    kind, length, stop = unpack_from("<BHI", archive)
    page = length + 3
    if kind != 0xF0 or not 7 <= page <= stop <= len(archive):
        raise ValueError("Invalid OMF library header")
    cursor = page
    while cursor < stop and archive[cursor] != 0xF1:
        start = cursor
        if archive[start] not in (0x80, 0x82):
            raise ValueError(f"Invalid OMF member header at {start:#x}")
        name = archive[start + 4:start + 4 + archive[start + 3]].decode("ascii")
        while cursor + 3 <= stop:
            kind, length = unpack_from("<BH", archive, cursor)
            cursor += 3 + length
            if length < 1 or cursor > stop:
                raise ValueError(f"Invalid OMF record in {name}")
            if kind in (0x8A, 0x8B):
                break
        else:
            raise ValueError(f"Missing module end in {name}")
        yield name, archive[start:cursor]
        cursor = (cursor + page - 1) // page * page


def read_clib(path):
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != CLIB_SHA256:
        raise ValueError("Expected Watcom 10.0a DOS CLIB3R.LIB")
    return dict(members(blob))


def link_clib(image, debug, library, manifest, release):
    selected = json.loads(manifest.read_text(encoding="utf-8"))[release]
    module_symbols = {}
    global_symbols = defaultdict(set)
    for address, selector, module, _, name in debug.globals:
        filename = PureWindowsPath(debug.modules[module][1].decode("ascii")).name
        name = name.decode("ascii")
        module_symbols[filename, name] = (selector, address)
        global_symbols[name].add((selector, address))

    for name, code_index in selected:
        blob = library[name]
        sections, publics = read_object(blob)
        placements = defaultdict(set)
        for section, local_address, symbol in publics:
            binding = module_symbols.get((name, symbol))
            if binding is not None:
                selector, address = binding
                placements[section].add((selector, address - local_address))
        placements = {index: next(iter(options)) for index, options in placements.items()
                      if len(options) == 1}
        selector, address = placements[code_index]
        section = sections[code_index]
        if section["cls"] != "CODE":
            raise ValueError(f"{name} section {code_index} is not CODE")
        code = bytearray(section["data"])
        externals = read_externals(blob)
        for fixup in read_fixups(blob):
            if fixup.segment != code_index:
                continue
            method, index = fixup.target
            if fixup.location != 9 or fixup.width != 4 or method not in (0, 2):
                raise ValueError(f"{name}: unsupported OMF fixup at {fixup.offset:#x}")
            if method == 0:
                target_selector, target_address = placements[index]
            else:
                symbol = externals[index]
                own = module_symbols.get((name, symbol))
                target_selector, target_address = own or next_unique(global_symbols[symbol], symbol)
            addend = unpack_from("<i", code, fixup.offset)[0] + fixup.displacement
            value = target_address + addend
            if fixup.relative:
                if target_selector != selector:
                    raise ValueError(f"{name}: relative relocation crosses objects")
                value -= address + fixup.offset + 4
            pack_into("<I", code, fixup.offset, value & 0xFFFFFFFF)
        yield name, image.object_offset(selector) + address, code


def next_unique(bindings, symbol):
    if len(bindings) != 1:
        raise ValueError(f"Expected a unique Watcom binding for {symbol}")
    return next(iter(bindings))
