"""Relocate verified game units for isolated x86 checks on synthetic inputs."""
import struct

from c_restoration import bind_payload, select_section
from link_omf import link_section
from omf_sections import read_object
from restore import omf_original


def require(ok, label):
    if not ok:
        raise ValueError(label)


def link(cpu, rows, target, sections, objects, build, manifest):
    symbols = {}

    def symbol(name, address):
        require(symbols.setdefault(name, address) == address, 'Conflicting symbol ' + name)

    for row in rows:
        placement = row['targets'][target]
        original = None
        if 'omf' in placement:
            section, original = omf_original(placement, manifest, target)
            code, sites = link_section(section, original, objects)
            expected = [[addr - section['address'], *site] for addr, site in sorted(sites.items())]
        else:
            section = select_section(placement, sections)
            expected = section['relocations']
        data, records = bind_payload(row, placement, section, objects, build, original)
        if original is not None:
            require(data == code, 'Unexpected historical helper ' + row['name'])
        require([list(r) for r in records] == expected, 'Unexpected ordered bindings for ' + row['name'])
        image = bytearray(data)
        for site, kind, _, obj, offset in records:
            require(kind == 7, 'Unexpected loader operand')
            struct.pack_into('<I', image, site, objects[obj - 1][1] + offset)
        cpu.mem_write(section['address'], bytes(image))
        for name, (obj, offset) in placement['bindings'].items():
            symbol(name, objects[obj - 1][1] + offset)
        _, publics = read_object((build / (row['name'] + '.obj')).read_bytes())
        for segment, offset, name in publics:
            if segment == placement['section']:
                symbol(name, section['address'] + offset)
    return symbols
