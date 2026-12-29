"""Check the two source-built GRAPH arithmetic members in the paired link."""
from check_library import check_sections
from verify import report, require


MEMBERS = (('fdfs386', (('GRAPH_TEXT', 76, 0),)), ('grmath', (('GRAPH_TEXT', 430, 7),)))
RANGES = ((0x73cca, 76, 0), (0x73d16, 430, 0))
EXITS = {172: '_GRF4UnderFlow', 179: '_GRF4OverFlow', 290: '_GRF4UnderFlow', 298: '_GRF4OverFlow',
         307: '_GRF4DivZero', 420: '_GRF4UnderFlow', 426: '_GRF4OverFlow'}


def verify(stage, rekit, reference, image, link, digest):
    archive = stage / 'rmath.lib'
    vendor = stage / 'lib386/dos/graph.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    check_sections(stage, rekit, vendor, MEMBERS[:1], (6,))
    # The older GRMATH marks USE32 in a MetaWare comment, the new one
    # in SEGDEF. Check every decoded field, including its frame and addend.
    original = report(rekit, 'relocs', vendor, '--member', '47')
    actual = report(rekit, 'relocs', stage / 'grmath.obj')
    require([{k: v for k, v in r.items() if k != 'member'} for r in original] == actual and
            [(r['site'], r['target']['external']) for r in actual] == list(EXITS.items()) and
            all(r['relative'] and r['width'] == 4 and not r['addend'] for r in actual),
            'Wrong arithmetic jump records')
    linked = report(rekit, 'omf-candidates', image, archive, '--wlink-map', link,
                    '--require-all-members', '--require-clean-map')
    control = report(rekit, 'omf-candidates', reference, archive, '--compare-providers', image)
    historical = report(rekit, 'omf-candidates', reference, vendor, '--all-code', '--members', '6,47')
    comparison = control['provider_comparison']
    shared, = comparison['shared']
    require(comparison['equal'] and comparison['control_sha256'] == digest and
            (comparison['external_names'], comparison['providers']) == (3, 2)
            and shared['object'] == 1 and set(shared['references']) == {'_GRF4DivZero', '_GRF4OverFlow'},
            'Arithmetic exits must share the finite-result handler')
    proof = linked['wlink_map']
    require((proof['supported_placements'], proof['public_names'], proof['referenced_names']) == (2, 5, 3),
            'Incomplete arithmetic map')
    groups = [scan['inputs'][0]['matches'] for scan in (linked, control, historical)]
    for i, (new, demo, old, (address, size, _)) in enumerate(zip(*groups, RANGES, strict=True)):
        name = ('fdfs386', 'grmath.asm')[i]
        require((new['member']['ordinal'], new['member']['name']) == (i + 1, name)
                and old['member']['ordinal'] == (6, 47)[i], 'Unexpected arithmetic provider')
        segment = old['segment'].copy()
        if i:
            require(segment.pop('metaware_80386', False) and segment['attributes'] == 0x28,
                    'Unknown GRMATH control format')
            segment['attributes'] |= 1
        require(segment == new['segment'] == demo['segment'] and segment['size'] == size and
                demo['placements'] == old['placements'] and
                sorted(demo['publics'], key=lambda p: p['offset']) ==
                sorted(old['publics'], key=lambda p: p['offset']), 'Arithmetic layout or demo targets changed')
        for m, pos in ((new, (0xc2fa, 0xc346)[i]), (demo, address - 0x10000)):
            place, = m['placements']
            refs = place['bindings']
            require(place['offset'] == pos and (m is demo or place['wlink']['supported']) and
                    len(refs) == (0, 7)[i] and m['literal_bytes'] == size - 4 * len(refs),
                    'Changed GRAPH arithmetic placement')
            underflow = 0x63fda if m is demo else 0xc60a
            for ref in refs:
                symbol = EXITS[ref['site']]
                require(ref['relative'] and ref['target']['external'] == symbol and
                        ref['object'] == 1 and ref['offset'] == underflow + (0 if symbol == '_GRF4UnderFlow' else 3),
                        'Wrong arithmetic exit')
    return dict(code=sum(size for _, size, _ in RANGES), entries=5, relative=len(EXITS))
