"""Named historical DOS runtime fields, callback binding and minimal alignment."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES,require

CRWD_FIELDS = (
    ('__dynend','I',1),('__curbrk','I',1),('__LpCmdLine','I',1),('__LpPgmName','I',1),
    ('__psp','H',2),('__STACKLOW','I',1),('__STACKTOP','I',1),
    ('__ASTACKSIZ','I',1),('__ASTACKPTR','I',1),('__cbyte','I',1),('__cbyte2','I',1),
    ('__child','I',1),('__no87','H',1),('__Extender','B',1),('__ExtenderSubtype','B',1),
    ('__X32VM','B',1),('__Envptr','I',1),('__Envseg','H',1),('__osmajor','B',1),('__osminor','B',1),
)
DOSINITE_FIELDS = (('sysregs','I',14),('oldidt','I',2),('old7off','I',1),
                   ('old7seg','H',1),('msw','H',1),('hooked','B',1))
ORIGINS = dict(zip(RELEASES,((52756,52960),(52316,52520),(53248,53452))))
CALLBACKS = dict(zip(RELEASES,(414068,415032,408932)))
BYTE_PINS = dict(zip(RELEASES,(
    'f39124b75b74d6c0cd6f0d171c922a8a7ddd1c6ba16b7cd53c50224f4998ea2f',
    'a2bab20b3bceae2a2adfb75a2c3fcfe7ec63fa1595a9d56b0307b3f24c4a26cf',
    'c1f19bbefe5e15c35855d3ca1aa20b3938f7a1830a77c0ecccb81702cce48eed')))
ORIGIN_PINS = dict(zip(RELEASES,(
    '1ebc262c86fcd3d3c41518ccd7dd44ca397d0a06e0ab2a11febe0101130db3ac',
    '18ac64a93df2962f9d001b80d61217ebdfd09505b2f9274d9b23859bc79efccc',
    '9bb6fe705d099dfe2390d1d38c5a368b65cfa564d18f05aafa1203a3df3681fd')))


@dataclass(frozen=True)
class RuntimeGroup:
    origin: int
    selector: int
    fields: bytes
    callback: int | None = None

    @property
    def body(self):
        return self.fields+bytes((-(self.origin+len(self.fields)))%4)

    @property
    def bindings(self):
        targets = {'__null_FPE_rtn':self.callback} if self.callback is not None else {}
        return dict(CODE_ORG=self.origin,WATCOM_DOS_RUNTIME_GROUP=self.selector,**targets)

    @property
    def relocations(self):
        return [[61,7,16,1,self.callback,(self.origin+61)//4096]] if self.callback is not None else []


def runtime_groups(release):
    require(release in RELEASES,'Unknown DOS runtime release')
    crwd = b''.join(pack('<'+kind,0)*count for _,kind,count in CRWD_FIELDS)+pack('<I',CALLBACKS[release])
    dosinite = b''.join(pack('<'+kind,0)*count for _,kind,count in DOSINITE_FIELDS)
    result = (RuntimeGroup(ORIGINS[release][0],0,crwd,CALLBACKS[release]),
              RuntimeGroup(ORIGINS[release][1],1,dosinite))
    require([len(g.fields) for g in result] == [65,73] and [len(g.body) for g in result] == [68,76] and
            sha256(b''.join(g.body for g in result)).hexdigest() == BYTE_PINS[release] and
            sha256(pack('<2I',*(g.origin for g in result))).hexdigest() == ORIGIN_PINS[release],
            'DOS runtime fields/order/placement differ from independent original inventory')
    return result


def verify_fields(span,row,code=None):
    selector = row.get('group')
    models = runtime_groups(row.get('release'))
    require(type(selector) is int and 0 <= selector < len(models),'Unknown DOS runtime selector')
    model = models[selector]
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=len(model.fields),kind='watcom_dos_runtime_fields',release=row['release'],group=selector)
    alignment = dict(offset=len(model.fields),size=len(model.body)-len(model.fields),kind='zero_alignment',boundary=4)
    require(span.get('object') == 3 and span['source'] == 'watcom_dos_runtime_state.s' and origin == model.origin and
            span['size'] == len(model.body) and span.get('bindings') == model.bindings and row == expected and
            span.get('data_ranges') == [expected,alignment] and (code is None or code == model.body),
            'DOS runtime fields, placement, bindings or data/alignment classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [record[:5]+[record[5]+delta//4096] for record in model.relocations]
    require(span['relocations'] == expected_relocations,'DOS runtime needs exact original six-field descriptors')
