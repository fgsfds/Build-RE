"""Verify the complete CRT state archive, its map providers and native LE fields."""
from hashlib import sha256
from pathlib import Path
import re
import sys

from check_library import LEGACY, check_sections, compare_code
from check_runtime_base import bounds
from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from historical_vendor import inventory
from omf_identity import records


# WLIB order, physical CLIB3R 10.0a ordinal and exact C object where shared.
# FCHOP is a MATH387R member, checked against the pinned complete object below.
MEMBERS = (
    ('labs', 265, 'labs'), ('rand', 268, 'randcrt'), ('argcv386', 22, None), ('fchop', None, None),
    ('_8087386', 23, None), ('iob', 167, 'strmdefs'), ('seg386', 205, None),
    ('crwd386', 21, None), ('stinit', 24, None), ('stack386', 207, 'rtstack'),
    ('cinit', 190, 'rtcommon'), ('___argc', 209, None), ('environ', 1, None),
    ('stk386', 15, None), ('errno', 194, 'erraddr'), ('8087cw', 186, '8087cw'),
    ('ini87386', 338, None),
    ('amblksiz', 287, 'amblksiz'), ('nmemneed', 305, 'nmemneed'),
    ('heapmod', 292, None), ('error386', 35, None),
    ('minreal', 296, None), ('heapen', 290, 'dosstate'),
    ('set386', 11, 'rtmemst'), ('gtpid', 349, 'pspsel'), ('remove', 341, 'remove'),
    ('__stos', 56, None),
)
NAMES = tuple(name for name, _, _ in MEMBERS)
# Expected demo address, size, absolute and total FIXUPP operands. Verification only.
CODE = {
    'labs': (0x602c3, 7, 0, 0), 'rand': (0x602ca, 58, 1, 3),
    'fchop': (0x60304, 29, 0, 0), 'crwd386': (0x63414, 1, 0, 0), 'stack386': (0x67006, 9, 1, 1),
    'cinit': (0x67474, 11, 1, 1),
    'stk386': (0x67010, 72, 4, 5),
    'errno': (0x67a09, 12, 2, 2), 'ini87386': (0x6ad8e, 39, 0, 0),
    'nmemneed': (0x656f0, 3, 0, 0), 'error386': (0x6e78e, 19, 0, 1),
    'heapen': (0x6af59, 16, 2, 2), 'set386': (0x61350, 24, 0, 1),
    'gtpid': (0x64b2b, 6, 1, 1),
    'remove': (0x64c52, 5, 0, 1), '__stos': (0x62de0, 163, 0, 0),
}
RANGES = tuple(row[:3] for row in CODE.values())
BSS = {'iob': 4, 'stinit': 4, '___argc': 8, 'errno': 8, 'heapmod': 2, 'minreal': 4}
WASM = {'argcv386', '_8087386', 'seg386', 'crwd386', 'stinit', 'environ', 'stk386',
        'ini87386', 'error386', '__stos'}


def declarations(blob, name, historical):
    """Compare C records, accounting for specific compiler declaration boundaries."""
    result = []
    rows = list(records(blob))
    for row in rows:
        require(not row[-1] or not sum(row) % 256, f'Bad {name} OMF checksum')
        kind, data = row[0], row[3:-1]
        if kind == 0x96 and result and result[-1][0] == kind:
            # WCC386 joins the initial LNAMES and _TEXT records.
            data = result.pop()[1] + data
        result.append((kind, data))
    if name == 'nmalloc' and not historical:
        # The integer-only allocator loads the heap head before rounding with
        # WCC386's default FP model. Check the entire object first. Its model
        # byte is the only declaration difference from the 10.0a member.
        require(sha256(blob).hexdigest() == '8358ccfad1c78cce2bbfee2dd478dc8ed97f2cb1052575334a951e2894ea4525'
                and result[1] == (0x88, b'\x80\x9b3sOp'), 'Unexpected allocator model or object')
        result[1] = (0x88, b'\x80\x9b3sOc')
    if name == 'exit' and not historical and result[17][0] == 0x8c:
        # Under the older WMAKE invocation, WCC386 10.5 flushes the first
        # EXTDEF before the two coincident publics. Only this complete object
        # may join it to the remaining names. Every external index is unchanged.
        require(sha256(blob).hexdigest() == 'b692502e7ea2f345489488f1b7c96d31282990faa0ce5e446f3a5b2b2338350e'
                and result[17] == (0x8c, b'\x12__null_int23_exit_\0')
                and [kind for kind, _ in result[18:21]] == [0x91, 0xb7, 0x8c],
                'Unexpected split exit declaration')
        result[17:21] = [*result[18:20], (0x8c, result[17][1] + result[20][1])]
    if not historical and name == 'segread':
        require(sha256(blob).hexdigest() == '7808b98c0b4831a45fbde6d172b7bdd01794d1bd079733233894a0e23c1d42d2',
                'Unexpected segread object')
    if (historical and name in ('cinit', 'amblksiz')) or (not historical and name == 'segread'):
        # The original cinit and amblksiz, and the rebuilt segread, have
        # an extra zero-length _BSS SEGDEF at the end of DGROUP.
        index = result.index((0x96, b'\x04_BSS'))
        require(result[index:index + 3] == [
            (0x96, b'\x04_BSS'), (0x99, b'\xa9\0\0\0\0\x0a\x04\x01'),
            (0x9a, b'\x05\xff\x02\xff\x03\xff\x04\xff\x05')], f'Unexpected empty segment in {name}')
        result[index:index + 3] = [(0x9a, result[index + 2][1][:-2])]
    return result


