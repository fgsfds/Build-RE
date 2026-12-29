"""Qualify the relocatable AudioLib mixer and reverb modules."""
from hashlib import sha256

from link_omf import INPUTS, link_section, omf_key
from omf_asm import assemble as assemble_members, inspect_module


MEMBERS = {
    'mvreverb': '5677e79245739c44926cd046e9390e341926fd78fc1737f4eb83ed5f82410145',
    'mv_mix': 'f8c07a6584996d1af34b4002959d80536fc3b4bfafe5ce10c20525a43cdbe6f4',
    'mv_mix16': '7795dbcffda316337d3f96ba0c8ed8b75b1be8ee3d94d190d6244005aa17e451',
}


def assemble(nasm, scratch):
    sources = {name: f'src/audio/{name}.asm' for name in MEMBERS}
    return assemble_members(nasm, scratch, sources)


def identity(inspected):
    """Compare full sections and typed operands, independent of record grouping.

    TASM groups FIXUPP records by target kind. NASM emits them in site
    order. Each site must be distinct, including FLAT-framed references
    to operands inside these routines. Do not modify the linker inputs.
    """
    (sections, labels, externals, fixups), publics, layout = inspected
    if (len(sections) != 3 or sections[1]['name'] != '_TEXT'
            or sections[1]['cls'] != 'CODE' or sections[2]['data']):
        raise ValueError('Unexpected mixer sections')
    fields = sorted(fixups, key=lambda fix: fix.offset)
    end = 0
    for fix in fields:
        if (fix.segment != 1 or fix.location != 9 or fix.relative
                or fix.width != 4 or fix.frame != (1, 1)
                or not end <= fix.offset <= len(sections[1]['data']) - 4):
            raise ValueError('Invalid mixer operand')
        end = fix.offset + 4
    return sections, sorted(labels), sorted(publics), layout, externals, fields


def bind(modules, manifest, target, objects, replacements):
    keys = {}
    for name, digest in MEMBERS.items():
        rows = [r for r in manifest['targets'][target] if r['sha256'] == digest]
        if len(rows) != 1 or rows[0]['section'] != 1 or rows[0]['object'] not in (1, 2):
            raise ValueError(f'Expected one {name} CODE section in {target}')
        row = rows[0]
        key = omf_key(row)
        if key in replacements:
            raise ValueError('Duplicate audio replacement for ' + name)
        path = INPUTS / 'omf' / manifest['inputs'][digest]['file']
        reference = path.read_bytes()
        if sha256(reference).hexdigest() != digest:
            raise ValueError('Unexpected OMF input ' + path.name)
        actual = inspect_module(modules[name][0])
        expected = inspect_module(reference)
        if identity(actual) != identity(expected):
            raise ValueError(f'Audio OMF mismatch in {name}')
        payload, sites = link_section(row, actual[0], objects)
        if (payload, sites) != link_section(row, expected[0], objects):
            raise ValueError(f'Audio CODE or LE mismatch in {name}')
        records = tuple((site - row['address'], *record) for site, record in sites.items())
        replacements[key] = payload, records
        keys[key] = name
    return keys
