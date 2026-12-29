"""Pure typed initializers for the remaining Watcom library scalars."""

from dataclasses import dataclass
from struct import pack
from hashlib import sha256
from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,((52152,52116,52148,52848,53356,52824),
 (51712,51676,51708,52408,52924,52384),(52644,52608,52640,53340,53848,53316))))
TERMINATE = dict(zip(RELEASES,(416375,417362,411239)))
BYTE_PINS = dict(zip(RELEASES,('bbbf2844dde9d4e75217fb141f8f29aaee9164cc282642966663844364cb44fc',
 '2e96f76df88eed247139203789ffe7ac7e3ca04321bc3f6ac05bd54e6abac50d',
 '3983d0ca20bf8a206574550fd2e5a35f8f69e81bf7e57276e7d7ea53da54708d')))
ORIGIN_PINS = dict(zip(RELEASES,('ba9e57f32e5baf5dc224d660ce02c1e1cb9338c32b7fc53680f7b49bfa10ce59',
 'b0dd8fe070953a3f1f0b3598e213056fab0252b80ab9737eb645117854700c6f',
 'e90438dd6ae522d032d3c9ae60788c0d47b6bff0c456c01fb482c8ac898013ab')))

TYPE_FORMAT = {"u8":"<B", "u32":"<I", "ptr32":"<I", "code_ptr32":"<I"}


@dataclass(frozen=True)
class Field:
    name: str
    type: str
    value: int | str
    role: str


GROUPS = (
    ("_8087386", (
        Field("__8087", "u8", 0, "hardware or emulated x87 presence"),
        Field("__real87", "u8", 0, "hardware x87 presence"),
    ), "strerror"),
    ("strtok", (Field("_nexttok", "ptr32", 0, "saved strtok cursor"),), None),
    ("rand", (Field("_next", "u32", 1, "rand internal state"),), None),
    ("umaskval", (Field("___umaskval", "u32", 0, "file-permission creation mask"),), None),
    ("enterdb", (Field("___WD_Present", "u8", 0, "volatile debugger-present flag"),), "ftos"),
    ("abort", (Field("___abort", "code_ptr32", "__terminate_", "abort callback"),), None),
)


def initialized_group(group, bindings):
    _, fields, successor = GROUPS[group]
    stored = b"".join(pack(TYPE_FORMAT[row.type], bindings[row.value] if isinstance(row.value, str)
                           else row.value) for row in fields)
    alignment = bytes((-(bindings["CODE_ORG"]+len(stored))) & 3) if successor else b""
    return stored, alignment


@dataclass(frozen=True)
class ScalarFields:
    origin: int
    selector: int
    stored: bytes
    alignment: bytes
    targets: dict

    @property
    def body(self):
        return self.stored+self.alignment

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,WATCOM_FINAL_SCALAR_GROUP=self.selector,**self.targets)

    @property
    def relocations(self):
        return [[0,7,16,1,self.targets['__terminate_'],self.origin//4096]] if self.selector == 5 else []


def scalar_groups(release):
    require(release in RELEASES,'Unknown scalar release')
    result = []
    for selector,origin in enumerate(ORIGINS[release]):
        targets = {'__terminate_':TERMINATE[release]} if selector == 5 else {}
        stored,alignment = initialized_group(selector,dict(CODE_ORG=origin,**targets))
        result.append(ScalarFields(origin,selector,stored,alignment,targets))
    require([len(g.stored) for g in result] == [2,4,4,4,1,4] and
            [len(g.alignment) for g in result] == [2,0,0,0,3,0] and
            sha256(b''.join(g.body for g in result)).hexdigest() == BYTE_PINS[release] and
            sha256(pack('<6I',*(g.origin for g in result))).hexdigest() == ORIGIN_PINS[release],
            'Runtime scalar fields/order/placement differ from original pins')
    return tuple(result)


def verify_fields(span,row,code=None):
    models = scalar_groups(row.get('release'))
    selector = row.get('group')
    require(type(selector) is int and 0 <= selector < 6,'Unknown runtime scalar selector')
    model = models[selector]
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=len(model.stored),kind='watcom_final_scalar_fields',release=row['release'],group=selector)
    ranges = [expected]
    if model.alignment:
        ranges.append(dict(offset=len(model.stored),size=len(model.alignment),kind='zero_alignment',boundary=4))
    require(span.get('object') == 3 and span['source'] == 'watcom_final_scalars.s' and
            origin == model.origin and span['size'] == len(model.body) and span.get('bindings') == model.bindings and
            row == expected and span.get('data_ranges') == ranges and (code is None or code == model.body),
            'Runtime scalar fields, placement, bindings or complete data/alignment classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [r[:5]+[r[5]+delta//4096] for r in model.relocations]
    require(span['relocations'] == expected_relocations,'Runtime scalar needs exact six-field descriptors')