def open_header(blob, historical):
    return [(kind, data) for kind, data in declarations(blob, 'open', historical)
            if kind not in (0xa1, 0x9d)]


def check_archive(stage, rekit, controls, crt, *, library_name='rtstate.lib', members=MEMBERS, wasm=WASM):
    library = stage / library_name
    archive = library.read_bytes()
    entries = report(rekit, 'relocs', library, '--members')
    require(tuple(m['name'] for m in entries) == tuple(row[0] for row in members),
            f'Wrong {library_name} physical order')
    if crt:
        vendor = crt.read_bytes()
        require(sha256(vendor).hexdigest() == LEGACY, 'Expected CLIB3R 10.0a')
        original = report(rekit, 'relocs', crt, '--members')
    for member, (name, ordinal, control) in zip(entries, members, strict=True):
        obj = (stage / (name + '.obj')).read_bytes()
        if controls and name == 'set386':
            compare_code(rekit, stage / 'set386.obj', controls / (control + '.obj'))
        elif controls and control:
            require(obj == (controls / (control + '.obj')).read_bytes(), f'Changed exact object {name}')
        start = member['offset']
        packed = archive[start:start + member['size']]
        # WLIB inserts a single checksummed file time just before MODEND.
        stamp, end = list(records(packed))[-2:]
        require(stamp.startswith(b'\x88\x08\x00\xc0\xfeT') and not sum(stamp) % 256
                and end[0] in (0x8a, 0x8b) and packed.endswith(stamp + end)
                and packed[:-len(stamp + end)] + end == obj, f'Changed WLIB member {name}')
        if name == 'fchop':
            math, = [m for m in inventory('math') if m['name'] == name]
            require(sha256(obj).hexdigest() == math['sha256'], 'Changed MATH387R truncation helper')
        elif crt:
            entry = original[ordinal - 1]
            require((entry['ordinal'], entry['name']) == (ordinal, name), f'Wrong CRT member {name}')
            old = vendor[entry['offset']:entry['offset'] + entry['size']]
            if name == 'set386':
                # WCC emits extra empty segments and uses 32-bit data records.
                # Require the original alignment, bytes and __STOSB call.
                check_sections(stage, rekit, crt, ((name, (('_TEXT', 24, 1),)),), (ordinal,))
            elif name == 'open':
                # The 10.5 compiler splits _TEXT at 0x15a/0x207 instead of
                # 0x160/0x215. Compare the contiguous section and its ordered
                # fields at segment offsets, then every other declaration.
                check_sections(stage, rekit, crt, ((name, (('_TEXT', 590, 12),)),), (ordinal,))
                require(open_header(obj, False) == open_header(old, True), 'Changed open declarations')
            elif name in wasm:
                require(obj == old, f'Changed WASM member {name}')
            else:
                require(declarations(obj, name, False) == declarations(old, name, True),
                        f'Changed CRT declarations, payload or fixups in {name}')


def ordinals(names):
    return ','.join(str(i) for i, name in enumerate(NAMES, 1) if name in names)


