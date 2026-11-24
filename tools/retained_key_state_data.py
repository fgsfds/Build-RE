"""Retained four-key HUD state, with independently pinned word extents."""
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES, require

KIND = 'retained_key_state_fields'
SOURCE = 'retained_key_state.s'
FIELDS = tuple((f'_key{i}{part}', 0) for i in range(4) for part in ('pages','state','frame'))
ORIGINS = {'exhumed-eu-retail': 44164,
 'powerslave-1996-09-24-modified': 45100,
 'powerslave-us-retail': 44596}
BODY_PIN = '9d908ecfb6b256def8b49a7c504e6c889c4b0e41fe6ce3e01863dd7b61a20aa0'

def body():
    require(len(FIELDS)==12 and tuple(n for n,v in FIELDS)==tuple(f'_key{i}{part}' for i in range(4) for part in ('pages','state','frame')),
            'Retained key state names/order differ')
    result=b''.join(pack('<H',value) for name,value in FIELDS)
    require(len(result)==24 and sha256(result).hexdigest()==BODY_PIN,
            'Retained key state initializer differs from original pin')
    return result

def verify_fields(span,row,code=None):
    release=row.get('release')
    require(release in RELEASES,'Unknown retained key state release')
    origin=span.get('object_relative_offset',span['offset'])
    delta=span['offset']-origin
    expected=dict(offset=0,size=24,kind=KIND,release=release)
    require(span.get('object')==3 and span['source']==SOURCE and origin==ORIGINS[release] and
            span['size']==24 and span.get('bindings')==dict(CODE_ORG=origin) and
            row==expected and span.get('data_ranges')==[expected] and span['relocations']==[] and
            delta>=0 and delta%4096==0 and (code is None or code==body()),
            'Retained key state extent, release, binding, fixups or classification differs')
