"""Original-consumer-proved Miles indentation byte, version and INI key."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES, require

TRACE_INDENT_MARKER = 0xfa
SOURCE_KINDS = {'miles_debug_text.s': 'miles_debug_text_fields'}
ORIGINS = {'exhumed-eu-retail': (19049, 19160, 23934),
 'powerslave-1996-09-24-modified': (20097, 20208, 24982),
 'powerslave-us-retail': (19541, 19652, 24426)}
PINS = {'exhumed-eu-retail': (3,
                       11,
                       '8a57e519f1df1a7c4bc3f5a20a148eecd7e62b204b2357a86cdf067ff4d7c25d',
                       '8e45ec2c469405840fbba45f821ffa5e0db3279ab5c5d856c661259fadf32271'),
 'powerslave-1996-09-24-modified': (3,
                                    11,
                                    '8a57e519f1df1a7c4bc3f5a20a148eecd7e62b204b2357a86cdf067ff4d7c25d',
                                    '325289b7942ca65211265bfbe91dc1e011caf65d2a227be562037e9c04ba62d6'),
 'powerslave-us-retail': (3,
                          11,
                          '8a57e519f1df1a7c4bc3f5a20a148eecd7e62b204b2357a86cdf067ff4d7c25d',
                          'f4bd752f50eb2593f1e6849723f89960fd32751f741f0fa60f166895925e5e91')}


@dataclass(frozen=True)
class Field:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,MILES_DEBUG_TEXT_FIELD=self.selector)


def fields(release):
    require(release in RELEASES,'Unknown Miles debug release')
    bodies=(pack('<BB',TRACE_INDENT_MARKER,0), b'3.02\0', b'IRQ\0')
    result={i:Field(origin,i,body) for i,(origin,body) in enumerate(zip(ORIGINS[release],bodies,strict=True))}
    count,size,body_pin,origin_pin=PINS[release]
    require(len(result)==count and sum(len(f.body) for f in result.values())==size and
        sha256(b''.join(f.body for f in result.values())).hexdigest()==body_pin and
        sha256(pack('<3I',*(f.origin for f in result.values()))).hexdigest()==origin_pin,
        'Miles debug initializers or origins differ from independent original pins')
    return result


def verify_fields(span,row,code=None):
    release=row.get('release');models=fields(release);selector=row.get('field')
    require(type(selector) is int and selector in models,'Unknown Miles debug field')
    model=models[selector];origin=span.get('object_relative_offset',span['offset'])
    expected=dict(offset=0,size=len(model.body),kind='miles_debug_text_fields',release=release,field=selector)
    require(span.get('object')==3 and span['source']=='miles_debug_text.s' and
        origin==model.origin and span['size']==len(model.body) and
        span.get('bindings')==model.bindings and all(type(v) is int for v in span['bindings'].values()) and
        row==expected and span.get('data_ranges')==[expected] and not span['relocations'] and
        (code is None or code==model.body),
        'Miles debug extent, complete classification, bindings, body or fixups differ')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid Miles debug physical-page context')
