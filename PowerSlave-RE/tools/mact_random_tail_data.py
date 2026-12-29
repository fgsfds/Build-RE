"""Trailing zero-initialized MACT random.c DATA contribution padding."""
from dataclasses import dataclass
from hashlib import sha256

from pointer_bank_data import RELEASES, require

SPECS = {
    RELEASES[0]: (0x0b8a0, 12),
    RELEASES[1]: (0x0b6f0, 4),
    RELEASES[2]: None,
}
SOURCE_KINDS = {'mact_random_tail.s': 'mact_random_tail_fields'}


@dataclass(frozen=True)
class RandomTail:
    origin: int
    size: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, MACT_RANDOM_TAIL_SIZE=self.size)


def random_tail_field(release):
    require(release in RELEASES, 'Unknown MACT random tail release')
    spec = SPECS[release]
    if spec is None:
        return None
    origin, size = spec
    return RandomTail(origin, size, bytes(size))


def verify_fields(span, row, code=None):
    release = row.get('release')
    model = random_tail_field(release)
    require(model is not None, 'MACT random tail does not exist in September release')
    expected = dict(offset=0, size=model.size, kind='mact_random_tail_fields', release=release)
    require(span.get('object') == 3 and span['source'] == 'mact_random_tail.s' and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == model.size and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'MACT random tail extent, placement, fixups or classification differs')
    delta = span['offset'] - model.origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid MACT random tail physical-page context')
