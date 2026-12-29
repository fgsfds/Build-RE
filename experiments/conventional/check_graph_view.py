"""Check GRAPH configuration, cursor and coordinate providers in both images."""
import re

from check_graph_math import EXPORTS
from check_library import check_sections
from verify import report, require


MEMBERS = (('windfunc', (('graph_text', 858, 94),)),
           ('gcursor', (('graph_text', 343, 29),)),
           ('gfxconf', (('graph_text', 695, 65), ('_DATA', 88, 0))))
MODULES = ('windfuncr', 'cursorr', 'getconfr')
RANGES = ((0x7326a, 858, 46), (0x6fe8f, 343, 21), (0x6fbd8, 695, 59))


def compare_display(old, new, ordinal, data):
    module = MODULES[ordinal - 1]
    address, size, sites = RANGES[ordinal - 1]
    before, = old['placements']
    after, = new['placements']
    fields = after['bindings']
    require(new['member']['ordinal'] == ordinal and new['member']['name'] == module
            and old['member']['ordinal'] == (149 if ordinal == 2 else 142)
            and new['publics'] == old['publics'] and new['segment'] == old['segment']
            and before == {k: v for k, v in after.items() if k != 'wlink'}
            and sum(not r['relative'] for r in fields) == sites
            and new['literal_bytes'] == old['literal_bytes'] == size - 4 * len(fields),
            f'Changed {module} layout, entries or fixups')
    if data == 0x16d1c:
        require(after['address'] == address, f'Moved {module} in demo')
    if module == 'getconfr':
        part, = after['companions']
        require((part['object'], part['offset'], part['segment']['size'], part['status'])
                == (2, data, 88, 'bytes_equal'), 'Changed adapter, monitor or memory tables')


def compare_member(old, new, code, bss):
    """Require the original entries, local definitions and every ordered fixup."""
    (before,), (after,) = old['placements'], new['placements']
    require((old['member']['ordinal'], old['member']['name']) == (92, 'windfuncr')
            and (new['member']['ordinal'], new['member']['name']) == (1, 'windfuncr')
            and old['segment'] == new['segment'] and old['publics'] == new['publics']
            and old['literal_bytes'] == new['literal_bytes'] == 482, 'Changed coordinate member')
    private = [(p['name'], p['offset']) for p in new['publics'] if p['local']]
    require(private == [('_YScale1', 0), ('_XScale1', 4), ('_YScale2', 8), ('_XScale2', 12)],
            'Changed scale storage order')
    part, = after['companions']
    require((part['segment']['class'], part['segment']['size'], part['status'], part['object'], part['offset'])
            == ('BSS', 16, 'virtual_reservation', 2, bss), 'Missing coordinate scales')
    expected = []
    for field in before['bindings']:
        target = field['target']
        name = target['external']
        expected.append(dict(field, target=dict(target, external=EXPORTS.get(name, name))))
    require(before['offset'] == code and dict(before, bindings=expected) ==
            {k: v for k, v in after.items() if k != 'wlink'} and len(expected) == 94
            and sum(r['relative'] for r in expected) == 48
            and sum(r['target']['external'] in EXPORTS.values() for r in expected) == 42,
            'Changed coordinate references or placement')


def verify(stage, rekit, reference, image, link, le, controls):
    from check_coordinates import exercise

    archive = stage / 'rtview.lib'
    vendor = stage / 'lib386/dos/graph.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    if controls:
        for name, _ in MEMBERS:
            obj = name + '.obj'
            require((controls / obj).read_bytes() == (stage / obj).read_bytes(),
                    f'{obj} differs from the exact build')
    for control, trial, code, bss, options in (
            (stage / 'front.exe', image, 0xb89a, 0x1298a4,
             ('--wlink-map', link, '--require-all-members', '--require-clean-map')),
            (reference, reference, 0x6326a, 0x2892e0, ('--compare-providers', image))):
        original = report(rekit, 'omf-candidates', control, vendor, '--members', '92,142,149', '--companions')
        built = report(rekit, 'omf-candidates', trial, archive, '--companions', *options)
        old = {m['member']['name']: m for m in original['inputs'][0]['matches']}
        new, cursor, config = built['inputs'][0]['matches']
        compare_member(old['windfuncr'], new, code, bss)
        data = 0x934 if trial == image else 0x16d1c
        compare_display(old['cursorr'], cursor, 2, data)
        compare_display(old['getconfr'], config, 3, data)
        if trial == image:
            proof = built['wlink_map']
            require((proof['supported_placements'], proof['public_names'], proof['referenced_names'])
                    == (3, 17, 39), 'Incomplete GRAPH view map')
        else:
            proof = built['provider_comparison']
            require(proof['equal'] and proof['external_names'] == proof['providers'] == 39,
                    'Coordinate references have different providers')
    symbols = {name: int(offset, 16) for offset, name in
               re.findall(r'^000[12]:([0-9a-f]+)[+* ]+(\S+)$', link.read_text('ascii'), re.M)}
    start = le['layout']['data_pages_offset']
    cases = exercise(image.read_bytes()[start:start + 0xc618], symbols, 0x1298a4)
    require(cases == 48, 'Incomplete world coordinate exercise')
    return dict(code=1896, entries=19, absolute=126, relative=62, data=88, bss=16, cases=cases)
