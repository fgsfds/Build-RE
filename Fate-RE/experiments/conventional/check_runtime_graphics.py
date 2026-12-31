"""Check source-built GRAPH members, private line calls and device callbacks."""
from hashlib import sha256
from pathlib import Path
import sys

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
# Staged name, historical name and ordinal, demo position, CODE bytes,
# OMF fixups and absolute LE operands. Keep WLIB order separate from load order.
STATE = (
    ('chsize', 'setchsizr', 106, 0x7162c, 31, 2, 2),
    ('txorient', 'settxtorr', 101, 0x7164b, 34, 3, 3),
    ('txpath', 'settxpthr', 103, 0x7166d, 7, 1, 1),
    ('chspace', 'setchspcr', 105, 0x71674, 7, 1, 1),
    ('txalign', 'settxtalr', 102, 0x7167b, 14, 2, 2),
    ('gfxcolor', 'colorr', 150, 0x71a3f, 67, 6, 4),
    ('bkgcolor', 'bkcolorr', 154, 0x6f1b9, 115, 11, 8),
    ('gfxfill', 'fillmaskr', 145, 0x719a1, 158, 9, 9),
    ('oldpal', 'cnvcolorr', 64, 0x718ef, 37, 1, 1),
    ('drawact', 'plotactnr', 113, 0x71914, 141, 11, 10),
    ('gfxblock', 'l1blockr', 131, 0x71a82, 73, 3, 0),
    ('gsetclip', 'clipr', 152, 0x71689, 115, 16, 15),
    ('gfxdev', 'devutilsr', 148, 0x6ffe6, 126, 14, 12),
    ('vpbits', 'imagesizr', 132, 0x71acb, 187, 10, 7),
    ('palrepl', 'remappalr', 108, 0x716fc, 499, 23, 17),
    ('sysmtype', 'sysmtyper', 49, 0x7139e, 654, 12, 4),
)
PALETTE = {'oldpal': (64, 0x17390), 'palrepl': (4, 0x1738c)}
for name, module, _, address, size, fixups, sites in STATE:
    sections = (('graph_text', size, fixups),)
    if name in PALETTE:
        sections += (('_DATA', PALETTE[name][0], 0),)
    MEMBERS += ((name, sections),)
    RANGES += ((address, size, sites),)
    MODULE_NAMES[name] = module

MEMBERS += (('grcga', (('graph_text', 389, 22), ('_DATA', 240, 44))),
            ('setmode', (('graph_text', 193, 7), ('_DATA', 74, 0))))
RANGES += ((0x70064, 389, 18), (0x72136, 193, 5))
DATA_MEMBERS = [i for i, (_, parts) in enumerate(MEMBERS, 1) if any(s[0] == '_DATA' for s in parts)]
# Device table size, address in the demo, private references from CODE and DATA.
DRIVERS = {'grsvga': (580, 0x97148, 5, 22), 'grcga': (240, 0x96d74, 0, 14)}

PROVIDERS = ('outtextr', 'textposr', 'bkcolorr', 'textcolr', 'textwindr', 'clearscrr',
             'dispcursr', 'scrollwr', 'putcharr', 'devutilsr', 'grcgar', 'grsvgar', 'setrowsr', 'sysmtyper',
             'setchsizr', 'settxtorr', 'settxpthr', 'setchspcr', 'settxtalr', 'clipr',
             'remappalr', 'cnvcolorr', 'plotactnr', 'fillmaskr', 'colorr', 'l1blockr',
             'imagesizr', 'l1liner', 'setmoder', 'svgainfor', 'l1fillr', 'l1clipr', 'l0drwlinr')


