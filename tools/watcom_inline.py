"""Measured subsequences of the 386 DOS and GRAPH inline helpers.

Offsets below are relative to whole library members. Source line numbers refer
to the early Watcom revision in watcom-assembly-evidence.json. Only bytes still
supplied by inline assembly in this particular build can acquire a tag.
"""
from bisect import bisect_right
from hashlib import sha256
import json

from historical_crt import RAW_BIAS

MEMBER_PINS = '5e10f5ad7ae6699a3b6c9152944ef4881a16554a73c5574921df350ca855c33b'
SOURCE_PINS = '9e233cff46fe4de6d6e4a26447691937e4ba835f15938551706d6c9b0e975167'

# Helper name, original pragma file and complete instruction bytes.
HELPERS = {
    '_nTinyAccess': ('watcom/h/tinyio.h', '31c0b443cd21720ff6c302740af6c1017405b000b406f919c96689c189c8'),
    '_nTinyOpen': ('watcom/h/tinyio.h', 'b43dcd21d1d0d1c8'),
    '_nTinyCreate': ('watcom/h/tinyio.h', 'b43ccd21d1d0d1c8'),
    '_TinyClose': ('watcom/h/tinyio.h', 'b43ecd21d1d0d1c8'),
    '_nTinyWrite': ('watcom/h/tinyio.h', 'b440cd21d1d0d1c8'),
    '_nTinyRead': ('watcom/h/tinyio.h', 'b43fcd21d1d0d1c8'),
    '_TinyLSeek': ('watcom/h/tinyio.h', 'b44289d1c1e910cd21663689076636895702d1d0d1c8'),
    '_TinySeek': ('watcom/h/tinyio.h', 'b44289d1c1e910cd2166d1d266d1cac1e2106689c2'),
    '_nTinyDelete': ('watcom/h/tinyio.h', 'b441cd21d1d0d1c8'),
    '_TinyGetDeviceInfo': ('watcom/h/tinyio.h', 'b000b444cd21d1d2d1ca'),
    '_TinySetDeviceInfo': ('watcom/h/tinyio.h', 'b600b001b444cd21d1d2d1ca'),
    '_getvect': ('clib/_dos/c/d_getvec.c', '06cd218cc207'),
    'pharlap_setvect': ('clib/_dos/c/d_setvec.c', '1e8ed988c1b004b425cd211f'),
    'os386_setvect': ('clib/_dos/c/d_setvec.c', '1e8ed9b425cd211f'),
    '_dos': ('clib/conio/c/getch.c', 'cd21'),
    '__sti': ('clib/intel/c/enable.c', 'fb'),
    '_CS': ('clib/intel/c/segread.c', '8cc8'),
    '_DS': ('clib/intel/c/segread.c', '8cd8'),
    '_ES': ('clib/intel/c/segread.c', '8cc0'),
    '_SS': ('clib/intel/c/segread.c', '8cd0'),
    '_FS': ('clib/intel/c/segread.c', '8ce0'),
    '_GS': ('clib/intel/c/segread.c', '8ce8'),
    'movefwd': ('clib/memory/c/memmove.c', '068ec251c1e902f3a55983e103f3a407'),
    'movebwd': ('clib/memory/c/memmove.c', '068ec2fd4e4fd1e966f3a511c9464766f3a407fc'),
    'gorealmode': ('clib/startup/c/hook387.c', 'b430cd21'),
    'int31': ('clib/startup/c/hook387.c', '06cd3119c007'),
    'getcr0': ('clib/startup/c/hook387.c', '0f20c0'),
    'putcr0': ('clib/startup/c/hook387.c', '0f22c0'),
    'getcs': ('clib/startup/c/hook387.c', '8cc8'),
    'int2f': ('clib/startup/c/hook387.c', 'b4facd2f'),
    'IsWindows': ('clib/startup/c/hook387.c', '66b80016cd2f'),
    '__fsave': ('clib/startup/c/chk8087.c', '9bdd309b'),
    '__frstor': ('clib/startup/c/chk8087.c', 'dd209b'),
    '__test8087': ('clib/startup/c/chk8087.c', '2bc050dbe3d93c24588ac4'),
    '__strcpy': ('clib/string/c/strcpy.c', '508a0a880880f90074118a4a0183c20288480183c00280f90075e658'),
    '_wror': ('graphlib/h/rotate.h', '66d3c8'),
    '_rotr_b': ('graphlib/h/rotate.h', '66d2c8'),
    'GetVGAPalette': ('graphlib/c/remappal.c', '55cd105d86cd0fb7c1c1e0088ac6'),
    'DPMIAllocDOSMemory': ('graphlib/c/fast256.c', '66b80001cd3173066629c06629d2c1e0106689d0'),
    'DPMIFreeDOSMemory': ('graphlib/c/fast256.c', '66b80101cd31'),
    'DPMIRealModeInterrupt': ('graphlib/c/fast256.c', '66b80003cd31'),
    'PharlapAlloc': ('graphlib/c/fast256.c', '66b8c025cd2173036629c0'),
    'PharlapFree': ('graphlib/c/fast256.c', '66b8c125cd21'),
    'PharlapRMI': ('graphlib/c/fast256.c', '1e0fa01f66b81125cd211f'),
    '__doalloca': ('hdr/alloca.sp', '29c4'),
}

