"""Check the source-built process library and the startup link without it."""
from hashlib import sha256
import re

from check_library import LEGACY, check_sections
from check_runtime_files import NAMES as FILES
from check_runtime_life import NAMES as LIFE
from check_runtime_state import NAMES as STATE
from check_runtime_services import ORDER as SERVICES
from verify import DEMO, report, require


# Physical archive order. Each row includes the corresponding CLIB3R 10.0a
# member, demo CODE address, size, absolute sites and total FIXUPP fields.
LAYOUT = (
    ('cenvarg', 214, 0x675f4, 412, 5, 18),
    ('spl', 219, 0x67a15, 30, 1, 2),
    ('splp', 221, 0x64385, 22, 0, 1),
    ('spve', 224, 0x6400f, 886, 11, 50),
    ('spvp', 225, 0x67a33, 14, 1, 2),
    ('spvpe', 226, 0x6e7a1, 305, 1, 14),
    ('system', 227, 0x6025a, 105, 4, 7),
    ('makepath', 235, 0x6792c, 221, 0, 3),
    ('split2', 239, 0x6785e, 205, 0, 3),
    ('enterdb', 272, 0x6e8d2, 38, 1, 1),
    ('save8087', 284, 0x6792b, 1, 0, 0),
    ('getenv', 348, 0x63fb5, 90, 1, 2),
)
RANGES = tuple(row[2:5] for row in LAYOUT)
# Other initialized sections with their demo and startup DATA object offsets.
DATA = {
    'spve': ('CONST', 38, 0, 0x1c24, 0x2c),
    'spvpe': ('CONST', 5, 0, 0x1f18, 0xa8),
    'system': ('CONST', 40, 0, 0x1bfc, 0x04),
    'enterdb': ('_DATA', 1, 0, 0x199a8, 0x13b8),
    'save8087': ('_DATA', 8, 2, 0x17408, 0x1394),
}
MEMBERS = tuple((name, (('_TEXT', size, fields),) + ((DATA[name][:3],) if name in DATA else ()))
                for name, _, _, size, _, fields in LAYOUT)
ORDER = 'system getenv spve splp cenvarg split2 save8087 makepath spl spvp spvpe enterdb'.split()
EXTRA105 = 'mbncnt mbscat mbconv isdbcs mbtype mbsinc strncat strncpy intr inirmsel intxa386'.split()
CONTROL105 = '179e276a47c22c0dbbaf5bceb248c9c4c267dc87b0a185af0c997295d4b2cd2c'


def check_data(name, part, position, demo):
    if name not in DATA:
        require(not position['companions'], f'Unexpected {name} data')
        return
    row, = position['companions']
    section, size, count, original, linked = DATA[name]
    require((row['segment']['name'], row['segment']['size'], row.get('object'), row.get('offset')) ==
            (section, size, 2, original if demo else linked), f'Wrong {name} initialized segment')
    if not count:
        require(row['status'] == 'bytes_equal', f'Changed {name} initialized data')
        return
    # The one-byte local return has many byte matches. Prove both named
    # callbacks and both LE targets, including the private symbol binding.
    require(row['status'] == 'callback_table' and
            [(b['site'], b['object'], b['offset'], b['target'].get('external'), b['target'].get('local'))
             for b in row['bindings']] == [(s, 1, position['offset'], '_do_nothing_', True) for s in (0, 4)]
            and sorted((p['offset'], p['name']) for p in part['publics'] if not p['local']) ==
            [(0, '___Save8087'), (4, '___Rest8087')], 'Wrong private x87 callback or public slots')


def placements(stage, rekit, file, digest, *, demo):
    options = (['--compare-providers', stage / 'startup.exe'] if demo else
               ['--wlink-map', stage / 'startup.map', '--require-clean-map', '--require-all-members'])
    proof = report(rekit, 'omf-candidates', file, stage / 'rtproc.lib', '--companions',
                   '--private-callbacks', '--min-literal-bytes', '1', *options)
    source, = proof['inputs']
    counts = source['counts']
    require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped'] and
            counts['modules'] == counts['compared'] == counts['placements'] == len(LAYOUT)
            and not proof['correlations']['conflicts'], 'Incomplete process library comparison')
    addresses = {}
    for i, (layout, part) in enumerate(zip(LAYOUT, source['matches'], strict=True), 1):
        name, _, address, size, sites, fields = layout
        position, = part['placements']
        require((part['member']['ordinal'], part['member']['name']) == (i, name)
                and (part['segment']['name'], part['segment']['size']) == ('_TEXT', size)
                and part['literal_bytes'] == size - 4 * fields and len(position['bindings']) == fields
                and sum(not b['relative'] for b in position['bindings']) == sites,
                f'Unexpected {name} CODE or relocation counts')
        require(position['address'] == address if demo else position['wlink']['supported'],
                f'Unverified {name} placement')
        check_data(name, part, position, demo)
        addresses[name] = position['address']
    if demo:
        info = proof['provider_comparison']
        require(info['equal'] and info['control_sha256'] == digest and
                (info['external_names'], info['providers']) == (34, 32) and
                sorted(group['references'] for group in info['shared']) ==
                [['_nfree_', 'free_'], ['_nmalloc_', 'malloc_']], 'Changed process providers')
    else:
        info = proof['wlink_map']
        require(not info['diagnostics'] and
                (info['public_names'], info['referenced_names'], info['supported_placements']) == (16, 34, 12),
                'Incomplete process map')
    return addresses


