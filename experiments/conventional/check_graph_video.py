"""Check the four complete NASM graphics drivers in the paired WLINK image."""
from check_graph_math import entries
from check_library import check_sections
from verify import report, require


# Physical WLIB order, historical ordinal, CODE bytes, LE fields, rel32, entries.
UNITS = (('hgcutils', 60, 36, 0, 0, 2), ('egautils', 63, 1353, 7, 0, 28),
         ('vgautils', 58, 262, 12, 0, 13), ('svgautil', 59, 1107, 60, 8, 30))
MEMBERS = tuple((name, (('GRAPH_TEXT', size, count + rel),))
                for name, _, size, count, rel, _ in UNITS)
RANGES = tuple((address, unit[2], unit[3]) for address, unit in
               zip((0x721f7, 0x7221b, 0x72764, 0x7286a), UNITS, strict=True))
# The driver and CGA callbacks move as one block. Initialized state and
# zero-initialized bank variables occupy different ranges in object 2.
CODE_DELTA = 0xa827 - 0x621f7
STATE_DELTA = 0x8b7 - 0x16c9f
BANK_DELTA = 0x12988d - 0x289249
BANK = {'__VGAPage', '__VGAGran', '__SetVGAPage'}
STATE = {'__PlotAct', '__Transparent'}


def compare_flat(reference, controls):
    # Flat controls also assemble the instructions supplied by C in the
    # default build. No gaps, relocation masks or C substitutions here.
    def flat(name):
        return (controls / 'asm' / ('graphics_' + name + '.bin')).read_bytes()

    control = (flat('planar_device')[193:] + flat('planar_write') + flat('planar_capture')
               + flat('planar_scan') + flat('byte_device') + flat('banked_device') + flat('banked_spans'))
    start = RANGES[0][0] + 0x25600
    require(len(control) == sum(size for _, size, _ in RANGES)
            and control == reference.read_bytes()[start:start + len(control)], 'Changed flat graphics bodies')


def check_field(prior, demo, linked, section):
    # MetaWare uses target frames. NASM selects DGROUP for data and
    # the source code segment for the external plot operations.
    name = prior['target'].get('external')
    obj = 2 if name in BANK | STATE else 1
    delta = BANK_DELTA if name in BANK else STATE_DELTA if name in STATE else CODE_DELTA
    require(prior['frame'] == 'target' and prior['object'] == obj and
            (not prior['relative'] or obj == 1), 'Unexpected historical graphics frame')
    target = prior['target']
    if name is None:
        require(target['name'] == 'GRAPH_TEXT' and target['class'] == 'CODE', 'Unknown local video field')
        target = dict(target, segment=section['segment'])
        frame = 'target'
    elif obj == 2:
        frame = dict(group=1, name='DGROUP')
    else:
        frame = {key: section[key] for key in ('segment', 'name', 'class', 'size')}
    expected = dict(prior, frame=frame, target=target)
    require(demo == expected and linked == dict(expected, offset=prior['offset'] + delta,
                                                inferred_base=prior['inferred_base'] + delta),
            f'Changed graphics binding at {prior["site"]:#x}')


def check_members(historical, demo, linked):
    by_ordinal = {m['member']['ordinal']: m for m in historical}
    require(len(historical) == len(by_ordinal) == len(UNITS), 'Missing historical video drivers')
    for index, (unit, span, match, rebuilt) in enumerate(zip(UNITS, RANGES, demo, linked, strict=True), 1):
        name, ordinal, size, count, rel, publics = unit
        original = by_ordinal[ordinal]
        require(original['member']['name'] == name and original['segment']['metaware_80386']
                and original['segment']['attributes'] == 0x28 and match['member'] == rebuilt['member']
                and (match['member']['name'], match['member']['ordinal']) == (name + '.asm', index)
                and match['sha256'] == rebuilt['sha256'] and match['segment'] == rebuilt['segment']
                and match['segment']['attributes'] == 0x29, f'Wrong {name} object')
        require(entries(original) == entries(match) == entries(rebuilt) and
                len(entries(original)) == publics, f'Changed {name} entries')
        positions = []
        for result, delta in ((original, 0), (match, 0), (rebuilt, CODE_DELTA)):
            seg = result['segment']
            place, = result['placements']
            fields = place['bindings']
            require((seg['name'], seg['class'], seg['size']) == ('GRAPH_TEXT', 'CODE', size)
                    and result['literal_bytes'] == size - 4 * (count + rel)
                    and place['offset'] == span[0] - 0x10000 + delta
                    and len(fields) == count + rel and sum(r['relative'] for r in fields) == rel
                    and (not delta or place['wlink']['supported']), f'Wrong {name} placement')
            positions.append(fields)
        for group in zip(*positions, strict=True):
            check_field(*group, match['segment'])


def exercise_moves(linked, image, le):
    from check_video_moves import exercise

    symbols, data = {}, {}
    for match in linked['inputs'][0]['matches']:
        place, = match['placements']
        symbols.update((name, place['offset'] + offset) for name, offset in entries(match))
        for field in place['bindings']:
            if field['object'] == 2:
                data[field['target']['external']] = field['offset']
    base = RANGES[0][0] - 0x10000 + CODE_DELTA
    start = le['layout']['data_pages_offset'] + base
    block = image.read_bytes()[start:start + sum(r[1] for r in RANGES)]
    return exercise(block, base, symbols, data['__VGAPage'], data['__SetVGAPage'])


def verify(stage, rekit, reference, image, link, le, controls):
    archive = stage / 'rtvideo.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    if controls:
        compare_flat(reference, controls)
    old = report(rekit, 'omf-candidates', reference, stage / 'lib386/dos/graph.lib', '--all-code',
                 '--members', ','.join(str(row[1]) for row in UNITS))
    demo = report(rekit, 'omf-candidates', reference, archive, '--all-code', '--compare-providers', image)
    linked = report(rekit, 'omf-candidates', image, archive, '--all-code', '--wlink-map', link,
                    '--require-all-members', '--require-clean-map')
    proof, providers = linked['wlink_map'], demo['provider_comparison']
    require(providers['equal'] and providers['control_sha256'] == le['sha256']
            and (providers['external_names'], providers['providers']) == (11, 11)
            and (proof['supported_placements'], proof['public_names'], proof['referenced_names']) == (4, 73, 11),
            'Incomplete graphics driver providers')
    check_members(*(scan['inputs'][0]['matches'] for scan in (old, demo, linked)))
    moves = exercise_moves(linked, image, le)
    return dict(code=sum(r[2] for r in UNITS), absolute=sum(r[3] for r in UNITS), moves=moves,
                relative=sum(r[4] for r in UNITS), publics=sum(r[5] for r in UNITS))
