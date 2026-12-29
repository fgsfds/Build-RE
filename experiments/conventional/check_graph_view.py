"""Check GRAPH coordinate conversion, private storage and software math calls."""
import re

from check_graph_math import EXPORTS
from check_library import check_sections
from verify import report, require


MEMBERS = (('windfunc', (('graph_text', 858, 94),)),)
MODULES = ('windfuncr',)
RANGES = ((0x7326a, 858, 46),)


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
        require((controls / 'windfunc.obj').read_bytes() == (stage / 'windfunc.obj').read_bytes(),
                'Coordinate object differs from the exact build')
    for control, trial, code, bss, options in (
            (stage / 'front.exe', image, 0xb89a, 0x1298a4,
             ('--wlink-map', link, '--require-all-members', '--require-clean-map')),
            (reference, reference, 0x6326a, 0x2892e0, ('--compare-providers', image))):
        original = report(rekit, 'omf-candidates', control, vendor, '--members', '92', '--companions')
        built = report(rekit, 'omf-candidates', trial, archive, '--companions', *options)
        old, = original['inputs'][0]['matches']
        new, = built['inputs'][0]['matches']
        compare_member(old, new, code, bss)
        if trial == image:
            proof = built['wlink_map']
            require((proof['supported_placements'], proof['public_names'], proof['referenced_names'])
                    == (1, 10, 16), 'Incomplete coordinate map')
        else:
            proof = built['provider_comparison']
            require(proof['equal'] and proof['external_names'] == proof['providers'] == 16,
                    'Coordinate references have different providers')
    symbols = {name: int(offset, 16) for offset, name in
               re.findall(r'^000[12]:([0-9a-f]+)[+* ]+(\S+)$', link.read_text('ascii'), re.M)}
    start = le['layout']['data_pages_offset']
    cases = exercise(image.read_bytes()[start:start + 0xc618], symbols, 0x1298a4)
    require(cases == 48, 'Incomplete world coordinate exercise')
    return dict(code=858, entries=10, absolute=46, relative=48, bss=16, cases=cases)
