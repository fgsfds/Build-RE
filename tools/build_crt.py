"""Qualify complete relocatable Watcom runtime sources against EPB's members."""
from hashlib import sha256
from pathlib import Path
import subprocess

from link_omf import INPUTS, link_section, omf_key
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object


SOURCES = {
    name: f'src/runtime/{name}.asm' for name in (
        '__stos', 'cmp386', 'set386', 'io386', 'chint386', 'fchop', 'intxa386',
        'inirt386', 'error386', 'amodf386', 'fdfs386', 'ini87386', 'i64ts386',
        'log387', 'modf387',
    )
}


def placement(manifest, target, name):
    rows = [row for row in manifest['targets'][target]
            if manifest['inputs'][row['sha256']]['member'] == name]
    if len(rows) != 1 or rows[0]['section'] != 1 or rows[0]['object'] not in (1, 2):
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
        if actual != inspect_module(reference):
            raise ValueError(f'{name} OMF sections, symbols, fixups or layout differ in {target}')
        module, _, _ = actual
        sections = module[0]
        if sections[1]['cls'] != 'CODE' or any(s['data'] for s in sections[2:]):
            raise ValueError('Expected one nonempty runtime CODE segment in ' + name)
        # Identical typed operands, symbols and unbound bytes allow one link.
        # Only the freshly assembled member supplies the payload and LE sites.
        payload, linked = link_section(row, module, objects)
        records = tuple((site - row['address'], *record) for site, record in linked.items())
        replacements[key] = payload, records
        keys[key] = name
    return keys
