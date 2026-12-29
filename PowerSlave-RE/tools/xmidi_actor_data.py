"""A structured XMIDI chunk and named actor scalars with preserved DOS defaults."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES,require

ACTOR_DEFAULTS = (
    ('_nAnubisDrum','anubis.c','<h',0),('_QueenCount','queen.c','<h',0),
    ('_nQHead','queen.c','<i',0),('_RexCount','rex.c','<h',0),('_SetCount','set.c','<h',0),
    ('_RoachCount','roach.c','<h',-1),('_SpiderCount','spider.c','<h',0),
    ('_ScorpCount','scorp.c','<h',-1),('_FishCount','fish.c','<h',0),('_MummyCount','mummy.c','<h',-1),
)
DOS_DEFAULTS = (('_AnubisCount','anubis.c','<h',-1),('_LionCount','lion.c','<h',-1))
REGULAR_ORIGINS = dict(zip(RELEASES,((27096,44064,44166,43976,44012,44174,27102,43934,29682,28804),
    (26896,43632,43734,43544,43580,43742,26902,43502,29482,28604),
    (27632,44576,44678,44488,44524,44686,27638,44446,30198,29324))))
DOS_ORIGINS = dict(zip(RELEASES,((27034,44232),(26834,43800),(27570,44744))))
TIMBRE_ORIGINS = dict(zip(RELEASES,(49012,48572,49504)))
TIMBRE_BYTE_PIN = '951f103c3c99ce7c6c5905af42a9bc2f8739631e13fd99eda88e3c0c4fa1c9d6'
TIMBRE_ORIGIN_PIN = '2fe7f57d7fe3517bcfffc4beb991c422796cb0126ffd0fe28c5d1cd60548d6ba'
REGULAR_BYTE_PIN = '8ab060f6423beccd168283212da799d18f1a0921147afbde579919bf12519c6a'
DOS_BYTE_PIN = 'ad95131bc0b799c0b1af477fb14fcf26a6a9f76079e48bf090acb7e8367bfd0e'
REGULAR_ORIGIN_PINS = dict(zip(RELEASES,('bf00b268b090c6ba96ae60dc2ca41174df27cdb5958303e44b69a8b58c25725b',
    '6419cf11d6fd60303395147b23d48098ad01c9b318911201d05e8dabc450007f',
    '7eb4a7969ec84e7406cebf14dfe11012bb93912a86f846e7ffede8394a48ee2b')))
DOS_ORIGIN_PINS = dict(zip(RELEASES,('9c9162667687faa6b6a643192464d9ebc683b15689f9970490401c573ba07ada',
    '6172cdecaa72d028e3f19d036bedb756d78c478bd8c7fb28fee527e4967df410',
    'd7b170d4edfd5fc2d2c88045a9d0a4c727c38c11dd7e7e581b1d2f9449c4ee30')))


@dataclass(frozen=True)
class Fields:
    source: str
    origin: int
    selector: int
    selector_name: str | None
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,**({self.selector_name:self.selector} if self.selector_name else {}))


def timbre_template():
    count,entry_size,count_size = 1,2,2
    patch,bank = 255,255  # Stored initial values; install_timbre overwrites these fields.
    payload_size = count_size + count*entry_size
    body = b'TIMB'+pack('>I',payload_size)+pack('<HBB',count,patch,bank)
    require(len(body) == 12 and sha256(body).hexdigest() == TIMBRE_BYTE_PIN,
            'XMIDI chunk fields differ from independent original pin')
    require(sha256(pack('<3I',*(TIMBRE_ORIGINS[r] for r in RELEASES))).hexdigest() == TIMBRE_ORIGIN_PIN,
            'XMIDI template original placement differs')
    return body


def actor_fields(release,dos_specific=False):
    require(release in RELEASES and type(dos_specific) is bool,'Unknown actor scalar variant')
    declarations,origins,byte_pin,origin_pins,source,selector_name = (
        (DOS_DEFAULTS,DOS_ORIGINS,DOS_BYTE_PIN,DOS_ORIGIN_PINS,'actor_scalar_dos_defaults.s','ACTOR_SCALAR_DOS_GROUP')
        if dos_specific else
        (ACTOR_DEFAULTS,REGULAR_ORIGINS,REGULAR_BYTE_PIN,REGULAR_ORIGIN_PINS,'actor_scalar_defaults.s','ACTOR_SCALAR_GROUP'))
    result = tuple(Fields(source,origins[release][i],i,selector_name,pack(format_,value))
                   for i,(_,_,format_,value) in enumerate(declarations))
    require(sha256(b''.join(f.body for f in result)).hexdigest() == byte_pin and
            sha256(pack(f'<{len(result)}I',*(f.origin for f in result))).hexdigest() == origin_pins[release],
            'Actor scalar values/order/placement differ from original inventory')
    return result


def verify_fields(span,row,code=None):
    release = row.get('release')
    require(release in RELEASES,'Unknown XMIDI/actor release')
    if row['kind'] == 'xmidi_timbre_template_fields':
        model = Fields('xmidi_timbre_template.s',TIMBRE_ORIGINS[release],0,None,timbre_template())
        expected = dict(offset=0,size=12,kind=row['kind'],release=release)
    else:
        require(row['kind'] in ('actor_scalar_default_fields','actor_scalar_dos_fields'),'Unknown actor scalar kind')
        models = actor_fields(release,row['kind'] == 'actor_scalar_dos_fields')
        selector = row.get('group')
        require(type(selector) is int and 0 <= selector < len(models),'Unknown actor scalar selector')
        model = models[selector]
        expected = dict(offset=0,size=len(model.body),kind=row['kind'],release=release,group=selector)
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset',span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'XMIDI/actor fields, placement, fixups or whole-span data classification differ')
