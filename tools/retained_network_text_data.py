"""Verified net.c DumpHexData_ and LocateNodes_ format/separator literals."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES, require

DECLARATIONS = (
    ('network_hex_dump_dot', 'net.c', 'DumpHexData_', '.'),
    ('network_hex_dump_char_format', 'net.c', 'DumpHexData_', '%c'),
    ('network_locate_double_newline', 'net.c', 'LocateNodes_', '\n\n'),
)
ORIGINS = dict(zip(RELEASES, (
    (13320, 13322, 13959),
    (12796, 12798, 13435),
    (13404, 13406, 13832),
)))
BODY_PIN = 'e39b4bcab0538355616d79fad6534bb22ae1875e0bc4429793a3559b00cd26e7'
ORIGIN_PINS = dict(zip(RELEASES, (
    'b578248325ff42945031d5a183ca04b9d7558342f91df84aa93c6ed52f6ba4a1',
    'fb9ca53eeee49b5813d09aee47d733c11899ceacd2b0346e7d99d200c2aef435',
    'f77945b2571f6a8c8c4c0b60f3023e2fcbea0469e05c16a8fc46e117dda14666',
)))
SOURCE_KINDS = {'retained_network_text.s': 'retained_network_text_fields'}


@dataclass(frozen=True)
class NetworkText:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, RETAINED_NETWORK_TEXT_FIELD=self.selector)


def network_text_fields(release):
    require(release in RELEASES, 'Unknown retained network text release')
    result = tuple(NetworkText(ORIGINS[release][index], index, DECLARATIONS[index][3].encode('ascii') + b'\0')
                   for index in range(len(DECLARATIONS)))
    require(sha256(b''.join(field.body for field in result)).hexdigest() == BODY_PIN and
            sha256(pack(f'<{len(result)}I', *(field.origin for field in result))).hexdigest() == ORIGIN_PINS[release],
            'Retained network text differs from independent original inventory')
    return result


def verify_fields(span, row, code=None):
    selector = row.get('field')
    require(type(selector) is int and 0 <= selector < len(DECLARATIONS), 'Invalid retained network text selector')
    model = network_text_fields(row.get('release'))[selector]
    expected = dict(offset=0, size=len(model.body), kind='retained_network_text_fields',
                    release=row['release'], field=selector)
    require(span.get('object') == 3 and span['source'] == 'retained_network_text.s' and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Retained network text, placement, fixups or data attribution differs')
    delta = span['offset'] - model.origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid retained network text physical-page context')
