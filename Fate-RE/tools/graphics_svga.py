"""Consolidated Watcom GRAPH Super VGA code, devices and page callbacks."""
from match_objects import read_object
from omf_fixups import read_externals, read_fixups

BASE, SIZE, PREFIX, BANK_ENTRY = 0x70744, 1779, 48, 986
DATA_BASE, DATA_SIZE = 0x17148, 580
TABLE = 'compiler-generated jump table'
PARTS = (
    (0, 48, None, TABLE, 12),
    (48, 962, 'SuperVGASetMode_', None, 7),
    (962, 986, None, TABLE, 6),
    (986, 1482, '_SuperVGAInit_', None, 27),
    (1482, 1483, '_NoOp_', None, 0),
    (1483, 1488, '_SVGAReset16_', None, 0),
    (1488, 1490, '_SVGAReset_', None, 0),
    (1490, 1511, '_SetPage_', None, 1),
    (1511, 1593, '_Setup100_', None, 7),
    (1593, 1689, '_Setup128_', None, 7),
    (1689, 1759, '_Setup640_', None, 6),
    (1759, 1770, '_Setup800_', None, 0),
    (1770, 1779, '_Setup1024_', None, 0),
)
CODE_LOCALS = tuple(name for _, _, name, _, _ in PARTS if name)
DEVICES = {'__GrSVGA_' + suffix: 180 + 80*i
           for i, suffix in enumerate(('100', '102', '103', '104', '105'))}

# Existing GRAPH entry points used by the dispatch records. These are
# symbol bindings for the exact build. OMF supplies every site and addend.
EXTERNAL = {
    '_PageVESA_': 0x7286a, '_PageVideo7_': 0x72897,
    '_PageParadise_': 0x72912, '_PageATI_': 0x72936,
    '_PageTseng3_': 0x72963, '_PageTseng4_': 0x72986,
    '_PageOak_': 0x729a9, '_PageTrident_': 0x729cc,
    '_PageChips_': 0x729f2, '_PageGenoa_': 0x72a20,
    '_PageS3_': 0x72a4d, '_PageCirrus_': 0x72912,
    '_MoveUp640_': 0x72aed, '_MoveLeft256_': 0x72abd,
    '_MoveDown640_': 0x72b06, '_MoveRight256_': 0x72ad5,
    '_Rep19_': 0x7276a, '_CoXor_': 0x71dc5,
    '_And19_': 0x72765, '_CoOr_': 0x71ddf,
    '_GetDot19_': 0x72784, '_Zap256_': 0x72b82,
    '_Fill256_': 0x72bb3, '_PixCopy256_': 0x72beb,
    '_PixRead256_': 0x72c23, '_ScanLeft256_': 0x72c59,
    '_ScanRight256_': 0x72c87, '_EGASet_': 0x704d6,
    '_EGAReset_': 0x70508, '_MoveUp100_': 0x72a81,
    '_EGAMoveLeft_': 0x72234, '_MoveDown100_': 0x72a86,
    '_EGAMoveRight_': 0x7223b, '_EGARep_': 0x72242,
    '_EGAGetDot_': 0x72271, '_EGAZap_': 0x724d4,
    '_EGAFill_': 0x72547, '_EGAPixCopy_': 0x7231e,
    '_EGAReadRow_': 0x72476, '_EGAScanLeft_': 0x72646,
    '_EGAScanRight_': 0x726f9, '_MoveUp800_': 0x72b1f,
    '_MoveDown800_': 0x72b38, '_MoveUp128_': 0x72a8b,
    '_MoveDown128_': 0x72aa4, '_MoveUp1024_': 0x72b51,
    '_MoveLeft19_': 0x7277f, '_MoveDown1024_': 0x72b6a,
    '_MoveRight19_': 0x72782, '_Zap19_': 0x7279a,
    '_Fill19_': 0x727b8, '_PixCopy19_': 0x727fa,
    '_PixRead19_': 0x72828, '_ScanLeft19_': 0x72831,
    '_ScanRight19_': 0x72854,
}


def _parts(blob):
    """Validate public/private scope and separate the two complete segments."""
    private = []
    segments, publics = read_object(blob, local_symbols=private)
    if ([(i, s['cls'], len(s['data'])) for i, s in enumerate(segments)
         if s and s['data']] != [(1, 'CODE', SIZE), (4, 'DATA', DATA_SIZE)]
            or segments[4]['name'] != '_DATA'
            or publics != [(4, offset, name) for name, offset in DEVICES.items()]):
        raise ValueError('Unexpected Super VGA segment or device layout')
    code = [(1, start, name) for start, _, name, _, _ in PARTS if name]
    if private != [(4, 0, '__SuperVGAModes'), (4, 132, '__VGAPageFunc'), *code]:
        raise ValueError('Unexpected Super VGA private definitions')
    locals_ = set()
    externals = read_externals(blob, local_indices=locals_)
    symbols = {name for _, _, name in private}
    if any((name in symbols) != (i in locals_) for i, name in enumerate(externals) if i):
        raise ValueError('Unexpected Super VGA reference visibility')
    fixups = read_fixups(blob)
    if any(fix.segment not in (1, 4) for fix in fixups):
        raise ValueError('Unexpected Super VGA fixup segment')
    return segments, code, externals, fixups


def code_view(blob):
    segments, code, _, fixups = _parts(blob)
    return segments[:2], code, [f for f in fixups if f.segment == 1]


def bind_devices(blob):
    """Return the mode numbers and all native page and device callbacks."""
    segments, code, externals, fixups = _parts(blob)
    payload = bytearray(segments[4]['data'])
    symbols = EXTERNAL | {name: BASE + offset for _, offset, name in code}
    return bind_callbacks(payload, externals, fixups, symbols, 132, DATA_SIZE)


def bind_callbacks(payload, externals, fixups, symbols, start, end):
    """Bind a complete range of GRAPH function pointers using the object's fixups."""
    targets = {}
    for fix in fixups:
        if fix.segment == 1:
            continue
        off = fix.offset
        if (fix.segment != 4 or fix.width != 4 or fix.location != 9 or fix.relative or fix.frame != (5, None)
                or fix.target[0] != 2 or not 0 < fix.target[1] < len(externals)
                or fix.displacement or off in targets or off % 4 or not start <= off <= end - 4
                or payload[off:off + 4] != bytes(4) or externals[fix.target[1]] not in symbols):
            raise ValueError('Invalid GRAPH callback')
        target = symbols[externals[fix.target[1]]]
        payload[off:off + 4] = (target - 0x10000).to_bytes(4, 'little')
        targets[off] = target
    if list(targets) != list(range(start, end, 4)):
        raise ValueError('Incomplete or reordered GRAPH callbacks')
    return bytes(payload), targets
