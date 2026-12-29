"""Typed data generators for Watcom character masks and saved SS."""
from struct import pack
from dataclasses import dataclass
from hashlib import sha256
from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,((25744,25752,52940),(25516,25524,52500),(26300,26308,53432))))
BYTE_PIN = '11f62c22fe91e43e2970d1505ea12a9a5c33febd48cc6cd1877fdf2090966d09'
ORIGIN_PINS = dict(zip(RELEASES,('3cb70fe5163bac0e694cec0771329c98162c554816826075409ca9f66f133a72',
 '2005def482dcae79088d0a47d9ce24e01c70bb74834c11ae9b246f7a5256cf0f',
 'eca5c141ca2e8db9d2179a42b4973b5641d875ef7883b871ab5876fca5a2b960')))

BIT_COUNT = 8
INITIAL_STACK_SELECTOR = 0
SYMBOLS = ("__Bits", "_lst_mask", "SS_seg")


def initialized_group(group):
    if group in (0, 1):
        return bytes(1 << bit for bit in range(BIT_COUNT))
    if group == 2:
        return pack("<H", INITIAL_STACK_SELECTOR)
    raise ValueError("Unknown Watcom scanner/stack data group")


@dataclass(frozen=True)
class ScanFields:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,WATCOM_SCAN_STACK_GROUP=self.selector)


def scan_groups(release):
    require(release in RELEASES,'Unknown scanner/stack release')
    result = tuple(ScanFields(origin,i,initialized_group(i)) for i,origin in enumerate(ORIGINS[release]))
    require([len(g.body) for g in result] == [8,8,2] and
            sha256(b''.join(g.body for g in result)).hexdigest() == BYTE_PIN and
            sha256(pack('<3I',*(g.origin for g in result))).hexdigest() == ORIGIN_PINS[release],
            'Scanner/stack fields or placement differ from original pins')
    return result


def verify_fields(span,row,code=None):
    models = scan_groups(row.get('release'))
    selector = row.get('group')
    require(type(selector) is int and 0 <= selector < 3,'Unknown scanner/stack selector')
    model = models[selector]
    expected = dict(offset=0,size=len(model.body),kind='watcom_scan_stack_fields',release=row['release'],group=selector)
    require(span.get('object') == 3 and span['source'] == 'watcom_scan_stack_data.s' and
            span.get('object_relative_offset',span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Scanner/stack fields, placement, bindings, fixups or classification differ')
