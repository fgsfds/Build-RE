"""Named game and engine Object-3 DATA globals verified by Watcom debug symbols."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES, require

DECLARATIONS = (
    ('debugfp', 'ruins.c', '<I', 0),
    ('vcrfile', 'ruins.c', '<I', 0),
    ('bSyncNet', 'input.c', '<h', 1),
    ('ScorpSprite', 'scorp.c', '<h', -1),
    ('nBeforeScene_tail', 'paul.c', '<H', 0),
    ('temp', 'net.c', '<H', 0),
    ('socket', 'net.c', '<I', 0x4545),
    ('Moves', 'net.c', '<H', 0),
    ('tsengdriver', 'engine.c', '<b', 0),
)
ORIGINS = dict(zip(RELEASES, (
    (0x06596, 0x065a2, 0x0706a, 0x0ab9c, 0x0ad85, 0x0adb4, 0x0adb6, 0x0adba, 0x0af39),
    (0x064ce, 0x064da, 0x06fa2, 0x0a9ec, 0x0abd5, 0x0ac04, 0x0ac06, 0x0ac0a, 0x0ad89),
    (0x067ba, 0x067ca, 0x07272, 0x0ad9c, 0x0af85, 0x0afb4, 0x0afb6, 0x0afba, 0x0b131),
)))
BODY_PIN = '078449ba737a7e63c877e335f69c65d378e86cd42744dcea81fd3798a0984098'
ORIGIN_PINS = dict(zip(RELEASES, (
    '28e59cc8bf6e8b0d844ca7b436ab98c7d12032cd414087a3996a473e7499d5ba',
    'e261cf982b0bbda50687225eb14380113d6af6082114be4fd2cbc6f95aca5c57',
    '76496f0368efa8d1bc1f234b49a6e3e68f201d562cdab89b5121b4356fdfbfb0',
)))
SOURCE_KINDS = {'retained_game_globals.s': 'retained_game_global_fields'}


@dataclass(frozen=True)
class GameGlobal:
    origin: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, RETAINED_GAME_GLOBAL=self.selector)


def game_global_fields(release):
    require(release in RELEASES, 'Unknown retained game global release')
    result = tuple(
        GameGlobal(ORIGINS[release][index], index, pack(fmt, value))
        for index, (_, _, fmt, value) in enumerate(DECLARATIONS)
    )
    require(sha256(b''.join(field.body for field in result)).hexdigest() == BODY_PIN and
            sha256(pack(f'<{len(result)}I', *(field.origin for field in result))).hexdigest() == ORIGIN_PINS[release],
            'Retained game globals differ from independent original inventory')
    return result


def verify_fields(span, row, code=None):
    selector = row.get('field')
    require(type(selector) is int and 0 <= selector < len(DECLARATIONS), 'Invalid retained game global selector')
    model = game_global_fields(row.get('release'))[selector]
    expected = dict(offset=0, size=len(model.body), kind='retained_game_global_fields',
                    release=row['release'], field=selector)
    require(span.get('object') == 3 and span['source'] == 'retained_game_globals.s' and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Retained game global extent, placement, fixups or classification differs')
    delta = span['offset'] - model.origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid retained game global physical-page context')