def check_device(name, code, data, demo):
    """The driver exports only DATA. Require the private references in both directions."""
    body, = code['placements']
    table, = data['placements']
    size, address, code_refs, data_refs = DRIVERS[name]
    callbacks = 44 if name == 'grcga' else 112
    require(code['member'] == data['member'] and code['sha256'] == data['sha256'] and
            (data['segment']['name'], data['segment']['size'], data['literal_bytes']) ==
            ('_DATA', size, size - 4 * callbacks)
            and len(table['bindings']) == callbacks and (not demo or table['address'] == address),
            f'Changed {name} device data')
    for part, peer, obj in ((body, table, 2), (table, body, 1)):
        companion, = part['companions']
        require((companion['status'], companion['input'], companion['object'], companion['offset']) ==
                ('matched_segment', obj, obj, peer['offset']), f'Missing direct {name} segment link')
    private = {p['name']: (p['segment'], p['offset']) for p in code['publics'] if p['local']}
    bases = {code['segment']['segment']: (1, body['offset']), data['segment']['segment']: (2, table['offset'])}
    for pos, count in ((body, code_refs), (table, data_refs)):
        local = [b for b in pos['bindings'] if b['target'].get('local')]
        require(len(local) == count, f'Changed private {name} reference count')
        for b in local:
            segment, delta = private[b['target']['external']]
            obj, start = bases[segment]
            require((b['object'], b['offset']) == (obj, start + delta + b['addend']),
                    f'Changed private {name} destination')
    require(all(b['object'] == 1 and not b['relative'] for b in table['bindings']),
            'Device callbacks must point to CODE')
    if name == 'grcga':
        publics = [(p['name'], p['offset']) for p in data['publics'] if not p['local']]
        require(publics == [('__GrCGA_4', 0), ('__GrCGA_6', 80), ('__TextDevice', 160)] and
                [b['site'] for b in table['bindings']] == list(range(0, 176, 4)),
                'Changed CGA device boundaries or text callback extent')
        require([(b['site'], b['offset'] - body['offset']) for b in table['bindings']
                 if b['target'].get('local')] ==
                [(0, 0), (4, 123), (8, 123), (12, 123), (16, 250),
                 (80, 0), (84, 123), (88, 123), (92, 123), (96, 124),
                 (160, 359), (164, 123), (168, 123), (172, 123)],
                'Changed CGA setup, text initialization or shared no-op callback')


def check_mode(code, data, cga, monitor, demo):
    """Follow both CGA calls through the mode member to the monitor and shared BIOS data."""
    body, = code['placements']
    table, = data['placements']
    device, = cga['placements']
    detect, = monitor['placements']
    link, = body['companions']
    masks = table['offset']
    require(code['member'] == data['member'] and code['sha256'] == data['sha256']
            and (data['segment']['size'], data['literal_bytes']) == (74, 74) and not table['bindings']
            and (link['status'], link['object'], link['offset']) == ('bytes_equal', 2, masks)
            and (not demo or masks == 0x1995c), 'Changed mode masks or no-clear flag')
    names = [(p['name'], p['segment'], p['offset'], p['local']) for p in code['publics']]
    require(names == [('_ModeTable', 4, 0, True), ('_ValidMode_', 1, 0, False),
                      ('_SetMode_', 1, 74, False), ('__NoClear', 4, 72, False)],
            'Changed GRAPH mode entry layout')
    calls = [(b['site'], b['object'], b['offset']) for b in device['bindings']
             if b['relative'] and b['target']['external'] == '_SetMode_']
    require(calls == [(site, 1, body['offset'] + 74) for site in (7, 364)],
            'CGA and text devices must share the same mode setter')
    window = {b['target']['external']: b['offset'] for b in detect['bindings'] if not b['relative']}
    refs = [(b['site'], b['target']['external'], b['target']['local'], b['relative'], b['object'], b['offset'])
            for b in body['bindings']]
    require(refs == [(8, '_SysMonType_', False, True, 1, detect['offset']),
                     (41, '_ModeTable', True, False, 2, masks),
                     (53, '_ModeTable', True, False, 2, masks),
                     (84, '_ValidMode_', False, True, 1, body['offset']),
                     (94, '__BiosOff', False, False, 2, window['__BiosOff']),
                     (100, '__BiosSeg', False, False, 2, window['__BiosSeg']),
                     (141, '__NoClear', False, False, 2, masks + 72)],
            'Changed GRAPH mode dependency or private table reference')


