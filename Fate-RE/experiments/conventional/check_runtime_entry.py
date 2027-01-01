"""Prove both source-built Watcom startup CODE segments after WLIB and WLINK."""
from hashlib import sha256

from check_library import CLIB105, LEGACY, check_sections
from check_runtime_text import entry_and_bss
from verify import DEMO, report, require

RANGES = ((0x10000, 16, 0), (0x5ff08, 727, 31))
SECTIONS = (('cstrt386', (('_TEXT', 727, 34), ('BEGTEXT', 16, 0), ('_DATA', 8, 0), ('_NULL', 4, 0))),)
# Whole unmodified modules as shipped in CLIB3R, before the new WLIB timestamp.
MEMBERS = {
    LEGACY: (20, 'f00811639bd62bf6b99c4cb9e39fc4583338ce53b619524728b807c11873efb9'),
    CLIB105: (179, '9ca09fa62ddd3ecaa4975e24bd529020f970ed84312692061c95edc9afec4ffb'),
}


def check_order(pos, expected, fields):
    order = pos['fixup_order']
    pages = order['pages']
    require(order['unique_sites'] == 31 and [p['fields'] for p in pages] == fields
            and all(p['compatible'] == [expected] and not p['interleaved'] for p in pages),
            'Changed startup LE order')
    blocks = {}
    for page in pages:
        for b in page['blocks']:
            key = b['start'], b['size']
            blocks[key] = blocks.get(key, 0) + b['fields']
    require(blocks == {(0, 120): 1, (120, 371): 18, (491, 236): 12},
            'Changed startup LEDATA boundaries')


def verify(stage, rekit, reference, key, digest, control=None, *, trial='menus', clib=None):
    image, archive = stage / (trial + '.exe'), stage / 'rtentry.lib'
    ordinal, expected = MEMBERS[key]
    obj = stage / 'cstrt386.obj'
    require(sha256(obj.read_bytes()).hexdigest() == expected, 'Changed WASM startup object')
    crt = clib if clib is not None else stage / 'lib386/dos/clib3r.lib'
    original = report(rekit, 'omf-candidates', image, crt, '--members', str(ordinal), '--segment', '_TEXT')
    member, = original['inputs'][0]['matches']
    require(member['sha256'] == expected and member['member']['name'] == 'cstrt386'
            and member['member']['size'] == 1867, 'Changed CLIB3R startup member')
    check_sections(stage, rekit, archive, SECTIONS)
    if control:
        require(control.read_bytes() == image.read_bytes(), 'Changed vendor startup control image')

    def placement(exe, demo):
        opts = (['--compare-providers', image] if demo else
                ['--wlink-map', stage / (trial + '.map'), '--wlink-bss-bounds',
                 '--require-clean-map', '--require-all-members'])
        proof = report(rekit, 'omf-candidates', exe, archive, '--all-code', '--fixup-order', *opts)
        source, = proof['inputs']
        text, trap = source['matches']
        start, = text['placements']
        base, = trap['placements']
        require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
                and source['counts']['archive_members'] == 1
                and text['member'] == trap['member'] and text['member']['name'] == 'cstrt386'
                and (text['segment']['name'], text['literal_bytes'], len(start['bindings'])) == ('_TEXT', 591, 34)
                and (trap['segment']['name'], trap['literal_bytes'], base['offset']) == ('BEGTEXT', 16, 0)
                and not base['bindings'], 'Unexpected startup CODE coverage')
        if demo:
            comparison = proof['provider_comparison']
            require(comparison['equal'] and comparison['control_sha256'] == digest
                    and comparison['external_names'] == comparison['providers'] == 19
                    and (base['address'], start['address']) == (RANGES[0][0], RANGES[1][0]),
                    'Changed demo startup placement or providers')
            entry_and_bss(exe, text, 0x199e4, 0x2892f4)
        else:
            info = proof['wlink_map']
            bounds = info['bss_bounds']
            require(not info['diagnostics'] and not info['unsupported_inputs']
                    and (info['supported_placements'], info['public_names'], info['referenced_names']) == (2, 5, 19)
                    and bounds['object'] == 2 and bounds['verified'] == ['_edata', '_end'],
                    'Missing startup providers or linker-generated BSS bounds')
            entry_and_bss(exe, text, bounds['start'], bounds['end'])
        split = [4, 27] if trial == 'group' else [31]
        check_order(start, 'reverse_within_blocks' if key == LEGACY else 'input', [8, 23] if demo else split)
        return start['address']

    # Only the earlier banner and TI alignment belong to the demo.
    return dict(member=ordinal, object_sha256=expected, code=743, absolute=31, relative=3,
                linked=placement(image, False), demo=placement(reference, True) if key == LEGACY else None)
