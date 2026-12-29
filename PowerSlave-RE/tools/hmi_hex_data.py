"""Named hexadecimal alphabet pointer and eight uint32 radix-place multipliers."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,(52068,51628,52560)))
DIGIT_TARGETS = dict(zip(RELEASES,(24880,24388,25436)))
BYTE_PINS = dict(zip(RELEASES,('9a5578f424aa220021b4a5ab5a23971390f2d620c7138496b21f40194405c2e9',
    '8f7ae3ece7c9056d72d09b490968998cedf2422c9d646442513e706edf8a6605',
    '7cebb1060215d7572a96853db0a51ec86b31b63919e2dcfa88dcf50dc554fcbd')))
ORIGIN_PIN = '2cb54c10f0e115506ba5fea481160a05d1e62669ab08b0cbc9f63d3c7c60b84e'


@dataclass(frozen=True)
class HexFields:
    origin: int
    digit_target: int

    @property
    def body(self):
        return pack('<I',self.digit_target)+pack('<8I',*(16**place for place in range(8)))

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,HMI_HEX_DIGITS=self.digit_target)

    @property
    def relocations(self):
        return [[0,7,0,3,self.digit_target,self.origin//4096]]


def hex_fields(release):
    require(release in RELEASES,'Unknown HMI hex-data release')
    model = HexFields(ORIGINS[release],DIGIT_TARGETS[release])
    require(len(model.body) == 36 and sha256(model.body).hexdigest() == BYTE_PINS[release] and
            sha256(pack('<3I',*(ORIGINS[r] for r in RELEASES))).hexdigest() == ORIGIN_PIN,
            'Hexadecimal fields/placement differ from independent original pins')
    return model


def verify_fields(span,row,code=None):
    model = hex_fields(row.get('release'))
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=36,kind='hmi_hex_fields',release=row['release'])
    require(span.get('object') == 3 and span['source'] == 'hmi_hex_data.s' and
            origin == model.origin and span['size'] == 36 and span.get('bindings') == model.bindings and
            row == expected and span.get('data_ranges') == [expected] and (code is None or code == model.body),
            'Hexadecimal fields, placement, bindings or whole-span classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [record[:5]+[record[5]+delta//4096] for record in model.relocations]
    require(span['relocations'] == expected_relocations,'Hexadecimal pointer needs exact six-field descriptor')