def verify(stage, rekit, reference, controls, digest, *, control=None, watcom95=False):
    archive = stage / 'rtgraph.lib'
    image = stage / 'front.exe'
    link = stage / 'front.map'
    check_sections(stage, rekit, archive, MEMBERS)
    # The pinned 10.0a library is already present for the remaining providers.
    check_sections(stage, rekit, stage / 'lib386/dos/graph.lib', MEMBERS,
                   (50, 54, 104, 116, 124, 71, 130, 111, 107, 95, 96, 94, 153, 147, 73)
                   + tuple(row[2] for row in STATE) + (57, 51))
    # The linker can accept either producer. Identify the 9.5b build by
    # its complete object, including both local entry definitions.
    original, = report(rekit, 'omf-candidates', reference, stage / 'lib386/dos/graph.lib',
                       '--all-code', '--members', '107')['inputs']
    scroll, = original['matches']
    require(scroll['member']['name'] == 'scrollwr' and
            (sha256((stage / 'txtscrl.obj').read_bytes()).hexdigest() == scroll['sha256']) == watcom95,
            'Choose the matching --watcom95 profile for scrollwr')
    if controls:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
        try:
            from omf_identity import content_digest
        finally:
            sys.path.pop(0)
        for name, _ in MEMBERS:
            obj = name + '.obj'
            path = controls / 'wat95' / obj if watcom95 and name == 'txtscrl' else controls / obj
            left, right = (stage / obj).read_bytes(), path.read_bytes()
            # As in grega, WCC386 can flush EXTDEF between two complete names.
            # Both grsvga layouts must preserve the exact ordered OMF content.
            require(left == right or name == 'grsvga' and content_digest(left) == content_digest(right),
                    f'Changed exact object {obj}')
    if control:
        diff = report(rekit, 'le-summary', image, '--compare', control)['comparison']
        require(diff['identical'], 'Changed front end relative to 10.0a GRAPH')

    def placements(file, demo):
        opts = (['--compare-providers', image] if demo else
                ['--wlink-map', link, '--require-clean-map', '--require-all-members'])
        selection = ','.join(map(str, DATA_MEMBERS))
        proof = report(rekit, 'omf-candidates', file, archive, '--with-data-members', '2', '_DATA', selection,
                       archive, '--peer-companions', '--peer-fields', '--min-literal-bytes', '3', *opts)
        code, data = proof['inputs']
        require(proof['image_sha256'] == (DEMO if demo else digest) and not proof['correlations']['conflicts']
                and code['sha256'] == data['sha256'] and data['selected_members'] == DATA_MEMBERS
                and proof['peer_fields']['narrowed'] == 3 and not proof['correlations']['competing_starts'],
                'Changed graphics inputs or conflicting claims')
        for source, n in ((code, len(MEMBERS)), (data, len(DATA_MEMBERS))):
            counts = source['counts']
            require(not source['skipped'] and counts['archive_members'] == len(MEMBERS) and
                    counts['modules'] == counts['compared'] == counts['placements'] == n,
                    'Incomplete GRAPH coverage')
        addresses = {}
        by_module = {m['member']['name']: m for m in code['matches']}
        tables = {m['member']['ordinal']: m for m in data['matches']}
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
            elif name in DRIVERS:
                check_device(name, match, tables[index], demo)
            elif name == 'setmode':
                check_mode(match, tables[index], by_module['grcgar'], by_module['sysmtyper'], demo)
            elif name in PALETTE:
                length, expected = PALETTE[name]
                companion, = pos['companions']
                payload = tables[index]
                placement, = payload['placements']
                require(payload['sha256'] == match['sha256'] and payload['literal_bytes'] == length
                        and not placement['bindings'] and (not demo or placement['offset'] == expected)
                        and (companion['status'], companion['object'], companion['offset'])
                        == ('bytes_equal', 2, placement['offset']), 'Wrong palette companion')
                symbol = '__VGA_Colours' if name == 'oldpal' else '_EGA_Intensity'
                fields = [b for b in pos['bindings'] if b['target'].get('external') == symbol]
                require([b['site'] for b in fields] == ([12] if name == 'oldpal' else [360, 379, 396])
                        and all(b['target']['local'] == (name == 'palrepl') and b['object'] == 2
                                and b['offset'] == placement['offset'] for b in fields),
                        'Wrong local EGA or shared VGA color lookup')
            else:
                require(not pos['companions'], f'Unexpected companion for {name}')
            if name in ('txpath', 'chspace', 'txalign'):
                # Identical instruction bytes need independent field evidence.
                proof_fields = match['peer_fields']
                base = 0x16ca1 if demo else 0x8b9
                require(len(proof_fields['rejected']) == 1 and
                        [(r['member'], r['addend']) for r in proof_fields['evidence']] ==
                        [(16, 6), (16, 8), (17, 0), (17, 2)] and
                        all(b['target'].get('external') == '__TextSettings' and b['object'] == 2
                            and not b['relative'] and b['inferred_base'] == base
                            for b in proof_fields['evidence'] + pos['bindings']),
                        'Short text setter lost its independent data anchors')
            elif module == 'plotactnr':
                refs = [(b['site'], b['offset'] - pos['offset']) for b in pos['bindings'] if b['object'] == 1]
                require(refs == [(0, 39), (4, 45), (8, 51), (12, 57), (35, 0), (64, 16)],
                        'Plot switch or call to the previous action changed')
            elif module == 'sysmtyper':
                private = [(p['name'], p['offset']) for p in match['publics'] if p['local']]
                calls = [(b['site'], b['target']['external'], b['target']['local'],
                          b['offset'] - pos['offset']) for b in pos['bindings'] if b['relative']]
                svga = addresses['svgainfo'] - pos['address']
                require(private == [('DCCEmulate_', 211), ('CheckMONO_', 441), ('CheckCGA_', 570),
                                    ('ChkCursorReg_', 591)] and
                        calls == [(75, 'CheckMONO_', True, 441), (87, 'CheckMONO_', True, 441),
                                  (147, '_SuperVGAType_', False, svga), (172, '_SuperVGAType_', False, svga),
                                  (202, 'DCCEmulate_', True, 211), (370, 'CheckMONO_', True, 441),
                                  (450, 'ChkCursorReg_', True, 591), (576, 'ChkCursorReg_', True, 591)],
                        'Monitor dispatch must use the local probes and the shared SVGA entry')
                fields = [(b['site'], b['target']['external'], b['object'], b['offset'])
                          for b in pos['bindings'] if not b['relative']]
                seg, off = (0x16cf7, 0x16d01) if demo else (0x90f, 0x919)
                require(fields == [(104, '__BiosOff', 2, off), (110, '__BiosSeg', 2, seg),
                                   (307, '__BiosOff', 2, off), (313, '__BiosSeg', 2, seg)],
                        'Monitor paths must read the same BIOS data window')
            elif module == 'remappalr':
                private = [(b['site'], b['target']['external'], b['offset'] - pos['offset'])
                           for b in pos['bindings'] if b['relative'] and b['target'].get('local')]
                require(private == [(62, 'GetPalette_', 432), (73, 'PutPalette_', 219), (123, 'PutPalette_', 219)],
                        'Incorrect private palette dispatch')
            elif module == 'l1liner':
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
                    (info['external_names'], info['providers']) == (170, 169) and
                    [s['references'] for s in info['shared']] == [['_PageCirrus_', '_PageParadise_']],
                    'Changed graphics providers or shared page callbacks')
        else:
            info = proof['wlink_map']
            require(not info['diagnostics'] and
                    (info['public_names'], info['referenced_names'], info['supported_placements']) == (72, 170, 38),
                    'Incomplete graphics map')
        return addresses

    return dict(linked=placements(image, False), demo=placements(reference, True),
                code=sum(n for _, n, _ in RANGES), absolute=sum(n for _, _, n in RANGES),
                relative=sum(s[0][2] for _, s in MEMBERS) - sum(n for _, _, n in RANGES),
                initialized=989, callbacks=156)
