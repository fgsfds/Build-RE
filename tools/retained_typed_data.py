"""Retained typed initializers and configuration-selected serial word cells."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES, require

SOURCE = 'retained_typed_fields.s'
KIND = 'retained_typed_initializers'
DECLARATIONS = (('_bTintPal', 'h', (1,)),
 ('_active_song', 'h', (-1,)),
 ('_nModemPlayer', 'i', (-1,)),
 ('_lifepages', 'h', (4,)),
 ('_lifeframe', 'h', (0,)),
 ('_weaponnum', 'h', (0,)),
 ('_hurtpages', 'h', (0,)),
 ('_hurtstate', 'h', (0,)),
 ('_hurtframe', 'h', (0,)),
 ('_droppages', 'h', (0,)),
 ('_dropstate', 'h', (0,)),
 ('_dropframe', 'h', (0,)),
 ('_dropanim', 'h', (0,)),
 ('_gunnew', 'h', (0,)),
 ('_gunnum', 'h', (0,)),
 ('_gundelay', 'h', (6,)),
 ('_guntimer', 'h', (90,)),
 ('_gun0pages', 'h', (0,)),
 ('_gun0state', 'h', (0,)),
 ('_gun0frame', 'h', (0,)),
 ('_gun1frame', 'h', (0,)),
 ('_gun1state', 'h', (0,)),
 ('_shotindex', 'h', (0,)),
 ('_shotframe', 'h', (0,)),
 ('_itemindex', 'h', (0,)),
 ('_itemframe', 'h', (0,)),
 ('_itemstate', 'h', (0,)),
 ('_itemlast', 'h', (0,)),
 ('_itemmode', 'h', (0,)),
 ('_ItemLookup', 'h', (91, 72, 68, 76, 87, 79, 83, 67)),
 ('_ItemPopin', 'h', (93, 75, 71, 78, 90, 82, 86, 67)),
 ('_ItemPopout', 'h', (92, 74, 70, 77, 89, 81, 85, 67)),
 ('_DropLookup', 'h', (99, 103, 107, 111, 115, 119, 123, 67)),
 ('_Select',
  'h',
  (93,
   91,
   92,
   75,
   72,
   74,
   71,
   68,
   70,
   78,
   76,
   77,
   90,
   87,
   89,
   82,
   79,
   81,
   86,
   83,
   85)),
 ('serial_com_port_1_io_base', 'h', (1016,)),
 ('serial_com_port_3_io_base', 'h', (1000,)))
ORIGINS = {'exhumed-eu-retail': (25736,
                       28546,
                       28560,
                       44188,
                       44190,
                       44198,
                       44200,
                       44202,
                       44204,
                       44206,
                       44208,
                       44210,
                       44212,
                       44214,
                       44216,
                       44218,
                       44220,
                       44222,
                       44224,
                       44226,
                       44228,
                       44230,
                       44232,
                       44234,
                       44236,
                       44238,
                       44240,
                       44242,
                       44244,
                       44248,
                       44264,
                       44280,
                       44296,
                       44312,
                       44133,
                       44137),
 'powerslave-1996-09-24-modified': (26492,
                                    29266,
                                    29280,
                                    45124,
                                    45126,
                                    45134,
                                    45136,
                                    45138,
                                    45140,
                                    45142,
                                    45144,
                                    45146,
                                    45148,
                                    45150,
                                    45152,
                                    45154,
                                    45156,
                                    45158,
                                    45160,
                                    45162,
                                    45164,
                                    45166,
                                    45168,
                                    45170,
                                    45172,
                                    45174,
                                    45176,
                                    45178,
                                    45180,
                                    45184,
                                    45200,
                                    45216,
                                    45232,
                                    45248,
                                    45069,
                                    45073),
 'powerslave-us-retail': (25936,
                          28746,
                          28760,
                          44620,
                          44622,
                          44630,
                          44632,
                          44634,
                          44636,
                          44638,
                          44640,
                          44642,
                          44644,
                          44646,
                          44648,
                          44650,
                          44652,
                          44654,
                          44656,
                          44658,
                          44660,
                          44662,
                          44664,
                          44666,
                          44668,
                          44670,
                          44672,
                          44674,
                          44676,
                          44680,
                          44696,
                          44712,
                          44728,
                          44744,
                          44565,
                          44569)}
PINS = {'exhumed-eu-retail': (36,
                       170,
                       'e1ce198fe0b47cbce6acd670bf3ec353d58f44e403f16243c7f583f73defb16e',
                       'dab8448465a1ba437c8aff4b676f8e97e2c69f26f8a536b342eb15d8d4b30de8'),
 'powerslave-1996-09-24-modified': (36,
                                    170,
                                    'e1ce198fe0b47cbce6acd670bf3ec353d58f44e403f16243c7f583f73defb16e',
                                    '5341518f5e461a543ab938891fffed9cc2742ca84e399362a75c6719420e6f71'),
 'powerslave-us-retail': (36,
                          170,
                          'e1ce198fe0b47cbce6acd670bf3ec353d58f44e403f16243c7f583f73defb16e',
                          '25cbbfe50334fd2ebd96d7b7027a48c6c41c5acb532558207d171d90c24620bc')}

@dataclass(frozen=True)
class Field:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,RETAINED_TYPED_FIELD=self.selector)

def fields(release):
    require(release in RELEASES,'Unknown retained typed release')
    require(len(DECLARATIONS)==36 and len(ORIGINS[release])==36,'Retained declaration count differs')
    result={}
    for i,(name,fmt,initial) in enumerate(DECLARATIONS):
        require(fmt in ('h','i') and initial and all(type(v) is int for v in initial),
                'Invalid retained integer declaration')
        result[i]=Field(ORIGINS[release][i],i,pack('<'+fmt*len(initial),*initial))
    count,size,body_pin,origin_pin=PINS[release]
    require(len(result)==count and sum(len(f.body) for f in result.values())==size and
            sha256(b''.join(f.body for f in result.values())).hexdigest()==body_pin and
            sha256(pack('<36I',*(f.origin for f in result.values()))).hexdigest()==origin_pin,
            'Retained declarations or placement differ from independent original pins')
    return result

def verify_fields(span,row,code=None):
    release=row.get('release');models=fields(release);selector=row.get('field')
    require(type(selector) is int and selector in models,'Invalid retained typed selector')
    model=models[selector];origin=span.get('object_relative_offset',span['offset'])
    delta=span['offset']-origin
    expected=dict(offset=0,size=len(model.body),kind=KIND,release=release,field=selector)
    require(span.get('object')==3 and span['source']==SOURCE and origin==model.origin and
            span['size']==len(model.body) and span.get('bindings')==model.bindings and
            row==expected and span.get('data_ranges')==[expected] and span['relocations']==[] and
            delta>=0 and delta%4096==0 and (code is None or code==model.body),
            'Retained typed field extent, release, binding, fixups or classification differs')
