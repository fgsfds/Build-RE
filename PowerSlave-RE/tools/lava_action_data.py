"""Nine published lava action records with signed sequence offsets and plot flags."""
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES, require

ROWS = ((0,1),(0,1),(1,0),(10,0),(19,0),(28,1),(29,1),(33,0),(42,1))
ORIGINS = dict(zip(RELEASES,(42280,42080,42792)))
BYTE_PIN = 'd8c20b379d9f0cbf178c59a29550757a30f337d2cf2b297995139853b93bb168'
ORIGIN_PIN = 'a088ef35a8d42071e702158f8d69ab0b91a2b6c4cdbcc2fc4182733c7f5ffa04'


def action_table():
    body = b''.join(pack('<hh',sequence_offset,plot_flags) for sequence_offset,plot_flags in ROWS)
    require(len(body) == 36 and sha256(body).hexdigest() == BYTE_PIN,
            'Lava action fields differ from independent original pin')
    require(sha256(pack('<3I',*(ORIGINS[r] for r in RELEASES))).hexdigest() == ORIGIN_PIN,
            'Lava action placement differs from independent original pin')
    return body


def verify_fields(span,row,code=None):
    release = row.get('release')
    require(release in RELEASES,'Unknown lava action release')
    expected = dict(offset=0,size=36,kind='lava_action_fields',release=release)
    require(span.get('object') == 3 and span['source'] == 'lava_action_data.s' and
            span.get('object_relative_offset',span['offset']) == ORIGINS[release] and span['size'] == 36 and
            span.get('bindings') == dict(CODE_ORG=ORIGINS[release]) and
            row == expected and span.get('data_ranges') == [expected] and not span['relocations'] and
            (code is None or code == action_table()),
            'Lava action fields, placement, bindings, fixups or full-span data classification differ')