# Archive identity, current object, historical caller and (offset, helper,
# call lines). Some paths share a tail. In write.c, os_write was inlined
# at four sites. No part of this table is an input to either linker.
CALLS = (
    ('crt/59', 'd_getvec.obj', 'clib/_dos/c/d_getvec.c', (
        (0x029, '_getvect', 63, 65),
    )),
    ('crt/61', 'd_setvec.obj', 'clib/_dos/c/d_setvec.c', (
        (0x013, 'pharlap_setvect', 75),
        (0x021, 'os386_setvect', 77),
    )),
    ('crt/111', 'rtstrcpy.obj', 'clib/string/c/strcpy.c', (
        (0x001, '__strcpy', 137),
    )),
    ('crt/189', 'chk8087.obj', 'clib/startup/c/chk8087.c', (
        (0x000, '__fsave', 150),
        (0x005, '__frstor', 155),
        (0x055, '__test8087', 268),
    )),
    ('crt/191', 'rtcmain.obj', 'clib/startup/c/cmain386.c', (
        (0x01b, '__doalloca', 74),
    )),
    ('crt/196', 'hook387.obj', 'clib/startup/c/hook387.c', (
        (0x009, 'IsWindows', 92),
        (0x01f, 'int2f', 94),
        (0x031, 'int2f', 95),
        (0x04a, 'int2f', 97),
        (0x04e, 'getcs', 98),
        (0x05e, 'int2f', 98),
        (0x07c, 'int31', 105),
        (0x0aa, 'getcr0', 111),
        (0x0b1, 'putcr0', 111),
        (0x0b4, 'gorealmode', 112),
        (0x0d9, 'getcs', 123),
        (0x0e3, 'int2f', 123),
        (0x0ef, 'int2f', 124),
        (0x111, 'getcr0', 129),
        (0x116, 'putcr0', 129),
        (0x119, 'gorealmode', 130),
    )),
    ('crt/253', 'rtmemmv.obj', 'clib/memory/c/memmove.c', (
        (0x01c, 'movebwd', 148),
        (0x038, 'movefwd', 157),
    )),
    ('crt/271', 'rtirq.obj', 'clib/intel/c/enable.c', (
        (0x000, '__sti', 41),
    )),
    ('crt/285', 'segread.obj', 'clib/intel/c/segread.c', (
        (0x003, '_CS', 52),
        (0x009, '_DS', 53),
        (0x00f, '_ES', 54),
        (0x014, '_SS', 55),
        (0x01a, '_FS', 57),
        (0x020, '_GS', 58),
    )),
    ('crt/311', 'cldesc.obj', 'clib/handleio/c/_clse.c', (
        (0x006, '_TinyClose', 54),
    )),
    ('crt/323', 'rtlseek.obj', 'clib/handleio/c/lseek.c', (
        (0x00d, '_TinyLSeek', 82),
    )),
    ('crt/324', 'rtopen.obj', 'clib/handleio/c/open.c', (
        (0x054, '_nTinyOpen', 110),
        (0x091, '_TinyClose', 141),
        (0x0ba, '_nTinyWrite', 145),
        (0x0cc, '_TinyClose', 147),
        (0x129, '_nTinyCreate', 194),
        (0x13d, '_TinyClose', 211),
        (0x158, '_nTinyOpen', 218),
        (0x20b, '_TinyGetDeviceInfo', 275),
        (0x231, '_TinySetDeviceInfo', 279),
    )),
    ('crt/328', 'rawread.obj', 'clib/handleio/c/qread.c', (
        (0x005, '_nTinyRead', 123),
    )),
    ('crt/329', 'dwrite.obj', 'clib/handleio/c/qwrit.c', (
        (0x01d, '_TinySeek', 129),
        (0x04b, '_nTinyWrite', 164),
    )),
    ('crt/330', 'rtread.obj', 'clib/handleio/c/read.c', (
        (0x043, '_nTinyRead', 126),
        (0x07b, '_nTinyRead', 162),
    )),
    ('crt/336', 'dosunlnk.obj', 'clib/handleio/c/unlnk.c', (
        (0x003, '_nTinyDelete', 54),
    )),
    ('crt/337', 'rtwrite.obj', 'clib/handleio/c/write.c', (
        (0x044, '_TinySeek', 362),
        (0x07f, '_nTinyWrite', 277, 386),
        (0x0d9, '__doalloca', 398),
        (0x111, '_nTinyWrite', 277, 406),
        (0x16b, '_nTinyWrite', 277, 418),
        (0x19d, '_nTinyWrite', 277, 427),
    )),
    ('crt/339', 'dosacc.obj', 'clib/file/c/accss.c', (
        (0x006, '_nTinyAccess', 59),
    )),
    ('crt/350', 'isatty.obj', 'clib/environ/c/isatt.c', (
        (0x005, '_TinyGetDeviceInfo', 52),
    )),
    ('crt/372', 'rtgetch.obj', 'clib/conio/c/getch.c', (
        (0x014, '_dos', 59),
    )),
    ('crt/373', 'conread.obj', 'clib/conio/c/gtche.c', (
        (0x014, '_dos', 59),
    )),
    ('graphics/53', 'vgapix.obj', 'graphlib/c/grvga.c', (
        (0x0ed, '_rotr_b', 125),
        (0x102, '_rotr_b', 126),
    )),
    ('graphics/55', 'vgapix.obj', 'graphlib/c/grhgc.c', (
        (0x12d, '_wror', 141),
        (0x16d, '_rotr_b', 146),
        (0x183, '_rotr_b', 147),
    )),
    ('graphics/57', 'grcga.obj', 'graphlib/c/grcga.c', (
        (0x0d4, '_rotr_b', 108),
        (0x0ea, '_rotr_b', 109, 132),
        (0x156, '_rotr_b', 131),
    )),
    ('graphics/62', 'gfxdos.obj', 'graphlib/c/fast256.c', (
        (0x0c1, 'DPMIAllocDOSMemory', 235),
        (0x108, 'PharlapAlloc', 244),
        (0x14c, 'DPMIFreeDOSMemory', 263),
        (0x159, 'PharlapFree', 265),
    )),
    ('graphics/62', 'upal.obj', 'graphlib/c/fast256.c', (
        (0x1bc, 'DPMIRealModeInterrupt', 286),
        (0x201, 'PharlapRMI', 294),
    )),
    ('graphics/73', 'gkernel.obj', 'graphlib/c/l0drwlin.c', (
        (0x075, '__doalloca', 114),
    )),
    ('graphics/107', 'txtscrl.obj', 'graphlib/c/scrollw.c', (
        (0x216, '__doalloca', 208),
    )),
    ('graphics/108', 'palrepl.obj', 'graphlib/c/remappal.c', (
        (0x1d9, 'GetVGAPalette', 361),
    )),
)


