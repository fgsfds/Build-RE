"""Minimal DWORD fill after historically bounded DATA and CONST pieces."""
from float_runtime_data import ORIGINS
from pointer_bank_data import RELEASES, require

# Historical OMF _DATA extents, preceding the next DWORD-aligned public piece.
DATA_EXTENTS = (('emu387',122),('hook387',2),('8087cw',2))
KEYBOARD_CONST_ORIGINS = dict(zip(RELEASES,(0x4760,0x4574,0x498c)))
KEYBOARD_CONST_SIZE = 594
# OMF LEDATA records omit these three string-to-DWORD gaps.
KEYBOARD_RECORD_ENDS = (170,346,521)

# Original CONST extents and origins from pinned OMF contributions.
ARCHIVED_CONST_LAYOUTS = {
    'powerslave-us-retail': (
        ('ailxdig.c', 0x5af8, 42),
        ('ailsfile.c', 0x5b24, 162),
        ('ailss.c', 0x5bc8, 363),
        ('ail.c', 0x5f40, 238),
        ('zone.c', 0x3c30, 1207),
        ('strerror', 0x6180, 317),
        ('abort', 0x62c0, 23),
        ('tzset', 0x62d8, 3),
        ('asctime', 0x6454, 57),
    ),
    'exhumed-eu-retail': (
        ('ailxdig.c', 0x590c, 42),
        ('ailsfile.c', 0x5938, 162),
        ('ailss.c', 0x59dc, 363),
        ('ail.c', 0x5d54, 238),
        ('zone.c', 0x3a44, 1207),
        ('strerror', 0x5f94, 317),
        ('abort', 0x60d4, 23),
        ('tzset', 0x60ec, 3),
        ('asctime', 0x6370, 57),
    ),
    'powerslave-1996-09-24-modified': (
        ('ailxdig.c', 0x5d24, 42),
        ('ailsfile.c', 0x5d50, 162),
        ('ailss.c', 0x5df4, 363),
        ('ail.c', 0x616c, 238),
        ('zone.c', 0x3e5c, 1207),
        ('strerror', 0x63ac, 317),
        ('abort', 0x64ec, 23),
        ('tzset', 0x6504, 3),
        ('asctime', 0x657c, 57),
    ),
}


def alignment_spans(release):
    require(release in RELEASES,'Unknown runtime alignment release')
    result = []
    for origin,(owner,extent) in zip(ORIGINS[release],DATA_EXTENTS):
        start = origin+extent
        size = (-start)%4
        require(size == 2,'Historical runtime DATA boundary differs')
        result.append((owner,start,size))
    return tuple(result)


def keyboard_alignment_span(release):
    require(release in RELEASES,'Unknown keyboard CONST release')
    start = KEYBOARD_CONST_ORIGINS[release]+KEYBOARD_CONST_SIZE
    size = (-start)%4
    require(size == 2,'Historical keyboard CONST boundary differs')
    return start,size


def archived_const_alignment_spans(release):
    require(release in RELEASES,'Unknown archived CONST release')
    result = tuple((owner,origin+extent,(-(origin+extent))%4)
                   for owner,origin,extent in ARCHIVED_CONST_LAYOUTS[release])
    require(len(result) == 9 and sum(size for _,_,size in result) == 16 and
            all(size in (1,2,3) for _,_,size in result),'Archived CONST geometry differs')
    return result


def keyboard_record_alignment_spans(release):
    require(release in RELEASES,'Unknown keyboard record release')
    result = tuple((KEYBOARD_CONST_ORIGINS[release]+end,(-(KEYBOARD_CONST_ORIGINS[release]+end))%4)
                   for end in KEYBOARD_RECORD_ENDS)
    require(tuple(size for _,size in result) == (2,2,3),'Keyboard record geometry differs')
    return result


def zone_record_alignment_spans(release):
    require(release in RELEASES,'Unknown zone record release')
    origins = [origin for owner,origin,extent in ARCHIVED_CONST_LAYOUTS[release] if owner == 'zone.c' and extent == 1207]
    require(len(origins) == 1,'Zone contribution identity differs')
    start = origins[0]+737  # First LEDATA range ends here; next begins at740.
    require((-start)%4 == 3,'Zone record geometry differs')
    return ((start,3),)


