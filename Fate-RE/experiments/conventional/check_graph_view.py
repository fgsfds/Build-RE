"""Check GRAPH state, mode and driver providers in both images."""
import re
import sys
from pathlib import Path

from check_graph_math import EXPORTS
from check_library import check_sections
from verify import report, require


MEMBERS = (('windfunc', (('graph_text', 858, 94),)),
           ('gcursor', (('graph_text', 343, 29),)),
           ('gfxconf', (('graph_text', 695, 65), ('_DATA', 88, 0))),
           ('vidmode', (('graph_text', 1327, 97), ('_DATA', 138, 22))),
           ('grhgc', (('graph_text', 403, 20), ('_DATA', 92, 20))),
           ('grega', (('graph_text', 635, 33), ('_DATA', 408, 100))),
           ('grvga', (('graph_text', 333, 22), ('_DATA', 240, 60))),
           ('grglobal', (('_DATA', 181, 2),)))
MODULES = ('windfuncr', 'cursorr', 'getconfr', 'setvideor', 'grhgcr', 'gregar', 'grvgar', 'globalr')
RANGES = ((0x7326a, 858, 46), (0x6fe8f, 343, 21), (0x6fbd8, 695, 59),
          (0x6ec8a, 1327, 74), (0x701e9, 403, 17), (0x7037c, 635, 31), (0x705f7, 333, 20))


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


def check_vga_tables(fields, pointers, match, modes, exports, drawing):
    """All 240 bytes are pointers. Anchor the arrays at the three mode entries."""
    body, = match['placements']
    start = modes['__GrVGA_17']
    private = {p['name']: body['offset'] + p['offset'] for p in match['publics'] if p['local']}
    devices = {p['name']: start + p['offset'] for p in match['publics'] if not p['local']}
    require(len(private) == 4 and len(devices) == 3
            and all(modes[name] == exports[name] == pos for name, pos in devices.items()),
            'VGA mode and device bases disagree')
    callbacks = [f for f in fields if f['section']['segment'] == 4]
    require([f['site'] for f in callbacks] == list(range(0, 240, 4)), 'Incomplete VGA pointer array')
    expected = {}
    for f in callbacks:
        symbol = f['target']['external']
        require(f['target']['local'] == (symbol in private)
                and (f['frame'], f['relative'], f['width'], f['location'], f['displacement'], f['stored'])
                == ('target', False, 4, 9, 0, '00000000'), 'Changed VGA pointer kind')
        offset = private[symbol] if symbol in private else drawing[symbol]
        expected[start + f['site']] = (1, offset, 4, 7)
    actual = [(f['object_offset'], (f['target']['object'], f['target']['offset'], f['width'], f['source_type']))
              for f in pointers if f['object'] == 2 and start <= f['object_offset'] < start + 240]
    require(sorted(actual) == sorted(expected.items()), 'Changed VGA callback destination or relocation')


def check_drivers(stage, rekit, reference, image, link, archive, vendor, drawing):
    """Require both halves of each driver and check the native and demo bindings."""
    check_sections(stage, rekit, vendor, MEMBERS[3:], (100, 55, 56, 53, 137))
    for options, counts in ((('--members', '4,5,6,7'), (56, 56)),
                            (('--data', '--object', '2', '--members', '4,5,6',
                              '--min-literal-bytes', '3'), (63, 61))):
        proof = report(rekit, 'omf-candidates', reference, archive, *options, '--compare-providers', image)
        groups = proof['provider_comparison']
        require(groups['equal'] and (groups['external_names'], groups['providers']) == counts,
                'Changed GRAPH driver providers')
    fields = report(rekit, 'relocs', archive, '--member', '7')
    listing = link.read_text('ascii')
    symbols = {int(seg): {} for seg in (1, 2)}
    for seg, offset, name in re.findall(r'^000([12]):([0-9a-f]+)[+* ]+(\S+)$', listing, re.M):
        symbols[int(seg)][name] = int(offset, 16)
    for trial, control in ((image, stage / 'front.exe'), (reference, reference)):
        native = trial == image
        original = report(rekit, 'omf-candidates', control, vendor, '--members', '100,55,56,53')
        old = {m['member']['name']: m for m in original['inputs'][0]['matches']}
        opts = ('--wlink-map', link, '--require-clean-map') if native else ()
        built = report(rekit, 'omf-candidates', trial, archive, '--with-data-members', '2', '_DATA',
                       '4,5,6', archive, '--peer-companions', '--min-literal-bytes', '3', *opts)
        code, data = built['inputs']
        require(not built['correlations']['conflicts'] and not built['correlations']['competing_starts']
                and [(row['member']['ordinal'], row['member']['name'], row['reason'])
                     for row in code['skipped']] == [(8, 'globalr', 'Incomplete or empty OMF segment')]
                and not data['skipped'] and len(code['matches']) == len(RANGES)
                and len(data['matches']) == 3, 'Incomplete GRAPH placement')
        if native:
            proof = built['wlink_map']
            require((proof['supported_placements'], proof['public_names'], proof['referenced_names'])
                    == (9, 29, 139), 'Incomplete driver map')
        for i, match in enumerate(code['matches'][3:], 3):
            module = MODULES[i]
            before, = old[module]['placements']
            body, = match['placements']
            address, size, sites = RANGES[i]
            require((match['member']['ordinal'], match['member']['name']) == (i + 1, module)
                    and match['publics'] == old[module]['publics'] and match['segment'] == old[module]['segment']
                    and before == {k: v for k, v in body.items() if k not in ('wlink', 'companions')}
                    and match['literal_bytes'] == size - 4 * len(body['bindings'])
                    and sum(not b['relative'] for b in body['bindings']) == sites
                    and (native or body['address'] == address), f'Changed {module} CODE')
            if i == 6:
                # VGA has only private CODE entries. Check all its DATA exports,
                # local returns and external drawing operations in the actual LE.
                entries = data['matches'][0]['placements'][0]['bindings']
                modes = {b['target']['external']: b['offset'] for b in entries}
                exports = symbols[2] if native else {'__GrVGA_' + str(n): 0x17058 + 80 * (n - 17)
                                                     for n in range(17, 20)}
                targets = symbols[1] if native else {k: v - 0x10000 for k, v in drawing.items()}
                check_vga_tables(fields, report(rekit, 'relocs', trial), match, modes, exports, targets)
                continue
            table = data['matches'][i - 3]
            placement, = table['placements']
            require(match['member'] == table['member'] and match['sha256'] == table['sha256']
                    and (native or placement['offset'] == (0x141c4, 0x16e64, 0x16ec0)[i - 3])
                    and len(placement['bindings']) == MEMBERS[i][1][1][2]
                    and all(not b['relative'] and b['object'] == (2 if i == 3 else 1)
                            for b in placement['bindings']), f'Changed {module} DATA')
            for own, peer, obj in ((body, placement, 2), (placement, body, 1)):
                part, = own['companions']
                require((part['status'], part['object'], part['offset'])
                        == ('matched_segment', obj, peer['offset'])
                        and (not native or own['wlink']['supported']), f'Wrong {module} companion')


