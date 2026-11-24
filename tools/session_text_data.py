"""Fixed-width session fields and release-specific, consumer-proved text."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES,require

SESSION_FIELDS = (('<h', (0,)), ('<4h', (0, 0, 0, 10)), ('<H', (0,)), ('<B', (0,)))
TEXTS = {'eu_cd_driver_text_fields': ('No MSCDEX driver installed!\n',),
 'player_status_literal_fields': ('Weapon power is about to expire',
                                  'Invisibility is about to expire',
                                  'Invincibility is about to expire',
                                  'Mask is about to expire',
                                  'OFF',
                                  'ON'),
 'september_input_constant_fields': ('Player %d has lost network communication',
                                     'drastically mismatched move numbers from '
                                     'node %d (mine=%d  theirs=%d)\n',
                                     'UpdateInputs(): Got an ACK from node %d '
                                     'for old move %d\n'),
 'status_camera_title_fields': ('S E R P E N T   C A M',)}
SOURCES = {'anonymous_session_fields': ('anonymous_session_fields.s',
                              'ANONYMOUS_SESSION_GROUP',
                              'group'),
 'eu_cd_driver_text_fields': ('eu_cd_driver_text.s', None, None),
 'player_status_literal_fields': ('player_status_literals.s',
                                  'PLAYER_STATUS_FIELD',
                                  'field'),
 'september_input_constant_fields': ('september_input_constants.s',
                                     'SEPTEMBER_INPUT_CONSTANT_FIELD',
                                     'field'),
 'status_camera_title_fields': ('status_camera_title.s', None, None)}
ORIGINS = {'anonymous_session_fields': {'exhumed-eu-retail': {0: 25810,
                                                    1: 25830,
                                                    2: 44108,
                                                    3: 44128},
                              'powerslave-1996-09-24-modified': {0: 26558,
                                                                 1: 26582,
                                                                 2: 45048,
                                                                 3: 45064},
                              'powerslave-us-retail': {0: 26010,
                                                       1: 26030,
                                                       2: 44540,
                                                       3: 44560}},
 'eu_cd_driver_text_fields': {'exhumed-eu-retail': {0: 13552},
                              'powerslave-1996-09-24-modified': {},
                              'powerslave-us-retail': {}},
 'player_status_literal_fields': {'exhumed-eu-retail': {4: 1286, 5: 1290},
                                  'powerslave-1996-09-24-modified': {0: 1092,
                                                                     1: 1124,
                                                                     2: 1156,
                                                                     3: 1311,
                                                                     4: 1189,
                                                                     5: 1193},
                                  'powerslave-us-retail': {4: 1278, 5: 1282}},
 'september_input_constant_fields': {'exhumed-eu-retail': {},
                                     'powerslave-1996-09-24-modified': {0: 4443,
                                                                        1: 4484,
                                                                        2: 4555},
                                     'powerslave-us-retail': {}},
 'status_camera_title_fields': {'exhumed-eu-retail': {0: 14488},
                                'powerslave-1996-09-24-modified': {0: 15536},
                                'powerslave-us-retail': {0: 14980}}}
PINS = {'anonymous_session_fields': {'exhumed-eu-retail': (4,
                                                    13,
                                                    '1d24889312120e0e0eaa637d3b6f642c7d6f6d7ac671e2fb58145c065bc42954',
                                                    '639c1d9e473b643e6519c98b24a5b6af1dc7f66f68d0e8d55dc4419653cd24c3'),
                              'powerslave-1996-09-24-modified': (4,
                                                                 13,
                                                                 '1d24889312120e0e0eaa637d3b6f642c7d6f6d7ac671e2fb58145c065bc42954',
                                                                 'c6a09a9b62cdaa3d6116eaf7d9bfd5c63d1a8df0062ddf33eb3da818cdffd557'),
                              'powerslave-us-retail': (4,
                                                       13,
                                                       '1d24889312120e0e0eaa637d3b6f642c7d6f6d7ac671e2fb58145c065bc42954',
                                                       '73b5783f0b31e11181d4930fd9de6bb4337fd6f145bd752ca13fdfa401d8d0cd')},
 'eu_cd_driver_text_fields': {'exhumed-eu-retail': (1,
                                                    29,
                                                    '2ba940f5addf1cfa1f6256ee8781835315fd70ce995201fda6db37ac4b1d4122',
                                                    '6108d04eb88b4338bf1224ba76013cc666eb20cd8e3f26e259870d76cacbdb42'),
                              'powerslave-1996-09-24-modified': (0,
                                                                 0,
                                                                 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                                 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
                              'powerslave-us-retail': (0,
                                                       0,
                                                       'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                       'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')},
 'player_status_literal_fields': {'exhumed-eu-retail': (2,
                                                        7,
                                                        '662d651c12399544a67d0413330e48915d4baa8947855bafec96a0f369ce2b89',
                                                        'a81737694709b4adedeb80cd50caf20543456cd1538b01eaa49a4534a1abbd46'),
                                  'powerslave-1996-09-24-modified': (6,
                                                                     128,
                                                                     '44bdb9e5a698cac3f3fb1244de96c852119e298cf3d647a6962ac43c3df56180',
                                                                     'b71c22608f2975fdca2f1d8dd6bdb902047b3b9fb7abe9ff0e575cd249cff928'),
                                  'powerslave-us-retail': (2,
                                                           7,
                                                           '662d651c12399544a67d0413330e48915d4baa8947855bafec96a0f369ce2b89',
                                                           '98d6b7a4c9efed75e92ac0e491e40b109c5a51acc7dee9d397ca60316b9d9ed7')},
 'september_input_constant_fields': {'exhumed-eu-retail': (0,
                                                           0,
                                                           'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                           'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
                                     'powerslave-1996-09-24-modified': (3,
                                                                        169,
                                                                        '2b675c99a04ecda183b7e8b0ef40c2e87a3d4d063c577e7a5e275562aa959c40',
                                                                        'ac3372a2643d4ec5bf27a6a4a088c47d43e00475f86387d16690162e0a473cdb'),
                                     'powerslave-us-retail': (0,
                                                              0,
                                                              'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                              'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')},
 'status_camera_title_fields': {'exhumed-eu-retail': (1,
                                                      22,
                                                      '3b4575314df65f0b5cb64a17775fc7943b631aaa7ceaf392ea0bb6e53385da46',
                                                      'c7e331ffac583108c48a261c18041026be6040976186b53e17ea508ee2573824'),
                                'powerslave-1996-09-24-modified': (1,
                                                                   22,
                                                                   '3b4575314df65f0b5cb64a17775fc7943b631aaa7ceaf392ea0bb6e53385da46',
                                                                   '5e688c84839e43dc08b987c0242086d52a959bae9f089d2ed8e720d689184f32'),
                                'powerslave-us-retail': (1,
                                                         22,
                                                         '3b4575314df65f0b5cb64a17775fc7943b631aaa7ceaf392ea0bb6e53385da46',
                                                         '807c0eb6310032be9723ca9ef7c276cecd3b8f231fea3867db957fa447306b47')}}
SOURCE_KINDS = {source:kind for kind,(source,macro,key) in SOURCES.items()}



@dataclass(frozen=True)
class Field:
    origin: int
    selector: int
    body: bytes
    source: str
    macro: str | None

    @property
    def bindings(self):
        result=dict(CODE_ORG=self.origin)
        if self.macro is not None: result[self.macro]=self.selector
        return result


def fields(release,kind):
    require(release in RELEASES and kind in SOURCES,'Unknown session/text release or kind')
    source,macro,row_key=SOURCES[kind]
    result={}
    for selector,origin in sorted(ORIGINS[kind][release].items()):
        if kind=='anonymous_session_fields':
            fmt,initial=SESSION_FIELDS[selector]
            body=pack(fmt,*initial)
        else:
            text=TEXTS[kind][selector]
            require(text and all(0<ord(c)<128 for c in text),'Diagnostic must be complete ASCII without embedded NUL')
            body=text.encode('ascii')+b'\0'
        result[selector]=Field(origin,selector,body,source,macro)
    count,size,body_pin,origin_pin=PINS[kind][release]
    require(len(result)==count and sum(len(f.body) for f in result.values())==size and
            sha256(b''.join(f.body for f in result.values())).hexdigest()==body_pin and
            sha256(pack('<'+str(count)+'I',*(f.origin for f in result.values()))).hexdigest()==origin_pin,
            'Session fields or diagnostic placements differ from independent original pins')
    return result


def verify_fields(span,row,code=None):
    kind=row.get('kind');models=fields(row.get('release'),kind)
    source,macro,row_key=SOURCES[kind]
    selector=row.get(row_key) if row_key is not None else 0
    require(type(selector) is int and selector in models,'Unavailable session/text field')
    model=models[selector];origin=span.get('object_relative_offset',span['offset'])
    expected=dict(offset=0,size=len(model.body),kind=kind,release=row['release'])
    if row_key is not None: expected[row_key]=selector
    require(span.get('object')==3 and span['source']==source and origin==model.origin and
            span['size']==len(model.body) and span.get('bindings')==model.bindings and row==expected and
            span.get('data_ranges')==[expected] and not span['relocations'] and
            (code is None or code==model.body),
            'Session/text field extent, binding, fixups or complete classification differs')
    delta=span['offset']-origin
    require(delta>=0 and delta%4096==0,'Invalid physical-object page context')
