"""Qualify complete relocatable Watcom runtime sources against EPB's members."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import struct
import subprocess

from link_omf import INPUTS, link_section, omf_key
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object


SOURCES = {
    name: f'src/runtime/{name}.asm' for name in (
        '__stos', 'cmp386', 'set386', 'io386', 'chint386', 'fchop', 'intxa386',
        'inirt386', 'error386', 'amodf386', 'fdfs386', 'ini87386', 'i64ts386',
        'log387', 'modf387', 'gtime386', 'find386', 'dosinite', 'emu387',
    )
}


def code_section(name):
    return 2 if name == 'emu387' else 1


def placement(manifest, target, name):
    rows = [row for row in manifest['targets'][target]
            if manifest['inputs'][row['sha256']]['member'] == name]
    if len(rows) != 1 or rows[0]['section'] != code_section(name) or rows[0]['object'] not in (1, 2):
        raise ValueError(f'Expected one {name} CODE section in {target}')
    return rows[0]


def assemble(nasm, scratch):
    modules = {}
    for name, relative in SOURCES.items():
        source = Path(__file__).resolve().parents[1] / relative
        obj, listing = scratch / (name + '.obj'), scratch / (name + '.lst')
        subprocess.run([nasm, '-Werror', '-f', 'obj', '-o', obj, '-l', listing, source.name],
                       cwd=source.parent, check=True)
        modules[name] = obj.read_bytes(), listing
    return modules


def inspect_module(blob):
    sections, entries, layout = read_object(blob, include_locals=True, with_layout=True)
    # Keep both symbol sets. Changing a public to a local can break native links
    # even when every instruction and resolved operand is identical.
    publics = read_object(blob)[1]
    return (sections, entries, read_externals(blob), read_fixups(blob)), publics, layout


def emulator_identity(inspected):
    """Compare NASM's LEDATA addends with the archive's FIXUPP displacements.

    Adapted from Deer-RE tools/emu387.py. Only the comparison view uses
    canonical addends. The original assembled object goes to the linker.
    """
    (sections, labels, externals, fixups), publics, layout = inspected
    if (len(sections) != 3 or sections[1]['name'] != '_DATA'
            or sections[2]['name'] != '_TEXT'):
        raise ValueError('Unexpected emu387 sections')
    code = bytes(sections[2]['data'])
    spans, fields = [], []
    end = 0
    for fix in fixups:
        if (fix.segment != 2 or fix.location != 9 or fix.width != 4
                or not end <= fix.offset <= len(code) - 4):
            raise ValueError('Invalid emu387 fixup range')
        spans.append(code[end:fix.offset])
        operand, = struct.unpack_from('<i', code, fix.offset)
        fields.append(replace(fix, displacement=fix.displacement + operand))
        end = fix.offset + 4
    spans.append(code[end:])
    return (sections[1], dict(sections[2], data=spans), sorted(labels), sorted(publics),
            externals, fields, layout)


def bind(modules, manifest, target, objects, replacements):
    keys = {}
    for name in SOURCES:
        row = placement(manifest, target, name)
        key = omf_key(row)
        if key in replacements:
            raise ValueError('Duplicate runtime replacement for ' + name)
        digest = row['sha256']
        path = INPUTS / 'omf' / manifest['inputs'][digest]['file']
        reference = path.read_bytes()
        if sha256(reference).hexdigest() != digest:
            raise ValueError('Unexpected OMF input ' + path.name)
        actual = inspect_module(modules[name][0])
        expected = inspect_module(reference)
        if name == 'emu387':
            matches = emulator_identity(actual) == emulator_identity(expected)
        else:
            matches = actual == expected
        if not matches:
            raise ValueError(f'{name} OMF sections, symbols, fixups or layout differ in {target}')
        module, _, _ = actual
        sections = module[0]
        code = row['section']
        storage = [(s['name'], len(s['data'])) for i, s in enumerate(sections)
                   if s and i != code and s['data']]
        # Both zeroed state blocks already belong to the runtime DATA source.
        if (sections[code]['cls'] != 'CODE' or
                storage != {'dosinite': [('_DATA', 73)], 'emu387': [('_DATA', 122)]}.get(name, [])):
            raise ValueError('Unexpected runtime storage in ' + name)
        # Only the freshly assembled member supplies the CODE and LE sites.
        payload, linked = link_section(row, module, objects)
        records = tuple((site - row['address'], *record) for site, record in linked.items())
        replacements[key] = payload, records
        keys[key] = name
    return keys
