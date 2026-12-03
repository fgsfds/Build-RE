"""Original bounded command comparisons and the EU fixed pause-label copy."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack
from pointer_bank_data import RELEASES, require

TEXTS = ('null', 'ATDT', 'AT', 'PAUSED')
TERMINATED = frozenset((0, 1, 2, 3))
SOURCE_KINDS = {'command_literals.s': 'command_literal_fields'}
ORIGINS = {'exhumed-eu-retail': {0: 239, 1: 13772, 2: 13846, 3: 52},
 'powerslave-1996-09-24-modified': {0: 216, 1: 14140, 2: 14214},
 'powerslave-us-retail': {0: 232, 1: 14264, 2: 14338}}
PINS = {'exhumed-eu-retail': (4,
                       20,
                       '8508e2e26e33efcae21e677f09145fec35df8b4177cda275fccca04278b5606b',
                       '0ac2b13de822bcd7806f45f93ee3024c2775a6f6670ce955e8b724a72ea7835f'),
 'powerslave-1996-09-24-modified': (3,
                                    13,
                                    '765f99b38b8125ef854c93bf58861109fc567626748044a9a2b5038ca38792f6',
                                    '7b6b2fb24b093a098358a51965ef54cb9e1f6b2a78a6d3020b0ad8b4e7e67967'),
 'powerslave-us-retail': (3,
                          13,
                          '765f99b38b8125ef854c93bf58861109fc567626748044a9a2b5038ca38792f6',
                          '28369b965d43c979e3103cc93ce9f46282e558419bd05b9e32b3b5ce850d3a72')}


@dataclass(frozen=True)
class Field:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, COMMAND_LITERAL_FIELD=self.selector)


def fields(release):
    require(release in RELEASES, 'Unknown command literal release')
    result = {}
    for selector, origin in sorted(ORIGINS[release].items()):
        body = TEXTS[selector].encode('ascii')
        if selector in TERMINATED:
            body += b'\0'
        result[selector] = Field(origin, selector, body)
    count, size, body_pin, origin_pin = PINS[release]
    require(len(result) == count and sum(len(f.body) for f in result.values()) == size and
            sha256(b''.join(f.body for f in result.values())).hexdigest() == body_pin and
            sha256(pack('<' + str(count) + 'I', *(f.origin for f in result.values()))).hexdigest() == origin_pin,
            'Command literals or origins differ from independent original pins')
    return result


def verify_fields(span, row, code=None):
    models = fields(row.get('release'))
    selector = row.get('field')
    require(type(selector) is int and selector in models, 'Unavailable command literal')
    model = models[selector]
    origin = span.get('object_relative_offset', span['offset'])
    expected = dict(offset=0, size=len(model.body), kind='command_literal_fields',
                    release=row['release'], field=selector)
    require(span.get('object') == 3 and span['source'] == 'command_literals.s' and
            origin == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and
            all(type(v) is int for v in span['bindings'].values()) and
            row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Command literal extent, classification, bindings, body or fixups differ')
    delta = span['offset'] - origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid command literal physical-page context')