def member_rows(history):
    keys = {key for key, *_ in CALLS}
    rows = {}
    pins = []
    for row in history['members']:
        key = row['package'] + '/' + str(row['ordinal'])
        if key in keys and row['status'] == 'candidate':
            rows[key] = row
            pins.append([row[k] for k in ('package', 'ordinal', 'member', 'member_sha256',
                                          'address', 'size', 'references')])
    digest = sha256(json.dumps(sorted(pins), separators=(',', ':')).encode()).hexdigest()
    if keys != rows.keys() or digest != MEMBER_PINS:
        raise ValueError('Watcom inline member evidence differs')
    return rows


def helper_sites(history, image):
    """Require the complete helper, including arguments already supplied by C."""
    members = member_rows(history)
    sites = []
    for key, obj, _, calls in CALLS:
        member = members[key]
        base = int(member['address'], 16) + RAW_BIAS
        for offset, name, *_ in calls:
            start = base + offset
            data = bytes.fromhex(HELPERS[name][1])
            end = start + len(data)
            if not data or start < base or end > base + member['size'] or image[start:end] != data:
                raise ValueError(f'Changed Watcom helper {name} at {start:#x}')
            sites.append((start, end, key, obj, name))
    sites.sort()
    if any(a[1] > b[0] for a, b in zip(sites, sites[1:])):
        raise ValueError('Overlapping Watcom inline helpers')
    return sites


def partition(rows, sites):
    """Split adjacent helpers and exclude any compiler-generated or unrelated bytes."""
    starts = [site[0] for site in sites]
    for row in rows:
        if row['region'] != 'CODE' or row['implementation'] != 'inline assembly':
            yield row
            continue
        lo = int(row['raw_offset'], 16)
        end = lo + row['bytes']
        i = max(0, bisect_right(starts, lo) - 1)
        while i < len(sites) and sites[i][0] < end:
            start, stop, key, obj, name = sites[i]
            i += 1
            if stop <= lo:
                continue
            if (row.get('object') != obj or row.get('alternatives') != [key]
                    or row.get('evidence') != 'OMF comparison' or row.get('historical_assembly')):
                raise ValueError(f'Unexpected Watcom inline owner at {lo:#x}')
            if lo < start:
                yield dict(row, raw_offset=hex(lo), bytes=start-lo)
                lo = start
            hi = min(end, stop)
            yield dict(row, raw_offset=hex(lo), bytes=hi-lo, historical_assembly=True,
                       historical_helper=name)
            lo = hi
        if lo < end:
            yield dict(row, raw_offset=hex(lo), bytes=end-lo)
