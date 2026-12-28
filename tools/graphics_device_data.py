"""Bind initialized graphics callback tables from Watcom OMF data objects."""
import re
import struct

from graphics_svga import DATA_BASE, DATA_SIZE, DEVICES, bind_callbacks, bind_devices
from match_objects import read_object
from omf_fixups import read_externals, read_fixups

# These are the external CODE entries previously supplied as gfx_cb_NNNNN.
# The compiler now names them and emits their referring sites in the CGA object.
CGA_EXTERNAL = {
    '_MoveUp_': 0x71e08, '_MoveDown_': 0x71e28,
    '_Move1Left_': 0x71dff, '_Move1Right_': 0x71ded,
    '_Move2Left_': 0x71df6, '_Move2Right_': 0x71de4,
    '_CoRep_': 0x71dd3, '_CoXor_': 0x71dc5, '_CoAnd_': 0x71dca, '_CoOr_': 0x71ddf,
    '_Get1Dot_': 0x71e47, '_Get2Dot_': 0x71e56,
    '_Pix1Zap_': 0x71ebb, '_Pix1Fill_': 0x71ecb, '_Pix1Copy_': 0x71e67, '_Pix1Read_': 0x71e7f,
    '_Pix2Zap_': 0x71f63, '_Pix2Fill_': 0x71f7e, '_Pix2Copy_': 0x71e65, '_Pix2Read_': 0x71e7d,
    '_CGAScanLeft_': 0x72059, '_CGAScan1Right_': 0x72085, '_CGAScan2Right_': 0x720db,
}
CGA_DEVICES = {'__GrCGA_4': 0, '__GrCGA_6': 80, '__TextDevice': 160}
CGA_PRIVATE = {'_CGAInit_': 0, '_NoOp_': 123, '_Setup6_': 124, '_Setup4_': 250, '_TextInit_': 359}
CGA_CODE = tuple(name for name in CGA_PRIVATE if name != '_NoOp_')


def bind_cga_devices(blob):
    # The no-op entry shares the last RET of _CGAInit. It is addressable
    # through all three tables but contributes no additional code bytes.
    private = []
    segments, publics = read_object(blob, local_symbols=private)
    labels = CGA_PRIVATE
    if ([(i, s['name'], s['cls'], len(s['data'])) for i, s in enumerate(segments) if s and s['data']]
            != [(1, 'graph_text', 'CODE', 389), (4, '_DATA', 'DATA', 240)]
            or publics != [(4, pos, name) for name, pos in CGA_DEVICES.items()]
            or private != [(1, pos, name) for name, pos in labels.items()]
            or segments[1]['data'][123] != 0xc3):
        raise ValueError('Unexpected CGA device or entry layout')
    local = set()
    externals = read_externals(blob, local_indices=local)
    if any((name in labels) != (i in local) for i, name in enumerate(externals) if i):
        raise ValueError('CGA callback visibility differs')
    payload = bytearray(segments[4]['data'])
    if any(payload[176:]):
        raise ValueError('Unexpected text device drawing callbacks')
    symbols = CGA_EXTERNAL | {name: 0x70064 + pos for name, pos in labels.items()}
    return bind_callbacks(payload, externals, read_fixups(blob), symbols, 0, 176)


# Other callback names encode original loaded CODE addresses. Raw DATA stores
# CODE-relative offsets, which the LE loader relocates.
TABLES = {
    'grcga.obj': ('graphics cga device tables', 0x16d74, 240, CGA_DEVICES),
    'gfxplnr.obj': ('graphics planar device tables', 0x16ec8, 640, '_graphics_planar_devices'),
    'grsvga.obj': ('graphics Super VGA modes, pages and devices', DATA_BASE, DATA_SIZE, DEVICES),
    'gfxherc.obj': ('graphics hercules device table', 0x16e70, 80, '_graphics_hercules_device'),
}


def bind_table(name, blob):
    """Return file-form DATA and offset-to-loaded-address relocations."""
    if name == 'grcga.obj':
        return bind_cga_devices(blob)
    if name == 'grsvga.obj':
        return bind_devices(blob)
    _, _, size, public = TABLES[name]
    segments, publics = read_object(blob)
    nonempty = [(i, s) for i, s in enumerate(segments) if s and s['data']]
    if (len(nonempty) != 1 or nonempty[0][1]['cls'] != 'DATA'
            or len(nonempty[0][1]['data']) != size):
        raise ValueError(f'{name}: unexpected DATA layout')
    segment, data = nonempty[0]
    if publics != [(segment, 0, public)]:
        raise ValueError(f'{name}: unexpected public layout')
    payload = bytearray(data['data'])
    externals = read_externals(blob)
    targets = {}
    for fix in read_fixups(blob):
        off = fix.offset
        if (fix.segment != segment or fix.width != 4 or fix.location != 9 or fix.relative
                or fix.frame != (1, 2) or fix.target[0] != 2 or fix.displacement
                or off % 4 or off + 4 > size or off in targets
                or not 0 < fix.target[1] < len(externals) or payload[off:off+4] != bytes(4)):
            raise ValueError(f'{name}: unsupported callback fixup at {off:#x}')
        symbol = externals[fix.target[1]]
        match = re.fullmatch(r'gfx_cb_([0-9a-f]{5})_', symbol or '')
        target = int(match[1], 16) if match else 0
        if not 0x10000 <= target < 0x10000 + 414639:
            raise ValueError(f'{name}: unknown callback {symbol}')
        targets[off] = target
        struct.pack_into('<I', payload, off, target - 0x10000)
    return bytes(payload), targets
