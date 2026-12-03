"""Documented Watcom compiler LEDATA/DATA buffer residue in MACT and Miles objects."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES, require

DECLARATIONS = (
    ('residue_00_wad_c', 'L:\\MACT\\wad.c', b'\t\x00|'),
    ('residue_01_wad_c', 'L:\\MACT\\wad.c', b'oi'),
    ('residue_02_wad_c', 'L:\\MACT\\wad.c', b'll '),
    ('residue_03_util_lib_c', 'L:\\MACT\\util_lib.c', b'\x80'),
    ('residue_04_util_lib_c', 'L:\\MACT\\util_lib.c', b'\x8c'),
    ('residue_05_util_lib_c', 'L:\\MACT\\util_lib.c', b'\t\x00|'),
    ('residue_06_scriplib_c', 'L:\\MACT\\scriplib.c', b'\t\x00\xa8'),
    ('residue_07_scriplib_c', 'L:\\MACT\\scriplib.c', b'\x02'),
    ('residue_08_scriplib_c', 'L:\\MACT\\scriplib.c', b'\x00\x02'),
    ('residue_09_scriplib_c', 'L:\\MACT\\scriplib.c', b'D'),
    ('residue_10_file_lib_c', 'L:\\MACT\\file_lib.c', b'\x00\xa0'),
    ('residue_11_file_lib_c', 'L:\\MACT\\file_lib.c', b'\t\x00\x98'),
    ('residue_12_file_lib_c', 'L:\\MACT\\file_lib.c', b'\xa0'),
    ('residue_13_file_lib_c', 'L:\\MACT\\file_lib.c', b'\x00f'),
    ('residue_14_control_c', 'L:\\MACT\\control.c', b' '),
    ('residue_15_control_c', 'L:\\MACT\\control.c', b'"  '),
    ('residue_16_ailss_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailss.c', b'N'),
    ('residue_17_ailss_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailss.c', b'NG'),
    ('residue_18_ailss_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailss.c', b' D'),
    ('residue_19_ailss_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailss.c', b'gs'),
    ('residue_20_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'e; '),
    ('residue_21_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'ate'),
    ('residue_22_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'tur'),
    ('residue_23_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'LL'),
    ('residue_24_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'vo'),
    ('residue_25_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'(v'),
    ('residue_26_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'at'),
    ('residue_27_ailxmidi_c', 'R:\\NET\\LIBS\\AIL\\DEV3\\FLAT\\ailxmidi.c', b'at'),
    ('residue_28_keyboard_c', 'L:\\MACT\\keyboard.c', b'; '),
)
ORIGINS = dict(zip(RELEASES, (
    (0x0411d, 0x04142, 0x04175, 0x043af, 0x043c3, 0x043e5, 0x04431, 0x04457, 0x0447a, 0x044a3, 0x049fe, 0x04a29, 0x04a57, 0x04afe, 0x04bab, 0x04bed, 0x05bf3, 0x05c1a, 0x05c32, 0x05c56, 0x05d39, 0x05d41, 0x05d49, 0x05d6a, 0x05d92, 0x05daa, 0x05df6, 0x05eb1, 0x0b8b6),
    (0x03f31, 0x03f56, 0x03f89, 0x041c3, 0x041d7, 0x041f9, 0x04245, 0x0426b, 0x0428e, 0x042b7, 0x04812, 0x0483d, 0x0486b, 0x04912, 0x049bf, 0x04a01, 0x05a07, 0x05a2e, 0x05a46, 0x05a6a, 0x05b4d, 0x05b55, 0x05b5d, 0x05b7e, 0x05ba6, 0x05bbe, 0x05c0a, 0x05cc5, 0x0b6fe),
    (0x04349, 0x0436e, 0x043a1, 0x045db, 0x045ef, 0x04611, 0x0465d, 0x04683, 0x046a6, 0x046cf, 0x04c2a, 0x04c55, 0x04c83, 0x04d2a, 0x04dd7, 0x04e19, 0x05e1f, 0x05e46, 0x05e5e, 0x05e82, 0x05f65, 0x05f6d, 0x05f75, 0x05f96, 0x05fbe, 0x05fd6, 0x06022, 0x060dd, 0x0baa2),
)))
BODY_PIN = 'cc27aea8d94d2415812d06e871dbd29231852444d83dcdbc75c806a39fd254ee'
ORIGIN_PINS = dict(zip(RELEASES, (
    'c9d08c2c3bc0b6e09d880dd21a2576e55e41587fc7cacd4dcdabf13d51caf1c0',
    '6b28eaad67a3ee21238090a2895adf26b20803bf66508e14dafbc915d8ffa7a7',
    '9c3afcec90988109346ad6d688e693238a409a4b6bd02995de97f91b84d8af97',
)))
SOURCE_KINDS = {'compiler_buffer_residue.s': 'compiler_buffer_residue'}


@dataclass(frozen=True)
class ResidueField:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, COMPILER_RESIDUE_FIELD=self.selector)


def residue_fields(release):
    require(release in RELEASES, 'Unknown compiler residue release')
    result = tuple(
        ResidueField(ORIGINS[release][index], index, body)
        for index, (_, _, body) in enumerate(DECLARATIONS)
    )
    require(sha256(b''.join(field.body for field in result)).hexdigest() == BODY_PIN and
            sha256(pack(f'<{len(result)}I', *(field.origin for field in result))).hexdigest() == ORIGIN_PINS[release],
            'Compiler buffer residue differs from independent original inventory')
    return result


def verify_fields(span, row, code=None):
    selector = row.get('field')
    require(type(selector) is int and 0 <= selector < len(DECLARATIONS), 'Invalid compiler residue selector')
    model = residue_fields(row.get('release'))[selector]
    expected = dict(offset=0, size=len(model.body), kind='compiler_buffer_residue',
                    release=row['release'], field=selector)
    require(span.get('object') == 3 and span['source'] == 'compiler_buffer_residue.s' and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Compiler buffer residue extent, placement, fixups or classification differs')
    delta = span['offset'] - model.origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid compiler residue physical-page context')