def placements(stage, rekit, image, digest, *, demo):
    # A single private RET is anchored separately by the FPE callback pointer.
    public = [name for name in CODE if name != 'crwd386']
    options = ['--members', ordinals(public), '--min-literal-bytes', '1']
    layout = ['--wlink-map', stage / 'startup.map', '--require-clean-map', '--require-all-members']
    if demo:
        for name in public:
            address, size, _, _ = CODE[name]
            options.extend(('--target-range', hex(address - 0x10000), str(size)))
    else:
        options.extend(layout)
    lib = stage / 'rtstate.lib'
    trial = report(rekit, 'omf-candidates', image, lib, *options)
    source, = trial['inputs']
    require(trial['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
            and source['counts']['modules'] == len(public), 'Missing CRT state member')
    entries = {}
    calls = {}
    for name, part in zip(public, source['matches'], strict=True):
        address, size, absolute, total = CODE[name]
        pos, = [p for p in part['placements'] if demo or p['wlink']['supported']]
        fields = pos['bindings']
        require(part['member']['name'] == name and part['segment']['size'] == size
                and len(fields) == total and sum(not f['relative'] for f in fields) == absolute
                and (not demo or pos['address'] == address), f'Wrong {name} CODE or fixups')
        entries[name] = pos['address']
        if name in ('set386', 'error386'):
            call, = fields
            require(call['relative'] and call['object'] == 1 and not call['addend'],
                    f'Unexpected runtime call in {name}')
            calls[name] = call['site'], call['target']['external'], call['offset']
    if demo:
        errno_offset = 0x6571d - 0x10000
    else:
        location, = re.findall(r'^0001:([0-9a-fA-F]{8})[+*]?\s+__set_errno_dos_\s*$',
                               (stage / 'startup.map').read_text('ascii'), re.M)
        errno_offset = int(location, 16)
    require(calls == {'set386': (17, '__STOSB', entries['__stos'] - 0x10000),
                      'error386': (9, '__set_errno_dos_', errno_offset)},
            'Changed memory fill or DOS error target')
    # Several zero runs can look like the extender globals. Require the handler
    # aliases to coincide and the pointer to land on the private procedure.
    options = ['--target-range', '0x14468', '65'] if demo else layout
    data = report(rekit, 'omf-candidates', image, lib, '--data', '--object', '2',
                  '--members', ordinals(['crwd386']), *options)
    part, = data['inputs'][0]['matches']
    pos, = [p for p in part['placements'] if demo or p['wlink']['supported']]
    binding, = pos['bindings']
    aliases = [s['name'] for s in part['publics'] if s['offset'] == 61]
    require(part['segment']['size'] == 65 and aliases == ['__FPE_handler', '___FPE_handler']
            and binding['site'] == 61 and binding['object'] == 1 and binding['addend'] == 0
            and binding['target'] == {'segment': 1, 'name': '_TEXT', 'size': 1, 'class': 'CODE'},
            'Wrong DOS extender handler')
    private = report(rekit, 'omf-candidates', image, lib, '--members', ordinals(['crwd386']),
                     '--min-literal-bytes', '1', '--target-range', str(binding['offset']), '1')
    match, = private['inputs'][0]['matches']
    target, = match['placements']
    require(match['literal_bytes'] == 1 and not target['bindings'] and
            (not demo or target['address'] == CODE['crwd386'][0]), 'Wrong private handler')
    entries['crwd386'] = target['address']
    return entries


def check_state(stage, rekit, entries):
    image, link_map = stage / 'startup.exe', stage / 'startup.map'
    storage = report(rekit, 'omf-storage', image, stage / 'rtstate.lib', '--wlink-map', link_map,
                     '--members', ordinals([*BSS, 'seg386']))
    modules = storage['modules']
    actual = {m['module']: sum(r['size'] for r in m['contributions']) for m in modules}
    selector, = [item for m in modules for item in m['absolute']]
    require(actual == dict(BSS, seg386=0) and storage['bss_bytes'] == 30 and not storage['stack_bytes']
            and (selector['symbol'], selector['object'], selector['offset']) == ('__DOSseg__', 0, 0x1234),
            'Wrong BSS ownership or DOS selector')
    text = link_map.read_text('ascii')

    def symbol(name, obj=1):
        value, = re.findall(rf'^000{obj}:([0-9a-fA-F]{{8}})[+*]?\s+{re.escape(name)}\s*$', text, re.M)
        return int(value, 16)

    start, _, _, _ = bounds(link_map)
    # WLINK places the five XI entries and the sole YI entry in this order.
    callbacks = [symbol('__Init_Argv_'), symbol('__chk8087_'), symbol('__InitFiles_'),
                 symbol('__setenvp_'), entries['stk386'] - 0x10000, symbol('__full_io_exit_')]
    expected = {start + 6 * i + 2: (1, target) for i, target in enumerate(callbacks)}
    expected[symbol('___iob', 2) + 525] = (2, symbol('___OpenStreams', 2))
    expected[symbol('__FPE_handler', 2)] = (1, entries['crwd386'] - 0x10000)
    sites = {r['object_offset']: (r['target']['object'], r['target']['offset'])
             for r in report(rekit, 'relocs', image) if r['object'] == 2 and r['kind'] == 'LE:7'
             and not r['addend'] and r['object_offset'] in expected}
    require(len(expected) == 8 and sites == expected, 'Wrong native startup DATA relocations')


def verify(stage, rekit, demo, controls, digest, crt):
    check_archive(stage, rekit, controls, crt)
    linked = placements(stage, rekit, stage / 'startup.exe', digest, demo=False)
    check_state(stage, rekit, linked)
    return dict(linked=linked, demo=placements(stage, rekit, demo, digest, demo=True),
                code=474, absolute=12, relative=6, initialized_bytes=682, initialized_fields=8,
                bss_bytes=30, absolute_publics=1)
