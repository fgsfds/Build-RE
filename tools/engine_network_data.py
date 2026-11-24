"""Named engine/network scalar state and consumer-proved cache-lock bytes."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES,require

DECLARATIONS = {'engine_cache_lock_fields': (('_zerochar', '<B', 0), ('_onechar', '<B', 1)),
 'engine_scalar_fields': (('_moustat', '<B', 0),
                          ('_chainnumpages', '<i', 0),
                          ('_stereofps', '<i', 0),
                          ('_curbrightness', '<i', 0),
                          ('_pic', '<i', 0),
                          ('_artsize', '<i', 0),
                          ('_cachesize', '<i', 0),
                          ('_xdimen', '<i', -1),
                          ('_screen', '<i', 0),
                          ('_tablesloaded', '<B', 0),
                          ('_qsetmode', '<i', 0),
                          ('_transluc', '<i', 0),
                          ('_translucloaded', '<B', 0),
                          ('_capturecount', '<h', 0),
                          ('_editstatus', '<h', 0),
                          ('_artfil', '<i', -1),
                          ('_setviewcnt', '<i', 0)),
 'network_scalar_fields': (('_bDone', '<H', 0),
                           ('_nNodes', '<h', 2),
                           ('_bNetInitted', '<H', 0),
                           ('_nHostNode', '<h', 0),
                           ('_nNetMoveFrames', '<h', 0),
                           ('_bFirstNetMove', '<H', 1),
                           ('_nLastNode', '<h', -1),
                           ('_nPacketProbs', '<h', 0),
                           ('_ser_start', '<h', -1),
                           ('_char_ready', '<h', 0),
                           ('_bPortOpened', '<H', 0),
                           ('_lowmem_seg', '<H', 0),
                           ('_bSlowPort', '<H', 0),
                           ('_bSendBye', '<H', 0),
                           ('_chpush', '<i', -1)),
 'serial_net_counter_fields': (('serial_no_response_count', '<h', 0),
                               ('network_receive_retry_count', '<h', 0))}
SOURCES = {'engine_cache_lock_fields': ('engine_cache_lock_fields.s',
                              'ENGINE_CACHE_LOCK_FIELD'),
 'engine_scalar_fields': ('engine_scalar_fields.s', 'ENGINE_SCALAR_FIELD'),
 'network_scalar_fields': ('network_scalar_fields.s', 'NETWORK_SCALAR_FIELD'),
 'serial_net_counter_fields': ('serial_net_counters.s',
                               'SERIAL_NET_COUNTER_FIELD')}
ORIGINS = {'engine_cache_lock_fields': {'exhumed-eu-retail': {0: 44648, 1: 44649},
                              'powerslave-1996-09-24-modified': {0: 45584,
                                                                 1: 45585},
                              'powerslave-us-retail': {0: 45080, 1: 45081}},
 'engine_scalar_fields': {'exhumed-eu-retail': {0: 44420,
                                                1: 44421,
                                                2: 44426,
                                                3: 44430,
                                                4: 44434,
                                                5: 44438,
                                                6: 44442,
                                                7: 44446,
                                                8: 44450,
                                                9: 44454,
                                                10: 44455,
                                                11: 44459,
                                                12: 44463,
                                                13: 44464,
                                                14: 44642,
                                                15: 44644,
                                                16: 44650},
                          'powerslave-1996-09-24-modified': {0: 45356,
                                                             1: 45357,
                                                             2: 45362,
                                                             3: 45366,
                                                             4: 45370,
                                                             5: 45374,
                                                             6: 45378,
                                                             7: 45382,
                                                             8: 45386,
                                                             9: 45390,
                                                             10: 45391,
                                                             11: 45395,
                                                             12: 45399,
                                                             13: 45400,
                                                             14: 45578,
                                                             15: 45580,
                                                             16: 45586},
                          'powerslave-us-retail': {0: 44852,
                                                   1: 44853,
                                                   2: 44858,
                                                   3: 44862,
                                                   4: 44866,
                                                   5: 44870,
                                                   6: 44874,
                                                   7: 44878,
                                                   8: 44882,
                                                   9: 44886,
                                                   10: 44887,
                                                   11: 44891,
                                                   12: 44895,
                                                   13: 44896,
                                                   14: 45074,
                                                   15: 45076,
                                                   16: 45082}},
 'network_scalar_fields': {'exhumed-eu-retail': {0: 44044,
                                                 1: 44046,
                                                 2: 44048,
                                                 3: 44050,
                                                 4: 44052,
                                                 5: 44054,
                                                 6: 44056,
                                                 7: 44058,
                                                 8: 44112,
                                                 9: 44114,
                                                 10: 44116,
                                                 11: 44122,
                                                 12: 44124,
                                                 13: 44126,
                                                 14: 44129},
                           'powerslave-1996-09-24-modified': {0: 44988,
                                                              1: 44990,
                                                              2: 44992,
                                                              6: 44994,
                                                              8: 45052,
                                                              9: 45054,
                                                              11: 45060,
                                                              12: 45062,
                                                              14: 45065},
                           'powerslave-us-retail': {0: 44476,
                                                    1: 44478,
                                                    2: 44480,
                                                    3: 44482,
                                                    4: 44484,
                                                    5: 44486,
                                                    6: 44488,
                                                    7: 44490,
                                                    8: 44544,
                                                    9: 44546,
                                                    10: 44548,
                                                    11: 44554,
                                                    12: 44556,
                                                    13: 44558,
                                                    14: 44561}},
 'serial_net_counter_fields': {'exhumed-eu-retail': {0: 44141},
                               'powerslave-1996-09-24-modified': {0: 45077,
                                                                  1: 44996},
                               'powerslave-us-retail': {0: 44573}}}
PINS = {'engine_cache_lock_fields': {'exhumed-eu-retail': (2,
                                                    2,
                                                    'b413f47d13ee2fe6c845b2ee141af81de858df4ec549a58b7970bb96645bc8d2',
                                                    'a9d940e5db0f65fc7bacb8172609aaccf847d067fa126011023499e0e51af777'),
                              'powerslave-1996-09-24-modified': (2,
                                                                 2,
                                                                 'b413f47d13ee2fe6c845b2ee141af81de858df4ec549a58b7970bb96645bc8d2',
                                                                 'abf959c02f6a42a1ecb21185018e4a58925b999b5a5157fc520e2dc56589646e'),
                              'powerslave-us-retail': (2,
                                                       2,
                                                       'b413f47d13ee2fe6c845b2ee141af81de858df4ec549a58b7970bb96645bc8d2',
                                                       '25be3c87af0f883f42bd070be9be5df7edb8f75b9fd860250c5909ae98b56dca')},
 'engine_scalar_fields': {'exhumed-eu-retail': (17,
                                                55,
                                                'd91e7a2dd832c1e900f090b4fea8102b9cc1b09691039169751749d9a55e25b6',
                                                'ce9c029c9fd4b92a7a4778491823769c395ee0177dd4a4cc01da3746d14b9816'),
                          'powerslave-1996-09-24-modified': (17,
                                                             55,
                                                             'd91e7a2dd832c1e900f090b4fea8102b9cc1b09691039169751749d9a55e25b6',
                                                             'e2a4a91ebda4e0af4f2095d5536a5c8b36e4ef9a00b177a49c2ff449a8fc2571'),
                          'powerslave-us-retail': (17,
                                                   55,
                                                   'd91e7a2dd832c1e900f090b4fea8102b9cc1b09691039169751749d9a55e25b6',
                                                   'c579c582338d61bd2f17192082a193e9aa0183bc1570109d1ff9bf62d0898cea')},
 'network_scalar_fields': {'exhumed-eu-retail': (15,
                                                 32,
                                                 'df69f9759604f4f2c4e6ce8865eeee5b38db4910b4c1a6a30108240045f59a4f',
                                                 'e0b0da15c3dd2c2e90ae61f4c14dc6e74022fe31b4b4a5c0cf06ecb762d2e4f4'),
                           'powerslave-1996-09-24-modified': (9,
                                                              20,
                                                              '6d4d9663239a6ea5db1179c7d6563c48a88f747c179c2a453f6513c362de6280',
                                                              '8abc76b969e982c7e8c5884d99af26c718dde5f24e4b327142b514b86959a4e1'),
                           'powerslave-us-retail': (15,
                                                    32,
                                                    'df69f9759604f4f2c4e6ce8865eeee5b38db4910b4c1a6a30108240045f59a4f',
                                                    '0185bf60f8a72581921a2f47cc4d402ba76c487bdfd3dd0d35d3144411d52a90')},
 'serial_net_counter_fields': {'exhumed-eu-retail': (1,
                                                     2,
                                                     '96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7',
                                                     '4fbb6b2b7a0614ecdd37708b78ecdf63e414f1053c4540ff7aaf094f6f23344b'),
                               'powerslave-1996-09-24-modified': (2,
                                                                  4,
                                                                  'df3f619804a92fdb4057192dc43dd748ea778adc52bc498ce80524c014b81119',
                                                                  '7a130c7edd958fd43ab1ac0b3395497975eb7a9684dcf8f0d14104b7d0950da2'),
                               'powerslave-us-retail': (1,
                                                        2,
                                                        '96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7',
                                                        'd15133a4049d83b9fb4c01367971672a8fb7a0f9e3c6ad9e94e52099bbb65ed5')}}


@dataclass(frozen=True)
class Field:
    origin: int
    selector: int
    label: str
    body: bytes
    source: str
    selector_name: str

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,**{self.selector_name:self.selector})


def fields(release,kind):
    require(release in RELEASES and kind in SOURCES,'Unknown engine/network field release or kind')
    source,selector_name=SOURCES[kind]
    result={}
    for selector,origin in sorted(ORIGINS[kind][release].items()):
        label,fmt,value=DECLARATIONS[kind][selector]
        result[selector]=Field(origin,selector,label,pack(fmt,value),source,selector_name)
    count,size,body_pin,origin_pin=PINS[kind][release]
    require(len(result)==count and sum(len(f.body) for f in result.values())==size and
            sha256(b''.join(f.body for f in result.values())).hexdigest()==body_pin and
            sha256(pack('<'+str(count)+'I',*(f.origin for f in result.values()))).hexdigest()==origin_pin,
            'Engine/network declarations or placements differ from independent original pins')
    return result


def verify_fields(span,row,code=None):
    kind=row.get('kind')
    models=fields(row.get('release'),kind)
    selector=row.get('field')
    require(type(selector) is int and selector in models,'Unavailable engine/network scalar field')
    model=models[selector]
    origin=span.get('object_relative_offset',span['offset'])
    expected=dict(offset=0,size=len(model.body),kind=kind,release=row['release'],field=selector)
    require(span.get('object')==3 and span['source']==model.source and origin==model.origin and
            span['size']==len(model.body) and span.get('bindings')==model.bindings and row==expected and
            span.get('data_ranges')==[expected] and not span['relocations'] and
            (code is None or code==model.body),
            'Engine/network field extent, binding, fixups or complete classification differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid physical-object page context')