MODULE_CONTRIBUTION_ALIGNMENTS = {
    'powerslave-us-retail': (
        ('C:\\PS\\init.c', 0x002c5, 3),
        ('C:\\PS\\move.c', 0x0030d, 3),
        ('C:\\PS\\view.c', 0x0033e, 2),
        ('C:\\PS\\light.c', 0x003e3, 1),
        ('C:\\PS\\lighting.c', 0x003f6, 2),
        ('C:\\PS\\record.c', 0x00596, 2),
        ('C:\\PS\\runlist.c', 0x006d5, 3),
        ('C:\\PS\\switch.c', 0x00743, 1),
        ('C:\\PS\\object.c', 0x00913, 1),
        ('C:\\PS\\sequence.c', 0x00c6d, 3),
        ('C:\\PS\\anubis.c', 0x00ccb, 1),
        ('C:\\PS\\spider.c', 0x00d29, 3),
        ('C:\\PS\\gun.c', 0x00d52, 2),
        ('C:\\PS\\sound.c', 0x0117e, 2),
        ('C:\\PS\\bullet.c', 0x011fb, 1),
        ('C:\\PS\\mummy.c', 0x01255, 3),
        ('C:\\PS\\config.c', 0x0177b, 1),
        ('C:\\PS\\grenade.c', 0x017f2, 2),
        ('C:\\PS\\mono.c', 0x0180d, 3),
        ('C:\\PS\\snake.c', 0x018ab, 1),
        ('C:\\PS\\fish.c', 0x018ff, 1),
        ('C:\\PS\\lavadude.c', 0x019db, 1),
        ('C:\\PS\\timer.c', 0x019f1, 3),
        ('C:\\PS\\scorp.c', 0x030b6, 2),
        ('C:\\PS\\rex.c', 0x03105, 3),
        ('C:\\PS\\set.c', 0x0316e, 2),
        ('C:\\PS\\queen.c', 0x0321f, 1),
        ('C:\\PS\\roach.c', 0x03276, 2),
        ('C:\\PS\\wasp.c', 0x032b5, 3),
        ('C:\\PS\\lion.c', 0x03309, 3),
        ('C:\\PS\\version.c', 0x03321, 3),
        ('C:\\PS\\paul.c', 0x03406, 2),
        ('C:\\PS\\net.c', 0x0368a, 2),
        ('C:\\PS\\cdrom.c', 0x0369a, 2),
        ('C:\\PS\\rat.c', 0x036d7, 1),
        ('C:\\PS\\serial.c', 0x03966, 2),
        ('C:\\PS\\stream.c', 0x03a2b, 1),
        ('C:\\PS\\status.c', 0x03a9a, 2),
        ('D:\\cache1d.c', 0x03c2e, 2),
        ('L:\\MACT\\wad.c', 0x043ab, 1),
        ('L:\\MACT\\util_lib.c', 0x04412, 2),
        ('L:\\MACT\\scriplib.c', 0x0475e, 2),
        ('L:\\MACT\\file_lib.c', 0x04b62, 2),
        ('L:\\MACT\\control.c', 0x04c36, 2),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\aildebug.c', 0x05af5, 3),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', 0x05f3f, 1),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\dllload.c', 0x06033, 1),
        ('C:\\GAME\\IPX\\SRC\\mono.c', 0x06045, 3),
        ('C:\\GAME\\IPX\\SRC\\vinit.c', 0x0612e, 2),
        ('C:\\GAME\\IPX\\SRC\\netbios.c', 0x0614e, 2),
        ('C:\\GAME\\IPX\\SRC\\netnow.c', 0x06152, 2),
        ('assert', 0x0617e, 2),
        ('C:\\PS\\ruins.c', 0x065b6, 2),
        ('C:\\PS\\init.c', 0x065c2, 2),
        ('C:\\PS\\move.c', 0x065ce, 2),
        ('C:\\PS\\record.c', 0x0677e, 2),
        ('C:\\PS\\runlist.c', 0x0682a, 2),
        ('C:\\PS\\sequence.c', 0x06996, 2),
        ('C:\\PS\\anubis.c', 0x069da, 2),
        ('C:\\PS\\sound.c', 0x0704e, 2),
        ('C:\\PS\\bullet.c', 0x07082, 2),
        ('C:\\PS\\mummy.c', 0x070a6, 2),
        ('C:\\PS\\map.c', 0x0a41e, 2),
        ('C:\\PS\\bubbles.c', 0x0a522, 2),
        ('C:\\PS\\rex.c', 0x0abea, 2),
        ('C:\\PS\\set.c', 0x0ac1e, 2),
        ('C:\\PS\\queen.c', 0x0ac8a, 2),
        ('C:\\PS\\lion.c', 0x0acfa, 2),
        ('C:\\PS\\paul.c', 0x0adb1, 3),
        ('C:\\PS\\cdaudio.c', 0x0adfe, 2),
        ('C:\\PS\\serial.c', 0x0ae1f, 1),
        ('C:\\PS\\stream.c', 0x0ae32, 2),
        ('D:\\engine.c', 0x0b01e, 2),
        ('tzset', 0x0cfce, 2),
    ),
    'exhumed-eu-retail': (
        ('C:\\PS\\ruins.c', 0x0026b, 1),
        ('C:\\PS\\init.c', 0x002cd, 3),
        ('C:\\PS\\move.c', 0x00315, 3),
        ('C:\\PS\\view.c', 0x00346, 2),
        ('C:\\PS\\light.c', 0x003eb, 1),
        ('C:\\PS\\lighting.c', 0x003fe, 2),
        ('C:\\PS\\record.c', 0x0059e, 2),
        ('C:\\PS\\runlist.c', 0x006dd, 3),
        ('C:\\PS\\switch.c', 0x0074b, 1),
        ('C:\\PS\\object.c', 0x0091b, 1),
        ('C:\\PS\\sequence.c', 0x00c75, 3),
        ('C:\\PS\\anubis.c', 0x00cd3, 1),
        ('C:\\PS\\spider.c', 0x00d31, 3),
        ('C:\\PS\\gun.c', 0x00d5a, 2),
        ('C:\\PS\\sound.c', 0x01186, 2),
        ('C:\\PS\\bullet.c', 0x01203, 1),
        ('C:\\PS\\mummy.c', 0x0125d, 3),
        ('C:\\PS\\config.c', 0x01783, 1),
        ('C:\\PS\\grenade.c', 0x017fa, 2),
        ('C:\\PS\\mono.c', 0x01815, 3),
        ('C:\\PS\\snake.c', 0x018b3, 1),
        ('C:\\PS\\fish.c', 0x01907, 1),
        ('C:\\PS\\lavadude.c', 0x019e3, 1),
        ('C:\\PS\\timer.c', 0x019f9, 3),
        ('C:\\PS\\scorp.c', 0x02eaa, 2),
        ('C:\\PS\\rex.c', 0x02ef9, 3),
        ('C:\\PS\\set.c', 0x02f62, 2),
        ('C:\\PS\\queen.c', 0x03013, 1),
        ('C:\\PS\\roach.c', 0x0306a, 2),
        ('C:\\PS\\wasp.c', 0x030a9, 3),
        ('C:\\PS\\lion.c', 0x030fd, 3),
        ('C:\\PS\\version.c', 0x03115, 3),
        ('C:\\PS\\paul.c', 0x031fa, 2),
        ('C:\\PS\\net.c', 0x0347e, 2),
        ('C:\\PS\\cdrom.c', 0x0348e, 2),
        ('C:\\PS\\rat.c', 0x034cb, 1),
        ('C:\\PS\\cdaudio.c', 0x03599, 3),
        ('C:\\PS\\serial.c', 0x0377a, 2),
        ('C:\\PS\\stream.c', 0x0383f, 1),
        ('C:\\PS\\status.c', 0x038ae, 2),
        ('D:\\cache1d.c', 0x03a42, 2),
        ('L:\\MACT\\wad.c', 0x041bf, 1),
        ('L:\\MACT\\util_lib.c', 0x04226, 2),
        ('L:\\MACT\\scriplib.c', 0x04572, 2),
        ('L:\\MACT\\file_lib.c', 0x04976, 2),
        ('L:\\MACT\\control.c', 0x04a4a, 2),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\aildebug.c', 0x05909, 3),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', 0x05d53, 1),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\dllload.c', 0x05e47, 1),
        ('C:\\GAME\\IPX\\SRC\\mono.c', 0x05e59, 3),
        ('C:\\GAME\\IPX\\SRC\\vinit.c', 0x05f42, 2),
        ('C:\\GAME\\IPX\\SRC\\netbios.c', 0x05f62, 2),
        ('C:\\GAME\\IPX\\SRC\\netnow.c', 0x05f66, 2),
        ('assert', 0x05f92, 2),
        ('C:\\PS\\ruins.c', 0x064ee, 2),
        ('C:\\PS\\init.c', 0x064fa, 2),
        ('C:\\PS\\move.c', 0x06506, 2),
        ('C:\\PS\\record.c', 0x066b6, 2),
        ('C:\\PS\\runlist.c', 0x06762, 2),
        ('C:\\PS\\sequence.c', 0x068ce, 2),
        ('C:\\PS\\anubis.c', 0x06912, 2),
        ('C:\\PS\\sound.c', 0x06f86, 2),
        ('C:\\PS\\bullet.c', 0x06fba, 2),
        ('C:\\PS\\mummy.c', 0x06fde, 2),
        ('C:\\PS\\map.c', 0x0a356, 2),
        ('C:\\PS\\bubbles.c', 0x0a45a, 2),
        ('C:\\PS\\rex.c', 0x0aa3a, 2),
        ('C:\\PS\\set.c', 0x0aa6e, 2),
        ('C:\\PS\\queen.c', 0x0aada, 2),
        ('C:\\PS\\lion.c', 0x0ab4a, 2),
        ('C:\\PS\\paul.c', 0x0ac01, 3),
        ('C:\\PS\\cdaudio.c', 0x0ac4e, 2),
        ('C:\\PS\\serial.c', 0x0ac6f, 1),
        ('C:\\PS\\stream.c', 0x0ac82, 2),
        ('D:\\engine.c', 0x0ae6e, 2),
        ('tzset', 0x0ce1a, 2),
    ),
    'powerslave-1996-09-24-modified': (
        ('C:\\PS\\ruins.c', 0x00225, 3),
        ('C:\\PS\\init.c', 0x00289, 3),
        ('C:\\PS\\move.c', 0x002d1, 3),
        ('C:\\PS\\view.c', 0x00302, 2),
        ('C:\\PS\\light.c', 0x003a7, 1),
        ('C:\\PS\\lighting.c', 0x003ba, 2),
        ('C:\\PS\\player.c', 0x00537, 1),
        ('C:\\PS\\record.c', 0x0053e, 2),
        ('C:\\PS\\runlist.c', 0x006b5, 3),
        ('C:\\PS\\switch.c', 0x006fd, 3),
        ('C:\\PS\\object.c', 0x00876, 2),
        ('C:\\PS\\anubis.c', 0x00c5f, 1),
        ('C:\\PS\\spider.c', 0x00cbd, 3),
        ('C:\\PS\\gun.c', 0x00ce6, 2),
        ('C:\\PS\\sound.c', 0x010c5, 3),
        ('C:\\PS\\input.c', 0x0122a, 2),
        ('C:\\PS\\bullet.c', 0x0128b, 1),
        ('C:\\PS\\mummy.c', 0x012e5, 3),
        ('C:\\PS\\config.c', 0x017ef, 1),
        ('C:\\PS\\grenade.c', 0x01866, 2),
        ('C:\\PS\\mono.c', 0x01881, 3),
        ('C:\\PS\\snake.c', 0x0191f, 1),
        ('C:\\PS\\fish.c', 0x01973, 1),
        ('C:\\PS\\lavadude.c', 0x01a4f, 1),
        ('C:\\PS\\timer.c', 0x01a65, 3),
        ('C:\\PS\\scorp.c', 0x0310a, 2),
        ('C:\\PS\\rex.c', 0x03159, 3),
        ('C:\\PS\\set.c', 0x031c2, 2),
        ('C:\\PS\\queen.c', 0x03273, 1),
        ('C:\\PS\\roach.c', 0x032ca, 2),
        ('C:\\PS\\wasp.c', 0x03309, 3),
        ('C:\\PS\\lion.c', 0x0335d, 3),
        ('C:\\PS\\version.c', 0x03375, 3),
        ('C:\\PS\\paul.c', 0x0345a, 2),
        ('C:\\PS\\net.c', 0x0360b, 1),
        ('C:\\PS\\cdrom.c', 0x0361e, 2),
        ('C:\\PS\\rat.c', 0x0365b, 1),
        ('C:\\PS\\serial.c', 0x03bbf, 1),
        ('C:\\PS\\stream.c', 0x03c55, 3),
        ('C:\\PS\\status.c', 0x03cc6, 2),
        ('D:\\cache1d.c', 0x03e5a, 2),
        ('L:\\MACT\\wad.c', 0x045d7, 1),
        ('L:\\MACT\\util_lib.c', 0x0463e, 2),
        ('L:\\MACT\\scriplib.c', 0x0498a, 2),
        ('L:\\MACT\\file_lib.c', 0x04d8e, 2),
        ('L:\\MACT\\control.c', 0x04e62, 2),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\aildebug.c', 0x05d21, 3),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', 0x0616b, 1),
        ('R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\dllload.c', 0x0625f, 1),
        ('C:\\GAME\\IPX\\SRC\\mono.c', 0x06271, 3),
        ('C:\\GAME\\IPX\\SRC\\vinit.c', 0x0635a, 2),
        ('C:\\GAME\\IPX\\SRC\\netbios.c', 0x0637a, 2),
        ('C:\\GAME\\IPX\\SRC\\netnow.c', 0x0637e, 2),
        ('assert', 0x063aa, 2),
        ('C:\\PS\\ruins.c', 0x067de, 2),
        ('C:\\PS\\init.c', 0x067ea, 2),
        ('C:\\PS\\move.c', 0x067f6, 2),
        ('C:\\PS\\record.c', 0x069a6, 2),
        ('C:\\PS\\runlist.c', 0x06a4e, 2),
        ('C:\\PS\\object.c', 0x06a6a, 2),
        ('C:\\PS\\sequence.c', 0x06bae, 2),
        ('C:\\PS\\anubis.c', 0x06bf2, 2),
        ('C:\\PS\\sound.c', 0x07256, 2),
        ('C:\\PS\\bullet.c', 0x0728a, 2),
        ('C:\\PS\\mummy.c', 0x072ae, 2),
        ('C:\\PS\\bubbles.c', 0x0a722, 2),
        ('C:\\PS\\rex.c', 0x0adea, 2),
        ('C:\\PS\\set.c', 0x0ae1e, 2),
        ('C:\\PS\\queen.c', 0x0ae8a, 2),
        ('C:\\PS\\lion.c', 0x0aefa, 2),
        ('C:\\PS\\paul.c', 0x0afb1, 3),
        ('C:\\PS\\net.c', 0x0afc6, 2),
        ('C:\\PS\\cdaudio.c', 0x0affa, 2),
        ('C:\\PS\\serial.c', 0x0b017, 1),
        ('C:\\PS\\stream.c', 0x0b02a, 2),
        ('D:\\engine.c', 0x0b216, 2),
        ('tzset', 0x0d1ba, 2),
    ),
}