SOURCE_LIBRARIES = ('rtproc', 'rtbase', 'rtstate', 'rtlife', 'rtsvc', 'rtentry', 'rtfile', 'rtcat')


def providers(link_map):
    libraries = '|'.join(('clib3r', 'math387r', 'emu387', 'noemu387') + SOURCE_LIBRARIES)
    return re.findall(rf'^Module: .*?({libraries})\.lib\(([^)]+)\)',
                      link_map.read_text('ascii'), re.I | re.M)


def original_provider(library, name):
    if library == 'rtstate' and name == 'fchop':
        return 'math387r'
    if library in SOURCE_LIBRARIES:
        return 'clib3r'
    return library


def check_control(stage, rekit, runtime, digest):
    legacy = runtime == LEGACY
    control = stage / 'control'
    vendor = providers(control / 'startup.map')
    restored = providers(stage / 'startup.map')
    omitted = [] if legacy else EXTRA105
    cat = (stage / 'rtcat.lib').is_file()
    require([m for lib, m in restored if lib == 'rtproc'] == ORDER
            and [m for lib, m in vendor if lib == 'clib3r' and m in omitted] == omitted
            and [m for lib, m in restored if lib == 'rtbase'] == ['inirt386', 'find386', 'memalloc']
            and tuple(m for lib, m in restored if lib == 'rtstate') == STATE
            and tuple(m for lib, m in restored if lib == 'rtlife') == LIFE
            and [m for lib, m in restored if lib == 'rtsvc'] == SERVICES
            and tuple(m for lib, m in restored if lib == 'rtfile') == FILES
            and [m for lib, m in restored if lib == 'rtcat'] == (['strcat'] if cat else [])
            and [m for lib, m in restored if lib == 'rtentry'] == ['cstrt386']
            and all(lib not in SOURCE_LIBRARIES for lib, _ in vendor)
            and [(lib, m) for lib, m in vendor if not (lib == 'clib3r' and m in omitted)] ==
            [(original_provider(lib, m), m) for lib, m in restored],
            'Changed runtime member selection or order')
    diff = report(rekit, 'le-summary', stage / 'startup.exe', '--compare', control / 'startup.exe')['comparison']
    require(not diff['control_issues'] and diff['control_sha256'] == (digest if legacy else CONTROL105),
            'Unexpected vendor startup image')
    if legacy:
        require(diff['identical'], 'Restored library changed the 10.0a startup link')
    else:
        changes = (dict(added=215, removed=287, changed=295) if cat else
                   dict(added=210, removed=282, changed=299))
        require(diff['changed_record_pages'] == list(range(8)) and diff['binding_changes'] == changes,
                'Unexpected difference from the bundled process library')
    return dict(identical=diff['identical'], omitted=omitted, members=len(vendor))


def verify(stage, rekit, demo, controls, runtime, digest, crt):
    check_sections(stage, rekit, stage / 'rtproc.lib', MEMBERS)
    if controls:
        for name, _ in MEMBERS:
            obj = name + '.obj'
            require((stage / obj).read_bytes() == (controls / obj).read_bytes(), f'{obj} differs from exact build')
    if crt:
        require(sha256(crt.read_bytes()).hexdigest() == LEGACY, 'Expected 10.0a CLIB3R')
        check_sections(stage, rekit, crt, MEMBERS, [row[1] for row in LAYOUT])
    return dict(control=check_control(stage, rekit, runtime, digest),
                linked=placements(stage, rekit, stage / 'startup.exe', digest, demo=False),
                demo=placements(stage, rekit, demo, digest, demo=True),
                code=2329, absolute=25, relative=78, initialized_bytes=92, initialized_fields=2)
