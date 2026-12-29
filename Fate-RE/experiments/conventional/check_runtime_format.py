"""Verify the three source-built CLIB3R formatting members in the front-end trial."""
from hashlib import sha256
import re

from check_library import LEGACY, check_sections
from verify import DEMO, report, require


# Physical WLIB order. The DOS object filenames differ from the OMF module names.
MEMBERS = (('fmtsp', (('_TEXT', 67, 2),)), ('printfmt', (('_TEXT', 40, 2),)),
           ('prtf', (('_TEXT', 2554, 20),)))
NAMES = ('sprintf', 'vsprintf', 'prtf')
RANGES = ((0x601e0, 67, 1), (0x62eb7, 40, 1), (0x635bb, 2554, 1))
CONTROL105 = '12d0c06606cbfc18d2909899122ba57e637f4071078a3cd24ed46ea2dd4cec46'


def check_fields(name, part, position, engine):
    """Resolve each private name within its own module, including both mem_putc copies."""
    local = {p['name']: p['offset'] for p in part['publics'] if p['local']}
    calls = set()
    for field in position['bindings']:
        target = field['target']
        symbol = target['external']
        require(not field['addend'] and field['frame'] == 'target', 'Changed printf frame or addend')
        require(field['object'] == (2 if symbol == '___EFG_printf' else 1),
                'Wrong printf target object')
        if target['local']:
            require(symbol in local and field['offset'] == position['offset'] + local[symbol],
                    f'Private {name} entry outside its member')
            calls.add(symbol)
        if name == 'prtf':
            require(field['relative'] == (symbol != '___EFG_printf'), 'Unexpected printf callback kind')
        elif field['relative']:
            require(symbol == '__prtf_' and field['offset'] == engine, 'Wrong string formatting engine')
        else:
            require(symbol == 'mem_putc_' and target['local'] and local[symbol] == 0,
                    'Wrong memory writer')
    require(calls == local.keys() and len(local) == (9 if name == 'prtf' else 1),
            f'Unverified private {name} entry')


def placements(stage, rekit, file, digest, *, demo):
    options = (['--compare-providers', stage / 'front.exe'] if demo else
               ['--wlink-map', stage / 'front.map', '--require-clean-map', '--require-all-members'])
    proof = report(rekit, 'omf-candidates', file, stage / 'rtprint.lib', '--companions', *options)
    source, = proof['inputs']
    counts = source['counts']
    require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
            and counts['modules'] == counts['compared'] == counts['placements'] == len(MEMBERS)
            and not proof['correlations']['conflicts'], 'Incomplete formatting member comparison')
    addresses = {}
    engine = source['matches'][-1]['placements'][0]['offset']
    for i, (name, member, section, part) in enumerate(
            zip(NAMES, MEMBERS, RANGES, source['matches'], strict=True), 1):
        position, = part['placements']
        address, size, sites = section
        fields = member[1][0][2]
        require((part['member']['ordinal'], part['member']['name']) == (i, name)
                and (part['segment']['name'], part['segment']['size']) == ('_TEXT', size)
                and part['literal_bytes'] == size - 4 * fields and not position['companions']
                and len(position['bindings']) == fields
                and sum(not b['relative'] for b in position['bindings']) == sites,
                f'Changed {name} member or field counts')
        if demo:
            require(position['address'] == address, f'Wrong {name} demo address')
        else:
            require(position['wlink']['supported'], f'Missing {name} map evidence')
        check_fields(name, part, position, engine)
        addresses[name] = position['address']
    if demo:
        info = proof['provider_comparison']
        require(info['equal'] and info['control_sha256'] == digest and
                info['external_names'] == info['providers'] == 6, 'Changed printf providers')
    else:
        info = proof['wlink_map']
        require(not info['diagnostics'] and
                (info['public_names'], info['referenced_names'], info['supported_placements']) == (3, 6, 3),
                'Incomplete printf map')
    return addresses


def verify(stage, rekit, reference, controls, runtime, digest, *, crt=None, control=None):
    image = stage / 'front.exe'
    link = (stage / 'front.map').read_text('ascii')
    names = re.findall(r'^Module: .*?rtprint\.lib\(([^)]+)\)', link, re.M | re.I)
    require(names == ['vsprintf', 'sprintf', 'prtf'], 'Changed formatting member selection')
    check_sections(stage, rekit, stage / 'rtprint.lib', MEMBERS)
    if controls:
        for name, _ in MEMBERS:
            obj = name + '.obj'
            require((stage / obj).read_bytes() == (controls / obj).read_bytes(), f'{obj} differs from exact build')
    if crt:
        require(sha256(crt.read_bytes()).hexdigest() == LEGACY, 'Expected 10.0a CLIB3R')
        check_sections(stage, rekit, crt, MEMBERS, (106, 132, 173))
    if control:
        diff = report(rekit, 'le-summary', image, '--compare', control)['comparison']
        if runtime == LEGACY:
            require(diff['identical'], 'Changed front end relative to 10.0a CLIB3R')
        else:
            require(diff['control_sha256'] == CONTROL105 and
                    diff['changed_record_pages'] == [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16] and
                    diff['binding_changes'] == dict(added=795, removed=795, changed=375),
                    'Changed formatting layout relative to bundled CLIB3R')
    return dict(linked=placements(stage, rekit, image, digest, demo=False),
                demo=placements(stage, rekit, reference, digest, demo=True),
                code=sum(n for _, n, _ in RANGES), absolute=3, relative=21)
