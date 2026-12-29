"""Verify packed-pixel and bitmap providers in the WLINK graphics trial."""
from pathlib import Path
import re
import sys

from check_graph_math import entries
from check_library import check_sections
from verify import report, require


MEMBERS = (
    ('cgautils', (('GRAPH_TEXT', 882, 23),)),
    ('bit', (('BITOPS_TEXT', 53, 0), ('BITCOPY_TEXT', 157, 7), ('_DATA', 8, 2))),
    ('gfxbits', (('bitops_text', 152, 16),)),
    ('bmpmasks', (('graph_text', 24, 0),)),
)
SUBSTITUTIONS = {'cgautils': ('cgautils.asm',), 'bit': ('bit.asm', 'gfxbits')}
RANGES = ((0x71dc4, 882, 20), (0x73b48, 386, 23))
# Each range can move independently in the paired link. Translate targets
# only for comparison against the original, never to construct either file.
CGA = 0x61dc4, 0xa3f4
BIT = 0x63b48, 0xc178
CALLBACKS = 0x199ac, 0x37e4
PLOT = 0x16c9f, 0x8b7
TRANSPARENT = 0x16c95, 0x8ad
# Library ordinal, contribution name, aggregate, offset in the aggregate.
PARTS = ((1, 'GRAPH_TEXT', CGA, 0), (2, 'BITOPS_TEXT', BIT, 24),
         (2, 'BITCOPY_TEXT', BIT, 229), (3, 'bitops_text', BIT, 77), (4, 'graph_text', BIT, 0))
PRIVATE = {'_bitmap_edge_masks': 0, 'replace_masked_byte_': 24, 'replace_byte_run_': 39,
           'and_masked_byte_': 65, 'and_byte_run_': 77, 'or_masked_byte_': 93,
           'or_byte_run_': 99, 'xor_masked_byte_': 115, 'xor_byte_run_': 121}


def target(field, index):
    obj, offset = field['object'], field['offset']
    bounds = {1: ((CGA, 882), (BIT, 386)), 2: ((CALLBACKS, 8), (PLOT, 2), (TRANSPARENT, 2))}
    for bases, size in bounds[obj]:
        delta = offset - bases[index]
        if 0 <= delta < size:
            return obj, bases[0] + delta
    raise ValueError('Bitmap reference outside the expected providers')


def check_code(old, matches, index):
    # Physical WLIB order differs from final segment order. Join at the
    # linked offsets and compare every public and resolved source field.
    by_part = {segment: (size, count) for _, rows in MEMBERS for segment, size, count in rows}
    names = [name for group in SUBSTITUTIONS.values() for name in group] + ['bmpmasks']
    fields = {CGA: [], BIT: []}
    publics = {CGA: [], BIT: []}
    for part, (ordinal, name, bases, delta) in zip(matches, PARTS, strict=True):
        place, = part['placements']
        seg, member = part['segment'], part['member']
        size, count = by_part[name]
        require((member['ordinal'], member['name']) == (ordinal, names[ordinal - 1])
                and (seg['class'], seg['attributes'], seg['name'], seg['size']) == ('CODE', 0x29, name, size)
                and len(place['bindings']) == count and part['literal_bytes'] == size - 4 * count
                and place['offset'] == bases[index] + delta and (not index or place['wlink']['supported']),
                f'Wrong {name} bitmap contribution')
        publics[bases].extend((symbol, pos + delta) for symbol, pos in entries(part))
        fields[bases].extend((delta + r['site'], r['relative'], *target(r, index)) for r in place['bindings'])

    for part, bases, name, ordinal, size, count in zip(old, (CGA, BIT), SUBSTITUTIONS, (65, 75),
                                                       (882, 386), (23, 23), strict=True):
        place, = part['placements']
        seg, member = part['segment'], part['member']
        require((member['name'], member['ordinal']) == (name, ordinal)
                and (seg['name'], seg['size'], seg['attributes']) == ('GRAPH_TEXT', size, 0x28)
                and seg['metaware_80386'] and part['literal_bytes'] == size - 4 * count
                and place['offset'] == bases[0] and len(place['bindings']) == count,
                f'Unexpected historical {name} member')
        extra = list(PRIVATE.items()) if bases == BIT else []
        require(sorted(publics[bases]) == sorted(entries(part) + extra), f'Changed {name} entries')
        expected = [(r['site'], r['relative'], r['object'], r['offset']) for r in place['bindings']]
        require(sorted(fields[bases]) == expected, f'Changed {name} fixup targets or field locations')


