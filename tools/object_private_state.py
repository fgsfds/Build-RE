"""Two published function-local statics retained in retail object.c DATA."""
from hashlib import sha256
from struct import pack
from pointer_bank_data import require

ORIGINS={'powerslave-us-retail':26702,'exhumed-eu-retail':26502}
BYTE_PIN='b0f66adc83641586656866813fd9dd0b8ebb63796075661ba45d1aa8089e1d44'
ORIGIN_PIN='b6bc29f37fa2b97b1e3b9da5a7af087e762c93c706e65473752359b965b1f45d'


def initial_state():
    dim_lights_phase,finale_tick_count=0,0
    body=pack('<hi',dim_lights_phase,finale_tick_count)
    require(sha256(body).hexdigest()==BYTE_PIN and
            sha256(pack('<2I',*ORIGINS.values())).hexdigest()==ORIGIN_PIN,
            'Object private state or placement differs from original pins')
    return body


def verify_fields(span,row,code=None):
    release=row.get('release')
    require(release in ORIGINS,'Object private state requires a retail release')
    expected=dict(offset=0,size=6,kind='object_private_state_fields',release=release)
    require(span.get('object')==3 and span['source']=='object_private_state.s' and
            span.get('object_relative_offset',span['offset'])==ORIGINS[release] and span['size']==6 and
            span.get('bindings')==dict(CODE_ORG=ORIGINS[release]) and row==expected and
            span.get('data_ranges')==[expected] and not span['relocations'] and
            (code is None or code==initial_state()),
            'Object private state fields, extent, bindings, fixups or classification differ')
