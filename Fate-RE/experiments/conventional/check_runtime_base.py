"""Verify the WASM startup library against complete OMF members and both LE images."""
from hashlib import sha256
from pathlib import Path
import re
import sys

from check_library import LEGACY, check_sections
from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from watcom_assembly import reproduced_members


# Physical order in rtbase.lib, independent of the order of the links.
PROOF = tuple(reproduced_members())
NAMES = tuple(m['member'] for m, _ in PROOF)
RANGES = tuple((int(m['address'], 16), m['size'], p['le_sites']) for m, p in PROOF)
MEMBERS = tuple((m['member'], (('_TEXT', m['size'], m['references']),)) for m, _ in PROOF)


def bounds(link_map):
    """Read the linker-defined registration table boundaries in object two."""
    parts = re.findall(r'^([XY]I[BE]?)\s+DATA\s+DGROUP\s+0002:(\w{8})\s+(\w{8})\s*$',
                       link_map.read_text('ascii'), re.M)
    require([name for name, _, _ in parts] == ['XIB', 'XI', 'XIE', 'YIB', 'YI', 'YIE'],
            'Unexpected initializer segments')
    values = [(int(addr, 16), int(size, 16)) for _, addr, size in parts]
    begin = values[0][0]
    end = begin + 5 * 6
    require(values == [(begin, 0), (begin, 30), (end, 0), (end, 0), (end, 6), (end + 6, 0)],
            'Wrong registration table sizes or empty boundaries')
    return [begin, end, end, end + 6]


def placements(stage, rekit, file, digest, *, demo):
    options = (['--compare-providers', stage / 'startup.exe'] if demo else
               ['--wlink-map', stage / 'startup.map', '--require-clean-map', '--require-all-members'])
    proof = report(rekit, 'omf-candidates', file, stage / 'rtbase.lib', '--companions', *options)
    source, = proof['inputs']
    counts = source['counts']
    require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
            and counts['modules'] == counts['compared'] == counts['placements'] == len(PROOF)
            and not proof['correlations']['conflicts'], 'Incomplete runtime assembly comparison')
    addresses = {}
    for i, ((member, evidence), part) in enumerate(zip(PROOF, source['matches'], strict=True), 1):
        name, size, fields = member['member'], member['size'], member['references']
        pos, = part['placements']
        require((part['member']['ordinal'], part['member']['name']) == (i, name)
                and (part['segment']['name'], part['segment']['size']) == ('_TEXT', size)
                and [p['name'] for p in part['publics']] == evidence['publics']
                and part['literal_bytes'] == size - 4 * fields and not pos['companions']
                and len(pos['bindings']) == fields
                and sum(not b['relative'] for b in pos['bindings']) == evidence['le_sites'],
                f'Unexpected {name} segment or fields')
        require(pos['address'] == int(member['address'], 16) if demo else pos['wlink']['supported'],
                f'Unverified {name} placement')
        addresses[name] = pos['address']
        if name == 'inirt386':
            expected = [0x199b4, 0x199d8, 0x199d8, 0x199e4] if demo else bounds(stage / 'startup.map')
            require([b['offset'] for b in pos['bindings']] == expected and
                    [b['target']['name'] for b in pos['bindings']] == ['XIB', 'XIE', 'YIB', 'YIE'] and
                    all(b['object'] == 2 and b['frame']['name'] == 'DGROUP' for b in pos['bindings']),
                    'Initializer and finalizer boundaries differ')
        if name == 'find386':
            require([(b['target']['external'], b['object'], b['relative']) for b in pos['bindings']] ==
                    [('__doserror_', 1, True)] * 2 + [('__Extender', 2, False)] * 2,
                    'Wrong DOS error translation or extender selection')
    if demo:
        info = proof['provider_comparison']
        require(info['equal'] and info['control_sha256'] == digest and
                info['external_names'] == info['providers'] == 2, 'Changed DOS search providers')
    else:
        info = proof['wlink_map']
        require(not info['diagnostics'] and
                (info['public_names'], info['referenced_names'], info['supported_placements']) == (7, 2, 3),
                'Incomplete WASM map evidence')
    return addresses


def verify(stage, rekit, demo, digest, crt=None):
    archive = crt.read_bytes() if crt else None
    if archive is not None:
        require(sha256(archive).hexdigest() == LEGACY, 'Expected CLIB3R 10.0a')
    for member, evidence in PROOF:
        name = member['member']
        obj = (stage / (name + '.obj')).read_bytes()
        require(sha256(obj).hexdigest() == evidence['member_sha256'], f'Changed WASM object {name}')
        if archive is not None:
            require(archive.count(obj) == 1, f'No unique complete historical member {name}')
    check_sections(stage, rekit, stage / 'rtbase.lib', MEMBERS)
    return dict(code=719, absolute=6, relative=2,
                linked=placements(stage, rekit, stage / 'startup.exe', digest, demo=False),
                demo=placements(stage, rekit, demo, digest, demo=True))