def check_defaults(records, rows, index):
    # The two initialized SS pointers have no literal anchor. Pin their OMF
    # targets and require both WLINK fields in physical page order.
    data = [r for r in records if r['section']['class'] == 'DATA']
    require(len(data) == 2, 'Incomplete initial callbacks')
    for n, field in enumerate(data):
        seg, dest = field['section'], field['target']
        require((seg['name'], seg['size'], field['site']) == ('_DATA', 8, 4 * n)
                and not field['relative'] and field['location'] == 9 and field['frame'] == 'target'
                and dest['name'] == ('GRAPH_TEXT', 'BITOPS_TEXT')[index]
                and dest['size'] == (386, 53)[index] and field['addend'] == (24, 0)[index] + 15 * n,
                'Wrong initial bitmap callback')
    start = CALLBACKS[index]
    actual = [(r['object_offset'], r['source_type'], r['target']) for r in rows
              if r['object'] == 2 and start <= r['object_offset'] < start + 8]
    require(actual == [(start + 4, 7, dict(object=1, offset=BIT[index] + 39)),
                       (start, 7, dict(object=1, offset=BIT[index] + 24))], 'Changed bitmap DATA fields')


def verify(stage, rekit, reference, image, link, le):
    archive, vendor = stage / 'rtbits.lib', stage / 'lib386/dos/graph.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    historical = report(rekit, 'omf-candidates', reference, vendor, '--all-code', '--members', '65,75')
    demo = report(rekit, 'omf-candidates', reference, archive, '--all-code', '--compare-providers', image)
    linked = report(rekit, 'omf-candidates', image, archive, '--all-code', '--wlink-map', link,
                    '--require-all-members', '--require-clean-map')
    proof, comparison = linked['wlink_map'], demo['provider_comparison']
    require(comparison['equal'] and comparison['control_sha256'] == le['sha256']
            and (comparison['external_names'], comparison['providers']) == (18, 18)
            and (proof['supported_placements'], proof['public_names'], proof['referenced_names']) == (5, 37, 18),
            'Incomplete bitmap providers')
    for i, (scan, source, ordinal, exe) in enumerate(((demo, vendor, '75', reference), (linked, archive, '2', image))):
        check_code(historical['inputs'][0]['matches'], scan['inputs'][0]['matches'], i)
        check_defaults(report(rekit, 'relocs', source, '--member', ordinal), report(rekit, 'relocs', exe), i)

    symbols = re.findall(r'^0002:([0-9a-f]+)[ +*]+\s*(_masked_byte_op|_byte_run_op)\s*$', link.read_text('ascii'),
                         re.M | re.I)
    require(sorted((int(pos, 16), name) for pos, name in symbols) ==
            [(0x37e4, '_masked_byte_op'), (0x37e8, '_byte_run_op')], 'Wrong initial callback providers')
    # Exercise the relocated selector stores and transfers in distinct DS, SS and ES.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
    try:
        from check_bitmap_select import check_block
    finally:
        sys.path.pop(0)
    start = le['layout']['data_pages_offset'] + BIT[1]
    spans = check_block(image.read_bytes()[start:start+386], BIT[1], CALLBACKS[1])
    require(spans == 1952, 'Incomplete bitmap exercise')
    return dict(code=1268, entries=37, historical_entries=28, absolute=43, relative=3,
                data=8, callbacks=2, spans=spans)
