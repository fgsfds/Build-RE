"""Published two-short actor action records, verified against the DOS consumers."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / 'inputs' / 'actor-actions.json'
COMMIT = '497385d64b97f4fd13b6efb3929df0f2ab3adc87'
TYPE_BLOB = '8b69f4a5467bbae9f596f8945279f826a735fdce'
ACTORS = ('anubis','queen','lion')
BLOBS = ('03d2c79af99fd4b8553614c2cf903c0230fe9e21','b9613e65bc552e3b6574dd3638f2a1303db326fe',
         '410754e66286533eb4700dd7c2d7ca1f478f5d11')
LAYOUT = ((('_ActionSeq','_nAnubisDrum',15),),
          (('_ActionSeq','_HeadSeq',11),('_HeadSeq','_EggSeq',9),('_EggSeq','_nQHead',5)),
          (('_ActionSeq',None,12),))
BYTE_PIN = '2ac2599fb84f5c8cef61db5716e0985247229fcf7825d6aec8cf87d3ded03368'
ORIGIN_PINS = dict(zip(RELEASES,('2232765d369ab6a876aae4a6179f77ac4281918fe1647b5c32ee10a3b472e6d3',
    '853643704a0535b76d925cac8791e92e8f19694c0e33abda15ea4d9233deedde',
    '843f44840222aafd43ccec54f69033408e953721eb854bfac4f86a1016af330c')))


@dataclass(frozen=True)
class ActionGroup:
    origin: int
    selector: int
    body: bytes
    selector_name: str = 'ACTOR_ACTION_GROUP'

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,**{self.selector_name:self.selector})


@lru_cache(maxsize=3)
def default_groups(release):
    return action_groups(release,json.loads(CATALOG.read_text(encoding='ascii')))


def action_groups(release,catalog=None):
    require(release in RELEASES,'Unknown actor action release')
    if catalog is None:
        return default_groups(release)
    return decode_groups(release,catalog,actors=ACTORS,blobs=BLOBS,layout=LAYOUT,size=208,
                         byte_pin=BYTE_PIN,origin_pins=ORIGIN_PINS,selector_name='ACTOR_ACTION_GROUP')


def decode_groups(release,catalog,*,actors,blobs,layout,size,byte_pin,origin_pins,selector_name):
    """Pack the shared published two-short schema with a separately pinned inventory."""
    require(release in RELEASES,'Unknown actor action release')
    keys(catalog,('format_version','upstream_commit','type_header_blob','groups','releases'))
    require((catalog['format_version'],catalog['upstream_commit'],catalog['type_header_blob']) ==
            (1,COMMIT,TYPE_BLOB),'Actor action declaration provenance differs')
    keys(catalog['groups'],actors)
    keys(catalog['releases'],RELEASES)
    keys(catalog['releases'][release],actors)
    result = []
    for selector,name in enumerate(actors):
        group = catalog['groups'][name]
        keys(group,('group','owner','upstream','upstream_blob','tables'))
        require((group['group'],group['owner'],group['upstream'],group['upstream_blob']) ==
                (selector,name+'.c',f'https://github.com/NBlood/NBlood/blob/{COMMIT}/source/exhumed/src/{name}.cpp',blobs[selector]),
                'Actor owner/selector/provenance differs')
        require(isinstance(group['tables'],list) and len(group['tables']) == len(layout[selector]),'Actor table count differs')
        body = bytearray()
        for table,(symbol,end_symbol,count) in zip(group['tables'],layout[selector]):
            keys(table,('symbol','end_symbol','rows','count','stride','types'))
            require((table['symbol'],table['end_symbol'],table['count'],table['stride'],table['types']) ==
                    (symbol,end_symbol,count,4,dict(sequence_offset='i16',plot_flags='i16')) and
                    isinstance(table['rows'],list) and len(table['rows']) == count,'Actor record layout differs')
            for action,row in enumerate(table['rows']):
                keys(row,('action','sequence_offset','plot_flags'))
                require(type(row['action']) is int and row['action'] == action and
                        all(type(row[k]) is int and -32768 <= row[k] <= 32767 for k in ('sequence_offset','plot_flags')),
                        'Actor signed-word fields differ')
                body.extend(pack('<hh',row['sequence_offset'],row['plot_flags']))
        placement = catalog['releases'][release][name]
        keys(placement,('offset','size','sha256'))
        origin = placement['offset']
        require(type(origin) is int and 0 < origin < 65536 and
                (len(body),sha256(body).hexdigest()) == (placement['size'],placement['sha256']),
                'Actor fields failed original span pin')
        result.append(ActionGroup(origin,selector,bytes(body),selector_name))
    require(sum(len(g.body) for g in result) == size and sha256(b''.join(g.body for g in result)).hexdigest() == byte_pin and
            sha256(pack(f'<{len(actors)}I',*(g.origin for g in result))).hexdigest() == origin_pins[release],
            'Actor records/order/placement differ from independent original inventory')
    return tuple(result)


def verify_fields(span,row,code=None):
    selector = row.get('group')
    require(type(selector) is int and 0 <= selector < 3,'Unknown actor action group')
    model = action_groups(row.get('release'))[selector]
    expected = dict(offset=0,size=len(model.body),kind='actor_action_table_fields',release=row['release'],group=selector)
    require(span.get('object') == 3 and span['source'] == 'actor_action_tables.s' and
            span.get('object_relative_offset',span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Actor action fields, placement, fixups or full-span classification differ')
