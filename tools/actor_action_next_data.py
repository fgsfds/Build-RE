"""Nine further published actionSeq tables using the shared signed-word decoder."""
from functools import lru_cache
import json
from pathlib import Path

from actor_action_data import decode_groups
from pointer_bank_data import RELEASES,require

CATALOG = Path(__file__).resolve().parent / 'inputs' / 'actor-actions-next.json'
ACTORS = ('rex','set','roach','wasp','spider','rat','scorp','fish','mummy')
BLOBS = ('6b3d03f127ab0c3f5e3cc05d69e3428503ead76f','eb532b8b2625439f32a4d1c6b108acf21330d5c9',
         '7e279f3edb4d5f762bf6570d279c069493b61d76','d8143c014500e44d99b562bbcaf9208c44a2d2f5',
         '0c65fb90f51d9298df96e64fccc12f323bacb642','13a76cf1129b4e749395c4a2fbdf83a17a431aad',
         '425dabcecce6320cce3d26b69c80d419ce87ab5a','d873d5e2ec7699b58fa48e25dbdd17f720a37869',
         'ad18b09e55efce33d8d0a732499dbdf91ddb4ac0')
COUNTS = (8,12,7,7,7,5,10,10,8)
LAYOUT = tuple((('_ActionSeq',None,count),) for count in COUNTS)
BYTE_PIN = '5f815101b2a0992136a88d403460661a67109d6975fd92fc41f5f5eb338bdf59'
ORIGIN_PINS = dict(zip(RELEASES,('f8fb29a3611831ce0d7335407af1ddaef3322a2e8b54c39bb2e5042819f875a2',
    '5689ac4b88a3fbe4bf4fa1258d50c281f2d251a9eefbfc35357a31f7b17b933a',
    '8c3e416fa6c0569248b210653aa90fe92be40bdc955a0fb8fc44c4da5da8a3e9')))


@lru_cache(maxsize=3)
def default_groups(release):
    return action_groups(release,json.loads(CATALOG.read_text(encoding='ascii')))


def action_groups(release,catalog=None):
    require(release in RELEASES,'Unknown actor action release')
    if catalog is None:
        return default_groups(release)
    return decode_groups(release,catalog,actors=ACTORS,blobs=BLOBS,layout=LAYOUT,size=296,
                         byte_pin=BYTE_PIN,origin_pins=ORIGIN_PINS,selector_name='ACTOR_ACTION_NEXT_GROUP')


def verify_fields(span,row,code=None):
    selector = row.get('group')
    require(type(selector) is int and 0 <= selector < 9,'Unknown further actor action group')
    model = action_groups(row.get('release'))[selector]
    expected = dict(offset=0,size=len(model.body),kind='actor_action_next_fields',release=row['release'],group=selector)
    require(span.get('object') == 3 and span['source'] == 'actor_action_tables_next.s' and
            span.get('object_relative_offset',span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Further actor fields, placement, fixups or full-span data classification differ')