def module_contribution_alignment_spans(release):
    require(release in RELEASES, 'Unknown module contribution alignment release')
    result = tuple((owner, start, size) for owner, start, size in MODULE_CONTRIBUTION_ALIGNMENTS[release])
    require(all(size in (1, 2, 3) and (start + size) % 4 == 0 and size == (-start) % 4 for _, start, size in result),
            'Module contribution alignment geometry differs')
    return result


def verify_alignment(span,code=None):
    rows = span.get('data_ranges',[])
    require(len(rows) == 1,'Runtime alignment requires exactly one classified gap')
    row = rows[0]
    release = row.get('release')
    source = span.get('source')
    if source == 'zone_record_alignment.s':
        allowed = set(zone_record_alignment_spans(release))
    elif source == 'keyboard_record_alignment.s':
        allowed = set(keyboard_record_alignment_spans(release))
    elif source == 'archived_const_alignment.s':
        allowed = {(start,size) for _,start,size in archived_const_alignment_spans(release)}
    elif source == 'keyboard_const_alignment.s':
        allowed = {keyboard_alignment_span(release)}
    elif source == 'module_contribution_alignment.s':
        allowed = {(start,size) for _,start,size in module_contribution_alignment_spans(release)}
    else:
        require(source == 'watcom_data_alignment.s','Unknown contribution alignment source')
        allowed = {(start,size) for _,start,size in alignment_spans(release)}
    origin = span.get('object_relative_offset',span['offset'])
    size = span['size']
    expected = dict(offset=0,size=size,kind='zero_alignment',boundary=4,release=release)
    require(span.get('object') == 3 and
            (origin,size) in allowed and span.get('bindings') == dict(CODE_ORG=origin) and
            row == expected and not span['relocations'] and
            (code is None or code == bytes(size)),
            'Runtime alignment placement, minimal fill, bindings, fixups or classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
