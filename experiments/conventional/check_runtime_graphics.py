"""Check source-built GRAPH members, private line calls and device callbacks."""
from check_library import check_sections
from verify import DEMO, report, require


# Physical WLIB order. The trial linker pulls outtextr first.
MEMBERS = (('svgainfo', (('graph_text', 920, 20), ('CONST', 27, 0))),
           ('grsvga', (('graph_text', 1779, 85), ('_DATA', 580, 112))),
           ('setrows', (('graph_text', 1383, 50),)),
           ('outtext', (('graph_text', 686, 52),)),
           ('gclipwr', (('graph_text', 417, 16),)),
           ('gspan', (('graph_text', 251, 17),)),
           ('gclrect', (('graph_text', 713, 27),)),
           ('txtchr', (('graph_text', 559, 30),)),
           ('txtscrl', (('graph_text', 986, 54),)),
           ('txtpos', (('graph_text', 202, 21),)),
           ('txtcolor', (('graph_text', 134, 12),)),
           ('txtwind', (('graph_text', 177, 15),)),
           ('txtclear', (('graph_text', 602, 50),)),
           ('txtcurs', (('graph_text', 18, 2),)),
           ('gkernel', (('graph_text', 448, 2),)))
RANGES = ((0x72ed2, 920, 17), (0x70744, 1779, 73), (0x70e37, 1383, 39),
          (0x6e912, 686, 35), (0x71c23, 417, 9), (0x735c4, 251, 16), (0x736bf, 713, 17),
          (0x6f9a9, 559, 25), (0x6f5cf, 986, 44), (0x6ebc0, 202, 17),
          (0x6f22c, 134, 9), (0x6f2b2, 177, 12), (0x6f363, 602, 32), (0x6f5bd, 18, 2),
          (0x73988, 448, 1))
MODULE_NAMES = {'gclipwr': 'l1liner', 'gspan': 'l1fillr', 'gclrect': 'l1clipr',
                'txtchr': 'putcharr', 'txtscrl': 'scrollwr', 'txtpos': 'textposr',
                'txtcolor': 'textcolr', 'txtwind': 'textwindr',
                'txtclear': 'clearscrr', 'txtcurs': 'dispcursr', 'gkernel': 'l0drwlinr'}
PROVIDERS = ('outtextr', 'textposr', 'textcolr', 'textwindr', 'clearscrr',
             'dispcursr', 'scrollwr', 'putcharr', 'grsvgar', 'setrowsr',
             'l1liner', 'svgainfor', 'l1fillr', 'l1clipr', 'l0drwlinr')


def check_device(code, data, demo):
    """The driver exports only DATA. Require the private references in both directions."""
    body, = code['placements']
    table, = data['placements']
    require(code['member'] == data['member'] and code['sha256'] == data['sha256'] and
            (data['segment']['name'], data['segment']['size'], data['literal_bytes']) == ('_DATA', 580, 132)
            and len(table['bindings']) == 112 and (not demo or table['address'] == 0x97148),
            'Changed Super VGA device data')
    for part, peer, obj in ((body, table, 2), (table, body, 1)):
        companion, = part['companions']
        require((companion['status'], companion['input'], companion['object'], companion['offset']) ==
                ('matched_segment', obj, obj, peer['offset']), 'Missing direct Super VGA segment link')
    private = {p['name']: (p['segment'], p['offset']) for p in code['publics'] if p['local']}
    bases = {code['segment']['segment']: (1, body['offset']), data['segment']['segment']: (2, table['offset'])}
    for pos, count in ((body, 5), (table, 22)):
        local = [b for b in pos['bindings'] if b['target'].get('local')]
        require(len(local) == count, 'Changed private Super VGA reference count')
        for b in local:
            segment, delta = private[b['target']['external']]
            obj, start = bases[segment]
            require((b['object'], b['offset']) == (obj, start + delta + b['addend']),
                    'Changed private Super VGA destination')
    require(all(b['object'] == 1 and not b['relative'] for b in table['bindings']),
            'Device callbacks must point to CODE')


