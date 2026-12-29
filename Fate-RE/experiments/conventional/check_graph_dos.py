"""Whole GRAPH members for stack, selector setup and real-mode palette calls."""
import re

from check_library import check_sections
from verify import report, require


# Object stem, exact-build stem, library ordinal, CODE, LE, rel32, demo address.
UNITS = (('gstklowr', 'grstack', 74, 6, 1, 0, 0x71b86),
         ('seginitr', 'gfxdos', 68, 151, 16, 0, 0x71b8c),
         ('fast256r', 'upal', 62, 533, 5, 5, 0x72cbd))
MEMBERS = tuple((name, (('graph_text', size, count + rel),))
                for name, _, _, size, count, rel, _ in UNITS)
RANGES = tuple((start, size, count) for _, _, _, size, count, _, start in UNITS)
PROVIDERS = tuple(name for name, _ in MEMBERS)
ENTRIES = ((('_GetStackLow_', 0),), (('_InitSegments_', 0),),
           (('_FastMap_', 0), ('_RMAlloc_', 166), ('_RMFree_', 311), ('_RMInterrupt_', 355)))


def compare_controls(stage, rekit, archive, controls):
    # The wrappers rename C functions and data to the original GRAPH spellings.
    # Match only these explicit aliases and the segment name. All other OMF
    # properties, including each field's position and frame, must agree.
    inputs = report(rekit, 'omf-layouts', archive, '--segment', 'graph_text')['inputs']
    members = inputs[0]['modules']
    sources = report(rekit, 'omf-layouts', *(controls / (u[1] + '.obj') for u in UNITS),
                     '--segment', '_TEXT')['inputs']
    for (name, _), obj, member in zip(MEMBERS, sources, members, strict=True):
        control, = obj['modules']
        scope = control['scope']
        aliases = dict(re.findall(r'^#pragma aux (\w+) "(\w+)"$', (stage / (name + '.c')).read_text('ascii'), re.M))
        public = {p['name'] for p in scope['layout']['publics']}
        names = {(cname + '_' if cname + '_' in public else '_' + cname): symbol
                 for cname, symbol in aliases.items()}
        scope['segment']['name'] = 'graph_text'
        for p in scope['layout']['publics'] + scope['symbols']:
            p['name'] = names[p['name']]
        for field in scope['fields']:
            field['section']['name'] = 'graph_text'
            target = field['target']
            target['external'] = names.get(target['external'], target['external'])
        require(scope == member['scope'], f'Changed {name} exact-build object')


def check_matches(matches, linked):
    # check_runtime_graphics separately follows both line-buffer calls to
    # _GetStackLow_. Its two literal bytes alone also match unrelated getters.
    starts = (0xa1b6, 0xa1bc, 0xb2ed) if linked else tuple(start - 0x10000 for start, _, _ in RANGES)
    for ordinal, (match, unit, start, entries) in enumerate(zip(matches, UNITS, starts, ENTRIES, strict=True), 1):
        name, _, _, size, count, rel, _ = unit
        info, seg = match['member'], match['segment']
        require((info['name'], info['ordinal']) == (name, ordinal)
                and (seg['name'], seg['class'], seg['size'], seg['attributes']) == ('graph_text', 'CODE', size, 0x29)
                and tuple((p['name'], p['offset']) for p in match['publics'] if not p['local']) == entries
                and match['literal_bytes'] == size - 4 * (count + rel), f'Wrong {name} layout')
        place, = [p for p in match['placements'] if not linked or p['wlink']['supported']]
        bindings = place['bindings']
        require(place['offset'] == start and len(bindings) == count + rel
                and sum(b['relative'] for b in bindings) == rel, f'Wrong {name} placement')
        if name == 'gstklowr':
            field, = bindings
            require((field['site'], field['target']['external'], field['object'], field['offset'])
                    == (1, '__STACKLOW', 2, 0x1294 if linked else 0x1447c), 'Incorrect graphics stack bound')
        if name == 'fast256r':
            calls = [(b['site'], b['target']['external'], b['object'], b['offset'] - start)
                     for b in bindings if b['relative'] and b['target']['external'] != 'memset_']
            require(calls == [(25, '_RMAlloc_', 1, 166), (140, '_RMInterrupt_', 1, 355),
                              (148, '_RMFree_', 1, 311)], 'Changed palette service calls')


def check_link(stage, rekit, image):
    linked = report(rekit, 'omf-candidates', image, stage / 'rtdos.lib', '--min-literal-bytes', '2',
                    '--wlink-map', image.with_suffix('.map'), '--require-clean-map', '--require-all-members')
    check_matches(linked['inputs'][0]['matches'], True)


def verify(stage, rekit, reference, image, controls):
    archive = stage / 'rtdos.lib'
    check_sections(stage, rekit, archive, MEMBERS)
    check_sections(stage, rekit, stage / 'lib386/dos/graph.lib', MEMBERS, [u[2] for u in UNITS])
    if controls:
        compare_controls(stage, rekit, archive, controls)
    tiny = report(rekit, 'omf-candidates', reference, archive, '--members', '1',
                  '--min-literal-bytes', '2', '--target-range', hex(RANGES[0][0] - 0x10000), '6')
    demo = report(rekit, 'omf-candidates', reference, archive, '--members', '2,3', '--compare-providers', image)
    providers = demo['provider_comparison']
    require(providers['equal'] and (providers['external_names'], providers['providers']) == (18, 18),
            'Changed DOS service providers')
    check_matches(tiny['inputs'][0]['matches'] + demo['inputs'][0]['matches'], False)
    check_link(stage, rekit, image)
    return dict(members=len(UNITS), code=sum(r[1] for r in RANGES), absolute=sum(r[2] for r in RANGES),
                relative=sum(r[5] for r in UNITS), publics=sum(map(len, ENTRIES)))
