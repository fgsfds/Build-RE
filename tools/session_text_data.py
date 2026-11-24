"""Fixed-width session fields and release-specific, consumer-proved text."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES,require

SESSION_FIELDS = (('<h', (0,)), ('<4h', (0, 0, 0, 10)), ('<H', (0,)), ('<B', (0,)))
TEXTS = {'eu_cd_driver_text_fields': ('No MSCDEX driver installed!\n',),
 'filename_extension_fields': ('.map', '.xmi', '.voc'),
 'mono_open_banner_fields': ('Mono screen on the air!\n',),
 'player_status_literal_fields': ('Weapon power is about to expire',
                                  'Invisibility is about to expire',
                                  'Invincibility is about to expire',
                                  'Mask is about to expire',
                                  'OFF',
                                  'ON'),
 'ruins_toggle_text_fields': ('ON', 'OFF'),
 'september_input_constant_fields': ('Player %d has lost network communication',
                                     'drastically mismatched move numbers from '
                                     'node %d (mine=%d  theirs=%d)\n',
                                     'UpdateInputs(): Got an ACK from node %d '
                                     'for old move %d\n'),
 'september_net_prompt_fields': ('Waiting for player...',),
 'september_serial_completion_fields': ('UpdateSerialInputs() done...\n',),
 'september_serial_contact_copy_fields': ("InitSerial(): Contact made, I'm "
                                          'player %d\n',),
 'september_switch_message_fields': ('You do not have the key for this door',),
 'status_camera_title_fields': ('S E R P E N T   C A M',),
 'torch_cd_text_fields': ('Torch is ',
                          'LIT',
                          'OUT',
                          'lit',
                          'out',
                          'X:pwrslave.lid')}
SOURCES = {'anonymous_session_fields': ('anonymous_session_fields.s',
                              'ANONYMOUS_SESSION_GROUP',
                              'group'),
 'eu_cd_driver_text_fields': ('eu_cd_driver_text.s', None, None),
 'filename_extension_fields': ('filename_extensions.s',
                               'FILENAME_EXTENSION_FIELD',
                               'field'),
 'mono_open_banner_fields': ('mono_open_banner.s', None, None),
 'player_status_literal_fields': ('player_status_literals.s',
                                  'PLAYER_STATUS_FIELD',
                                  'field'),
 'ruins_toggle_text_fields': ('ruins_toggle_text.s',
                              'RUINS_TOGGLE_FIELD',
                              'field'),
 'september_input_constant_fields': ('september_input_constants.s',
                                     'SEPTEMBER_INPUT_CONSTANT_FIELD',
                                     'field'),
 'september_net_prompt_fields': ('september_net_prompt.s', None, None),
 'september_serial_completion_fields': ('september_serial_completion.s',
                                        None,
                                        None),
 'september_serial_contact_copy_fields': ('september_serial_contact_copy.s',
                                          None,
                                          None),
 'september_switch_message_fields': ('september_switch_message.s', None, None),
 'status_camera_title_fields': ('status_camera_title.s', None, None),
 'torch_cd_text_fields': ('torch_cd_text.s', 'TORCH_CD_TEXT_FIELD', 'field')}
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
 'filename_extension_fields': {'exhumed-eu-retail': {0: 670, 1: 675, 2: 4344},
                               'powerslave-1996-09-24-modified': {0: 602,
                                                                  1: 607,
                                                                  2: 4151},
                               'powerslave-us-retail': {0: 662,
                                                        1: 667,
                                                        2: 4336}},
 'mono_open_banner_fields': {'exhumed-eu-retail': {0: 6140},
                             'powerslave-1996-09-24-modified': {0: 6248},
                             'powerslave-us-retail': {0: 6132}},
 'player_status_literal_fields': {'exhumed-eu-retail': {4: 1286, 5: 1290},
                                  'powerslave-1996-09-24-modified': {0: 1092,
                                                                     1: 1124,
                                                                     2: 1156,
                                                                     3: 1311,
                                                                     4: 1189,
                                                                     5: 1193},
                                  'powerslave-us-retail': {4: 1278, 5: 1282}},
 'ruins_toggle_text_fields': {'exhumed-eu-retail': {0: 4, 1: 7},
                              'powerslave-1996-09-24-modified': {0: 16, 1: 19},
                              'powerslave-us-retail': {0: 4, 1: 7}},
 'september_input_constant_fields': {'exhumed-eu-retail': {},
                                     'powerslave-1996-09-24-modified': {0: 4443,
                                                                        1: 4484,
                                                                        2: 4555},
                                     'powerslave-us-retail': {}},
 'september_net_prompt_fields': {'exhumed-eu-retail': {},
                                 'powerslave-1996-09-24-modified': {0: 13522},
                                 'powerslave-us-retail': {}},
 'september_serial_completion_fields': {'exhumed-eu-retail': {},
                                        'powerslave-1996-09-24-modified': {0: 15265},
                                        'powerslave-us-retail': {}},
 'september_serial_contact_copy_fields': {'exhumed-eu-retail': {},
                                          'powerslave-1996-09-24-modified': {0: 14618},
                                          'powerslave-us-retail': {}},
 'september_switch_message_fields': {'exhumed-eu-retail': {},
                                     'powerslave-1996-09-24-modified': {0: 1751},
                                     'powerslave-us-retail': {}},
 'status_camera_title_fields': {'exhumed-eu-retail': {0: 14488},
                                'powerslave-1996-09-24-modified': {0: 15536},
                                'powerslave-us-retail': {0: 14980}},
 'torch_cd_text_fields': {'exhumed-eu-retail': {1: 1014, 2: 1018},
                          'powerslave-1996-09-24-modified': {0: 936,
                                                             3: 946,
                                                             4: 950,
                                                             5: 13836},
                          'powerslave-us-retail': {1: 1006, 2: 1010}}}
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
 'filename_extension_fields': {'exhumed-eu-retail': (3,
                                                     15,
                                                     'a0ba0b3aaeb97218684a85baa3606c1ec62242ee773884b59f321d2e45c004d7',
                                                     '837d31ed3058278f00b5ed8334663cba871ecdd7c805afe7e0e528db826315d5'),
                               'powerslave-1996-09-24-modified': (3,
                                                                  15,
                                                                  'a0ba0b3aaeb97218684a85baa3606c1ec62242ee773884b59f321d2e45c004d7',
                                                                  '1eba75d3d23d61594fb0e154418a51be6f7b403ab1a224e848868e3e62367d78'),
                               'powerslave-us-retail': (3,
                                                        15,
                                                        'a0ba0b3aaeb97218684a85baa3606c1ec62242ee773884b59f321d2e45c004d7',
                                                        '5647fe3ef4138046752207363b6baefaff2fd9fb373aef83fe26a75584d6a109')},
 'mono_open_banner_fields': {'exhumed-eu-retail': (1,
                                                   25,
                                                   'c2bc16f52b5000d6c4996fefe94adb7590298f0300fea05c7a71f70f6f13b95c',
                                                   'a2b41f0e2830ce72fa8b22d0d109ac213c7c931d3c81b3bc13ac11e9da805ef0'),
                             'powerslave-1996-09-24-modified': (1,
                                                                25,
                                                                'c2bc16f52b5000d6c4996fefe94adb7590298f0300fea05c7a71f70f6f13b95c',
                                                                'fdaa7d5488b0bba300e72740a102c7d34eb640e3fe03b8a3fc2718723c7b96e2'),
                             'powerslave-us-retail': (1,
                                                      25,
                                                      'c2bc16f52b5000d6c4996fefe94adb7590298f0300fea05c7a71f70f6f13b95c',
                                                      '64f662a506f8661e507faf7380bed5bafd381f05ea75d5788b6666134286ef0e')},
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
 'ruins_toggle_text_fields': {'exhumed-eu-retail': (2,
                                                    7,
                                                    'f85b710d7bf91269ec6437f4193af96f665fa59ddd4a70214597e9606809ddb8',
                                                    '3571bcf1ed296b538cb38d79ad61943b4c4a5d6109ed9a546734fc318d67ed7d'),
                              'powerslave-1996-09-24-modified': (2,
                                                                 7,
                                                                 'f85b710d7bf91269ec6437f4193af96f665fa59ddd4a70214597e9606809ddb8',
                                                                 'a16efb1034f2e3923c052b75c4acf4af1bb037da2861866a29e7ef7005eacc80'),
                              'powerslave-us-retail': (2,
                                                       7,
                                                       'f85b710d7bf91269ec6437f4193af96f665fa59ddd4a70214597e9606809ddb8',
                                                       '3571bcf1ed296b538cb38d79ad61943b4c4a5d6109ed9a546734fc318d67ed7d')},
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
 'september_net_prompt_fields': {'exhumed-eu-retail': (0,
                                                       0,
                                                       'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                       'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
                                 'powerslave-1996-09-24-modified': (1,
                                                                    22,
                                                                    '087a15dc3ed662b6515c3437468e141470ed2f8309906f54ce2752b12ff15328',
                                                                    '74fb34dee5cdde6f70ffa3dd857996e5e6349ded35fbc0264600e3326d65b498'),
                                 'powerslave-us-retail': (0,
                                                          0,
                                                          'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                          'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')},
 'september_serial_completion_fields': {'exhumed-eu-retail': (0,
                                                              0,
                                                              'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                              'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
                                        'powerslave-1996-09-24-modified': (1,
                                                                           30,
                                                                           'd85c20c2f8945e1fb3ec6465fa87b052ba0c3167e79183c5e0b72b556226c1a3',
                                                                           'fe5b9adc8abf6b3f1a7b2cddcdc08af375555fb82c9f31b87d36101000c7cf1b'),
                                        'powerslave-us-retail': (0,
                                                                 0,
                                                                 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                                 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')},
 'september_serial_contact_copy_fields': {'exhumed-eu-retail': (0,
                                                                0,
                                                                'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                                'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
                                          'powerslave-1996-09-24-modified': (1,
                                                                             43,
                                                                             '802ecfdcaa94061ddb000a14f37bc2a08af31e3a162f8780248c115a57b1f064',
                                                                             'af2f90d47839fed1e8b62f2a9696e695f3c0368b5345d3972a6aba4936c7788d'),
                                          'powerslave-us-retail': (0,
                                                                   0,
                                                                   'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                                   'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')},
 'september_switch_message_fields': {'exhumed-eu-retail': (0,
                                                           0,
                                                           'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                                                           'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
                                     'powerslave-1996-09-24-modified': (1,
                                                                        38,
                                                                        '7aed5bf16ea818e22441e9aa85467a6dcf8f6a897f8e07cb655864b4d9ad5be4',
                                                                        '369f8232f48b7eacb66a196918cf13096819877a020be2e05412be1f4018c02e'),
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
                                                         '807c0eb6310032be9723ca9ef7c276cecd3b8f231fea3867db957fa447306b47')},
 'torch_cd_text_fields': {'exhumed-eu-retail': (2,
                                                8,
                                                '858589b0799ddc2b72ff625f2c6a134fbee4df4cdac428c8e81cdb2a283c0eac',
                                                '59d60b10803fe41e877f32628b424122bf22915f3e52efeb4fee5794c43cc6a6'),
                          'powerslave-1996-09-24-modified': (4,
                                                             33,
                                                             'd8ff396df8bb3b1d059770648fe96bbea82bfb57974430281be5b3308f05f34b',
                                                             'b03a4d656b3c4279844260d61cdf0f3ef364856fd83bfc5dd0920c081df91c77'),
                          'powerslave-us-retail': (2,
                                                   8,
                                                   '858589b0799ddc2b72ff625f2c6a134fbee4df4cdac428c8e81cdb2a283c0eac',
                                                   '8d321fcf9f1748d423d43a0f9196a4bddcf19dcb5eca1995ab1417dbf9138250')}}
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
