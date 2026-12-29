"""Proved initialized gun-slot storage and consumer-bound control diagnostics."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES, require

GUN_ORIGINS = {'exhumed-eu-retail': 26932,
 'powerslave-1996-09-24-modified': 27668,
 'powerslave-us-retail': 27132}
CONTROL_ORIGINS = {'exhumed-eu-retail': (18880, 18948),
 'powerslave-1996-09-24-modified': (19928, 19996),
 'powerslave-us-retail': (19372, 19440)}
PINS = {'control_diagnostic_fields': {'exhumed-eu-retail': (2,
                                                     97,
                                                     '2d75b93386ad0f0b3ac0c0c8bf2768c525030b7f28b677592aa5f049c697de0b',
                                                     '25e7cf85cad25510f4c68196191693a071245970f7ce69ddd08af624ca04ab19'),
                               'powerslave-1996-09-24-modified': (2,
                                                                  97,
                                                                  '2d75b93386ad0f0b3ac0c0c8bf2768c525030b7f28b677592aa5f049c697de0b',
                                                                  '3cb977ab5a2a2522bf1df8d0c896ed67f15f541370025ee0015467a2c328f69e'),
                               'powerslave-us-retail': (2,
                                                        97,
                                                        '2d75b93386ad0f0b3ac0c0c8bf2768c525030b7f28b677592aa5f049c697de0b',
                                                        'cd64c5a3d4f7f9605522ecd0eb28a8e33917e1a166adc6502e754378cc02f049')},
 'gun_record_storage_fields': {'exhumed-eu-retail': (28,
                                                     534,
                                                     '2bcf0e18c874992fd978b009291ab10b79587db9ed5a9f9c70f69d6742369067',
                                                     '17b103daecbe73b61d8def64c94739ae91c82417c496c3bce08563380cd0d8d6'),
                               'powerslave-1996-09-24-modified': (28,
                                                                  534,
                                                                  '2bcf0e18c874992fd978b009291ab10b79587db9ed5a9f9c70f69d6742369067',
                                                                  'e8bbe2895c7e3a62fc614156b6c473fc236628c9b7c330cd44f768683cf83265'),
                               'powerslave-us-retail': (28,
                                                        534,
                                                        '2bcf0e18c874992fd978b009291ab10b79587db9ed5a9f9c70f69d6742369067',
                                                        '20f403090c2f32142082612e75dcadcbba08c8fb42664100426de1b8f8c6cbb7')}}

SOURCE_KINDS = {'gun_record_storage.s': 'gun_record_storage_fields',
                'control_diagnostics.s': 'control_diagnostic_fields'}
CONTROL_TEXT = ('CONTROL_MapButton : button %d out of valid range for %d buttons.',
                'CONTROL_Startup: Mouse Present\n')
# count, assembly stride, previously verified typed-prefix width.
SLOTS = ((17, 1 << 5, 20), (11, 1 << 6, 34))


@dataclass(frozen=True)
class Field:
    origin: int
    body: bytes
    bindings: dict
    classification: dict


def fields(release, kind):
    require(release in RELEASES and kind in SOURCE_KINDS.values(),
            'Unknown gun storage/control release or kind')
    result = {}
    if kind == 'gun_record_storage_fields':
        # nMinAmmo has seven words, followed by the two complete slot arrays.
        table = GUN_ORIGINS[release] + 7 * 2
        for cls, (count, stride, prefix) in enumerate(SLOTS):
            for row in range(count):
                origin = table + row * stride + prefix
                body = bytes(stride - prefix)
                classification = dict(offset=0, size=len(body), kind=kind,
                                      release=release, row=row)
                classification['class'] = cls
                result[cls, row] = Field(origin, body,
                    dict(CODE_ORG=origin, GUN_STORAGE_CLASS=cls), classification)
            table += count * stride
    else:
        for selector, (origin, text) in enumerate(zip(CONTROL_ORIGINS[release], CONTROL_TEXT)):
            body = text.encode('ascii') + b'\0'
            result[selector] = Field(origin, body,
                dict(CODE_ORG=origin, CONTROL_DIAGNOSTIC_FIELD=selector),
                dict(offset=0, size=len(body), kind=kind, release=release, field=selector))
    count, size, body_pin, origin_pin = PINS[kind][release]
    require(len(result) == count and sum(len(f.body) for f in result.values()) == size and
            sha256(b''.join(f.body for f in result.values())).hexdigest() == body_pin and
            sha256(pack('<' + str(count) + 'I', *(f.origin for f in result.values()))).hexdigest() == origin_pin,
            'Gun storage/control data differs from independent original pins')
    return result


def verify_fields(span, row, code=None):
    kind = row.get('kind')
    models = fields(row.get('release'), kind)
    if kind == 'gun_record_storage_fields':
        cls, index = row.get('class'), row.get('row')
        require(type(cls) is int and type(index) is int, 'Invalid gun slot selector')
        selector = cls, index
    else:
        selector = row.get('field')
        require(type(selector) is int, 'Invalid control diagnostic selector')
    require(selector in models, 'Unavailable gun slot/control diagnostic')
    model = models[selector]
    origin = span.get('object_relative_offset', span['offset'])
    require(span.get('object') == 3 and SOURCE_KINDS.get(span.get('source')) == kind and
            origin == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == model.classification and
            span.get('data_ranges') == [model.classification] and not span['relocations'] and
            (code is None or code == model.body),
            'Gun storage/control extent, origin, bindings, fixups or classification differs')
    delta = span['offset'] - origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid physical-object page context')
