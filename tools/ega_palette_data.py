"""Generate PowerSlave's initial weight-table flag and RGBI palette."""
from struct import pack
from hashlib import sha256

from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,(45160,44728,45664)))
BYTE_PIN = 'acf28c01038d2010df8b7d91332a3eb92fa729f05c169990bf564234e1f8f415'
ORIGIN_PIN = 'eec3e78954958233b3f422f83f5eea7e1a06a062cea5b5d52871a62bc433be62'

WEIGHT_TABLE_UNBUILT = 0
COLOR_COUNT = 16
RED, GREEN, BLUE = 4, 2, 1
INTENSITY = 8
BROWN = RED | GREEN
DAC_INTENSITY = 21
DAC_PRIMARY = 42


def dac_component(color, channel):
    """Return the inferred 6-bit DAC level for one RGBI component."""
    if color == BROWN and channel == GREEN:
        return DAC_INTENSITY
    return DAC_INTENSITY * bool(color & INTENSITY) + DAC_PRIMARY * bool(color & channel)


def ega_palette():
    rgb = bytearray()
    for color in range(COLOR_COUNT):
        for channel in (RED, GREEN, BLUE):
            dac = dac_component(color, channel)
            rgb.append((dac << 2) | 3 if dac else 0)
    return bytes(rgb)


def initial_rgb_data():
    body = pack("<I", WEIGHT_TABLE_UNBUILT) + ega_palette()
    require(len(body) == 52 and sha256(body).hexdigest() == BYTE_PIN,
            'RGB state and palette differ from independent original pin')
    require(sha256(pack('<3I',*(ORIGINS[r] for r in RELEASES))).hexdigest() == ORIGIN_PIN,
            'RGB state original placement differs')
    return body


def verify_fields(span,row,code=None):
    release = row.get('release')
    require(release in RELEASES,'Unknown RGB palette release')
    expected = dict(offset=0,size=52,kind='ega_palette_fields',release=release)
    require(span.get('object') == 3 and span['source'] == 'ega_palette_data.s' and
            span.get('object_relative_offset',span['offset']) == ORIGINS[release] and span['size'] == 52 and
            span.get('bindings') == dict(CODE_ORG=ORIGINS[release]) and row == expected and
            span.get('data_ranges') == [expected] and not span['relocations'] and
            (code is None or code == initial_rgb_data()),
            'RGB fields, placement, bindings, fixups or full-span classification differ')
