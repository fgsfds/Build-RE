"""Bind initialized graphics callback tables from Watcom OMF data objects."""
from graphics_svga import DATA_BASE, DATA_SIZE, DEVICES, EXTERNAL, bind_callbacks, bind_devices
from match_objects import read_object
from omf_fixups import read_externals, read_fixups

# External CODE used by the CGA and other monochrome drivers.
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


# Driver-local entries include an address-taken return shared by the
# initializer and _NoOp. Only the initializer owns that byte of CODE.
# Entries in EGA_PUBLIC are also called from other drivers.
EGA_PUBLIC = {'_EGASet_', '_EGASetEO_', '_EGAReset_', '_EGASetup80_'}
DRIVERS = {
    'grcga': (0x70064, 389, CGA_PRIVATE),
    'grhgc': (0x701e9, 403, {
        'GraphicsMode_': 0, '_HercInit_': 170, '_NoOp_': 274, '_HercSetup_': 275,
    }),
    'grega': (0x7037c, 635, {
        '_EGAInit_': 0, '_NoOp_': 345, '_EGASet_': 346, '_EGASetEO_': 383,
        '_EGAReset_': 396, '_EGAResetEO_': 432, '_EGASetup40_': 445,
        '_EGASetup80_': 530, '_EGASetupMono_': 542,
    }),
    'grvga': (0x705f7, 333, {
        '_VGAInit_': 0, '_NoOp_': 170, '_Setup17_': 171, '_Setup19_': 273,
    }),
}
CODE_LOCALS = {(unit + 'r').encode(): tuple(key for key in labels
                                            if key != '_NoOp_' and key not in EGA_PUBLIC)
               for unit, (_, _, labels) in DRIVERS.items()}
PRIVATE_DATA = {
    'grhgc': [(4, 0, '_GTable')],
    'grega': [(4, 0, '_ActnTab'), (4, 4, '_MonoTab')],
}

# Names and offsets come from GRAPH's public device definitions. Only
# _GrEGA_EO is selected by the initializer rather than by the mode map.
TABLES = {
    'grcga.obj': ('graphics CGA device tables', 0x16d74, 240, CGA_DEVICES),
    'grhgc.obj': ('graphics Hercules timings and device', 0x16e64, 92, {'__GrHGC_11': 12}),
    'grega.obj': ('graphics EGA maps and devices', 0x16ec0, 408, {
        '__GrEGA_13': 8, '__GrEGA_14': 88, '__GrEGA_15': 168, '__GrEGA_16': 248, '__GrEGA_EO': 328,
    }),
    'grvga.obj': ('graphics VGA devices', 0x17058, 240, {
        '__GrVGA_17': 0, '__GrVGA_18': 80, '__GrVGA_19': 160,
    }),
    'grsvga.obj': ('graphics Super VGA modes, pages and devices', DATA_BASE, DATA_SIZE, DEVICES),
}

# External drawing entries shared with CGA, Super VGA and the rasterizer.
DRAWING = EXTERNAL | CGA_EXTERNAL | {
    '_HercMoveUp_': 0x721f8, '_HercMoveDown_': 0x7220a,
    '_EGAMoveUpLo_': 0x7222a, '_EGAMoveDownLo_': 0x7222f,
    '_EGAMoveUpHi_': 0x72220, '_EGAMoveDownHi_': 0x72225,
    '_EGAGetDotMono_': 0x72257, '_EGAZapMono_': 0x724cd,
    '_EGAFillMono_': 0x7253e, '_EGAPixCopyMono_': 0x72307,
    '_EGAReadRowMono_': 0x7245e, '_EGAScanLeftMono_': 0x72642, '_EGAScanRightMono_': 0x726f5,
    '_EGAGetDotEO_': 0x7225f, '_EGAZapEO_': 0x724cd,
    '_EGAFillEO_': 0x7253e, '_EGAPixCopyEO_': 0x7229f,
    '_EGAReadRowEO_': 0x72422, '_EGAScanLeftEO_': 0x725f7, '_EGAScanRightEO_': 0x72683,
    '_EGASetup80_': 0x7058e, '_MoveUp19_': 0x7276f, '_MoveDown19_': 0x72777,
}


def bind_table(name, blob):
    """Bind the DATA segment and check public/private scope of both segments."""
    if name == 'grsvga.obj':
        return bind_devices(blob)
    unit = name.removesuffix('.obj')
    base, size, labels = DRIVERS[unit]
    _, _, length, devices = TABLES[name]
    private = []
    segments, publics = read_object(blob, local_symbols=private)
    exports = [(1, off, key) for key, off in labels.items() if key in EGA_PUBLIC]
    locals_ = [(1, off, key) for key, off in labels.items() if key not in EGA_PUBLIC]
    if ([(i, s['name'], s['cls'], len(s['data'])) for i, s in enumerate(segments) if s and s['data']]
            != [(1, 'graph_text', 'CODE', size), (4, '_DATA', 'DATA', length)]
            or publics != exports + [(4, off, key) for key, off in devices.items()]
            or private != PRIVATE_DATA.get(unit, []) + locals_
            or segments[1]['data'][labels['_NoOp_']] != 0xc3):
        raise ValueError(f'Unexpected {unit} device or entry layout')
    local = set()
    externals = read_externals(blob, local_indices=local)
    names = {key for _, _, key in private}
    if any((key in names) != (i in local) for i, key in enumerate(externals) if i):
        raise ValueError(f'{unit} callback visibility differs')
    payload = bytearray(segments[4]['data'])
    # The text driver only has its four lifecycle operations.
    end = 176 if unit == 'grcga' else length
    if any(payload[end:]):
        raise ValueError('Unexpected text device drawing callbacks')
    symbols = DRAWING | {key: base + pos for key, pos in labels.items()}
    return bind_callbacks(payload, externals, read_fixups(blob), symbols, min(devices.values()), end)


def bind_cga_devices(blob):
    return bind_table('grcga.obj', blob)