def verify(stage, rekit, reference, controls, digest, *, control=None):
    archive = stage / 'rtgraph.lib'
    image = stage / 'front.exe'
    link = stage / 'front.map'
    check_sections(stage, rekit, archive, MEMBERS)
    # The pinned 10.0a library is already present for the remaining providers.
    check_sections(stage, rekit, stage / 'lib386/dos/graph.lib', MEMBERS,
                   (50, 54, 104, 116, 124, 71, 130, 111, 107, 95, 96, 94, 153, 147, 73))
    if controls:
        for name, _ in MEMBERS:
            obj = name + '.obj'
            require((stage / obj).read_bytes() == (controls / obj).read_bytes(), f'Changed exact object {obj}')
    if control:
        diff = report(rekit, 'le-summary', image, '--compare', control)['comparison']
        require(diff['identical'], 'Changed front end relative to 10.0a GRAPH')

    def placements(file, demo):
        opts = (['--compare-providers', image] if demo else
                ['--wlink-map', link, '--require-clean-map', '--require-all-members'])
        proof = report(rekit, 'omf-candidates', file, archive, '--with-data-members', '2', '_DATA', '2',
                       archive, '--peer-companions', *opts)
        code, data = proof['inputs']
        require(proof['image_sha256'] == (DEMO if demo else digest) and not proof['correlations']['conflicts']
                and code['sha256'] == data['sha256'] and data['selected_members'] == [2],
                'Changed graphics inputs or conflicting claims')
        for source, n in ((code, len(MEMBERS)), (data, 1)):
            counts = source['counts']
            require(not source['skipped'] and counts['archive_members'] == len(MEMBERS) and
                    counts['modules'] == counts['compared'] == counts['placements'] == n,
                    'Incomplete GRAPH coverage')
        addresses = {}
        for index, (member, span, match) in enumerate(zip(MEMBERS, RANGES, code['matches'], strict=True), 1):
            name, sections = member
            address, size, sites = span
            fields = sections[0][2]
            pos, = match['placements']
            module = MODULE_NAMES.get(name, name + 'r')
            require((match['member']['ordinal'], match['member']['name']) == (index, module)
                    and (match['segment']['name'], match['segment']['size']) == ('graph_text', size)
                    and match['literal_bytes'] == size - 4 * fields and len(pos['bindings']) == fields
                    and sum(not b['relative'] for b in pos['bindings']) == sites,
                    f'Changed graphics CODE or fixups for {name}')
            addresses[name] = pos['address']
            if demo:
                require(pos['address'] == address, f'Wrong {name} demo address')
            if name == 'svgainfo':
                pool, = pos['companions']
                require((pool['status'], pool['object'], pool['segment']['name'], pool['segment']['size']) ==
                        ('bytes_equal', 2, 'CONST', 27), 'Changed adapter constants')
            elif name == 'grsvga':
                device, = data['matches']
                check_device(match, device, demo)
            else:
                require(not pos['companions'], f'Unexpected companion for {name}')
            if module == 'l1liner':
                private = [(p['name'], p['offset']) for p in match['publics'] if p['local']]
                calls = [(b['site'], b['target']['external'], b['relative'], b['object'], b['offset'] - pos['offset'])
                         for b in pos['bindings'] if b['target'].get('local')]
                require(private == [('_L0Line_', 236)] and
                        calls == [(site, '_L0Line_', True, 1, 236) for site in (59, 217)],
                        'Both line wrappers must call their own private dispatcher')
            elif module == 'l0drwlinr':
                stack, status = (0x61b86, 0x16c66) if demo else (0xa1b6, 0x87e)
                require([(b['site'], b['relative'], b['target']['external'], b['object'], b['offset'])
                         for b in pos['bindings']] == [(79, True, '_GetStackLow_', 1, stack),
                                                       (101, False, '__ErrorStatus', 2, status)],
                        'Line buffer must use the stack bound and graphics error word')
            elif module == 'dispcursr':
                # Several GRAPH state swaps use this instruction sequence.
                # Both references must select the actual cursor state word.
                cursor = 0x16c74 if demo else 0x88c
                require([(b['site'], b['target']['external'], b['object'], b['offset'])
                         for b in pos['bindings']] == [(5, '__CursState', 2, cursor),
                                                       (12, '__CursState', 2, cursor)],
                        'Cursor state provider changed')
            elif module == 'clearscrr':
                internal = [(b['site'], b['target']['external'], b['object'], b['offset'] - pos['offset'])
                            for b in pos['bindings'] if b['relative'] and b['target']['external'] in
                            ('_GrClear_', '_L2clearscreen_', '_TxtClear_')]
                require(internal == [(56, '_GrClear_', 1, 329), (180, '_GrClear_', 1, 329),
                                     (229, '_L2clearscreen_', 1, 0), (304, '_TxtClear_', 1, 423)],
                        'Changed screen clear dispatch')
            elif module == 'scrollwr':
                private = [(p['name'], p['offset']) for p in match['publics'] if p['local']]
                calls = [(b['site'], b['target']['external'], b['target']['local'], b['object'],
                          b['offset'] - pos['offset'] if b['target']['local'] else None)
                         for b in pos['bindings'] if b['relative']]
                require(private == [('GrShift_', 455), ('TxtShift_', 760)] and
                        calls == [(134, 'TxtShift_', True, 1, 760), (178, '_TxtClear_', False, 1, None),
                                  (394, 'GrShift_', True, 1, 455), (445, '_GrClear_', False, 1, None),
                                  (478, '_RowLen_', False, 1, None), (496, '_GetStackLow_', False, 1, None),
                                  (545, '_setplotaction_', False, 1, None), (553, '_StartDevice_', False, 1, None),
                                  (740, '_ResetDevice_', False, 1, None), (749, '_setplotaction_', False, 1, None)],
                        'Changed scroll helpers, row measurement or device calls')
            elif module == 'putcharr':
                calls = [(b['site'], b['target']['external']) for b in pos['bindings'] if b['relative']]
                require(calls == [(277, '_setplotaction_'), (313, '_GrClear_'), (318, '_StartDevice_'),
                                  (520, '_ResetDevice_'), (549, '_setplotaction_')],
                        'Changed graphics text device calls')
            elif module == 'l1fillr':
                calls = [(b['site'], b['target']['external'], b['object'], b['offset'])
                         for b in pos['bindings'] if b['relative']]
                require(calls == [(245, '_L1Fill_', 1, pos['offset'])],
                        'Clipped spans must call the fill entry in their own member')
            elif module == 'l1clipr':
                private = [(p['name'], p['offset']) for p in match['publics'] if p['local']]
                calls = {b['site']: (b['target']['external'], b['target']['local'], b['object'],
                                     b['offset'] - pos['offset']) for b in pos['bindings'] if b['relative']}
                expected = {site: ('_L1OutCode_', False, 1, 0) for site in (195, 209, 493, 601, 615, 689)}
                expected.update({site: ('line_inter_', True, 1, 68) for site in (353, 482)})
                expected.update({site: ('block_inter_', True, 1, 521) for site in (654, 675)})
                require(private == [('line_inter_', 68), ('block_inter_', 521)] and calls == expected,
                        'Clipping must use its own outcodes and private intersection helpers')
        if demo:
            info = proof['provider_comparison']
            require(info['equal'] and info['control_sha256'] == digest and
                    (info['external_names'], info['providers']) == (128, 127) and
                    [s['references'] for s in info['shared']] == [['_PageCirrus_', '_PageParadise_']],
                    'Changed graphics providers or shared page callbacks')
        else:
            info = proof['wlink_map']
            require(not info['diagnostics'] and
                    (info['public_names'], info['referenced_names'], info['supported_placements']) == (34, 128, 16),
                    'Incomplete graphics map')
        return addresses

    return dict(linked=placements(image, False), demo=placements(reference, True),
                code=sum(n for _, n, _ in RANGES), absolute=sum(n for _, _, n in RANGES),
                relative=sum(s[0][2] for _, s in MEMBERS) - sum(n for _, _, n in RANGES),
                initialized=607, callbacks=112)
