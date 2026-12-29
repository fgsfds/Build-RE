"""Link the eight original Gravis initializer members in the exact build.

Each OMF member owns a state byte and an ordered _GF1INIT contribution.
Use the existing driver bindings at both ends of the table. Resolve the
callbacks from the CODE members that import their corresponding state.
"""
import build_audio
from le import PAGE, Span
from link_omf import INPUTS, link_section, load_module, omf_key
from omf_asm import assemble as assemble_members, inspect_module
from omf_fixups import Fixup
from omf_sections import read_object


MEMBERS = ('wdigital', 'wtimer', 'gf1wsnd', 'gf1wuart',
           'gf1wnote', 'gf1wdma', 'gf1wvoic', 'gf1wmem')


def assemble(nasm, scratch):
    return assemble_members(nasm, scratch, {n: f'src/audio/{n}.asm' for n in MEMBERS})


def entry(blob):
    module, publics, layout = inspect_module(blob)
    sections, labels, imports, fixups = module
    if (layout != [('segment', 73, '')] * 4 + [('group', 'DGROUP', (4, 3, 2, 1))]
            or [(s['name'], s['cls'], len(s['data'])) for s in sections[1:]] != [
                ('_DATA', 'DATA', 1), ('_GF1INITS', 'DATA', 0),
                ('_GF1INIT', 'DATA', 6), ('_GF1INITE', 'DATA', 0)]):
        raise ValueError('Unexpected GF1 initializer segments')
    if (len(publics) != 1 or publics != labels or publics[0][:2] != (1, 0)
            or not publics[0][2].endswith('_init_data')):
        raise ValueError('Unexpected GF1 state symbol')
    state = publics[0][2]
    callback = state[1:-4]  # _dig_init_data is the extraction symbol for dig_init_
    if (imports != [None, callback]
            or fixups != [Fixup(3, 2, 4, 9, False, (5, None), (2, 1), 0)]
            or any(sections[1]['data']) or any(sections[3]['data'][2:])
            or sections[3]['data'][0]):
        raise ValueError('Unexpected GF1 initializer operand or flags')
    return state, callback, module


def resolve(row, callback, manifest, objects, sources):
    key = omf_key(row)
    if key in sources:
        section, blob = sources[key]
        sections, publics = read_object(blob)
    else:
        # Only members still supplied by the historical library use this path.
        digest = row['sha256']
        path = INPUTS / 'omf' / manifest['inputs'][digest]['file']
        sections, publics, _, _ = load_module(path, digest)
        section = row['section']
    offsets = [p for j, p, name in publics if name == callback and j == section]
    owner = row['object']
    if (owner != 1 or sections[section]['cls'] != 'CODE'
            or len(sections[section]['data']) != row['size']
            or len(offsets) != 1 or not 0 <= offsets[0] < row['size']):
        raise ValueError('Invalid GF1 callback definition for ' + callback)
    return [owner, row['address'] - objects[owner - 1][1] + offsets[0]]


def bind(modules, manifest, target, objects, sources):
    rows = manifest['targets'][target]
    bounds, = [r['bindings'] for r in rows if r['sha256'] == build_audio.GRAVIS['gf1ainit']]
    owner, start = bounds['@segment:_GF1INITS']
    if owner != 3 or start % 2 or bounds['@segment:_GF1INITE'] != [owner, start + 6 * len(MEMBERS)]:
        raise ValueError('Unexpected GF1 initializer boundaries')
    size, base, _, first, pages, _ = objects[owner - 1]
    origin = (first - 1) * PAGE
    flags = bytearray()
    table = bytearray()
    records = []
    for name in MEMBERS:
        state, callback, module = entry(modules[name][0])
        writers = [r for r in rows if state in r['bindings']]
        if len(writers) != 1:
            raise ValueError('Expected one importer of ' + state)
        writer = writers[0]
        if not flags:
            state_base = writer['bindings'][state][1]
        if state_base % 2 or writer['bindings'][state] != [owner, state_base + len(flags)]:
            raise ValueError('Unexpected GF1 state order for ' + state)
        flags.extend(module[0][1]['data'])
        flags.append(0)  # Each one-byte contribution starts at a word boundary.
        bindings = {callback: resolve(writer, callback, manifest, objects, sources)}
        contribution = dict(address=base + start + len(table), object=owner,
                            section=3, size=6, bindings=bindings)
        payload, sites = link_section(contribution, module, objects)
        records.extend((p - base - start, *record) for p, record in sites.items())
        table.extend(payload)

    limit = min(size, pages * PAGE)
    if not (0 <= state_base < state_base + len(flags) <= start < start + len(table) <= limit):
        raise ValueError('GF1 initializer data outside initialized object')
    return (Span('GF1 state bytes', origin + state_base, bytes(flags)),
            Span('_GF1INIT', origin + start, bytes(table), tuple(records)))