def compare_globals(old, new, start, bss, font):
    """Check every exported field, both DATA pointers and the BSS reservation."""
    before, = old['placements']
    after, = new['placements']
    part, = after['companions']
    bindings = [(f['site'], f['target']['external'], f['object'], f['offset']) for f in after['bindings']]
    require((old['member']['ordinal'], old['member']['name']) == (137, 'globalr')
            and (new['member']['ordinal'], new['member']['name']) == (8, 'globalr')
            and new['segment'] == old['segment'] and new['literal_bytes'] == old['literal_bytes'] == 173
            and new['publics'] == old['publics'] and len(new['publics']) == 55
            and before == {k: v for k, v in after.items() if k != 'wlink'}
            and after['offset'] == start
            and (part['segment']['class'], part['segment']['size'], part['status'], part['object'], part['offset'])
            == ('BSS', 98, 'virtual_reservation', 2, bss)
            and bindings == [(77, '__StdFont', 2, font), (177, '__ConfigBuffer', 2, bss + 20)],
            'Changed graphics globals, pointers or allocation')


def check_globals(stage, rekit, reference, image, link, archive, vendor):
    options = ('--data', '--object', '2', '--companions', '--members')
    for control, trial, start, bss, font, extra in (
            (stage / 'front.exe', image, 0x87c, 0x12982c, 0x12cc,
             ('--wlink-map', link, '--require-all-members', '--require-clean-map')),
            (reference, reference, 0x16c64, 0x2891e8, 0x1749c, ('--compare-providers', image))):
        original = report(rekit, 'omf-candidates', control, vendor, *options, '137')
        built = report(rekit, 'omf-candidates', trial, archive, *options, '8', *extra)
        old, = original['inputs'][0]['matches']
        new, = built['inputs'][0]['matches']
        compare_globals(old, new, start, bss, font)
        if trial == image:
            proof = built['wlink_map']
            require((proof['supported_placements'], proof['public_names'], proof['referenced_names'])
                    == (1, 55, 2), 'Incomplete GLOBALR map')
        else:
            proof = built['provider_comparison']
            require(proof['equal'] and proof['external_names'] == proof['providers'] == 2,
                    'Graphics state or font resolves to a different provider')


def verify(stage, rekit, reference, image, link, le, controls):
    from check_coordinates import exercise
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
    try:
        from graphics_device_data import DRAWING
        from omf_identity import content_digest
    finally:
        sys.path.pop(0)

    archive = stage / 'rtview.lib'
    vendor = stage / 'lib386/dos/graph.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    check_drivers(stage, rekit, reference, image, link, archive, vendor, DRAWING)
    check_globals(stage, rekit, reference, image, link, archive, vendor)
    if controls:
        for name, _ in MEMBERS:
            obj = name + '.obj'
            left, right = (controls / obj).read_bytes(), (stage / obj).read_bytes()
            # WCC386 may split an EXTDEF record between two names in grega.
            require(left == right or name == 'grega' and content_digest(left) == content_digest(right),
                    f'{obj} differs from the exact build')
    for control, trial, code, bss, options in (
            (stage / 'front.exe', image, 0xb89a, 0x1298a4,
             ('--wlink-map', link, '--require-all-members', '--require-clean-map')),
            (reference, reference, 0x6326a, 0x2892e0, ('--compare-providers', image))):
        original = report(rekit, 'omf-candidates', control, vendor, '--members', '92,142,149', '--companions')
        built = report(rekit, 'omf-candidates', trial, archive, '--members', '1,2,3', '--companions', *options)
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
    return dict(code=4594, entries=41, shared_returns=3, absolute=268, relative=92,
                data=1147, devices=22, callbacks=180, state_pointers=2, bss=114, cases=cases)
