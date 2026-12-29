"""Named DOS calendar records, cinematic selectors and published item offsets.

Source-family differences, bounds and notices: docs/TIMEZONE-SCENE-DATA.md.
No executable or generated binary data is read by these models.
"""
from dataclasses import dataclass
from functools import lru_cache
from struct import pack

from pointer_bank_data import RELEASES, require

ORIGINS = dict(zip(RELEASES, ((0xcf34, 0xad5f, 0xad87, 0xaef6),
                            (0xcd7c, 0xabaf, 0xabd7, 0xad46),
                            (0xd120, 0xaf5f, 0xaf87, 0xb0ee))))
TM_FIELDS = ('tm_sec', 'tm_min', 'tm_hour', 'tm_mday', 'tm_mon',
             'tm_year', 'tm_wday', 'tm_yday', 'tm_isdst')
START_DST = dict(zip(TM_FIELDS, (0, 0, 2, 1, 3, 0, 0, 0, 0)))
ITEM_OFFSETS = (91, 72, 76, 79, 68, 87, 83)
BEFORE_SCENES = {5: 3, 11: 1}
AFTER_SCENES = {10: 5, 15: 7, 20: 6}
FAILED_FINAL_SCENE = 4


@dataclass(frozen=True)
class Fields:
    source: str
    origin: int
    body: bytes
    bindings: dict
    relocations: list


@lru_cache(maxsize=12)
def fields(kind, release, group=None):
    require(release in RELEASES, 'Unknown timezone/scene release')
    origins = ORIGINS[release]
    bindings, relocations = {}, []
    if kind == 'timezone_runtime_fields':
        require(group is None, 'Timezone fields have no group selector')
        eu = release == 'exhumed-eu-retail'
        end = dict(zip(TM_FIELDS, (0, 0, 1 if eu else 2, 5, 9, 0, 0, 0, 0)))
        origin, source = origins[0], 'timezone_runtime_data.s'
        body = pack('<9i9i3i', *START_DST.values(), *end.values(), 5 * 60 * 60, 60 * 60, 1)
        body += pack('<31s31s2I', b'EST\0', b'EDT\0', origin + 84, origin + 115)
        if eu:
            body += pack('<I', 1)  # cache_OS_TZ=1, have_OS_TZ=0.
        bindings = dict(TZ_END_HOUR=end['tm_hour'], TZ_HAS_FLAG=int(eu))
        relocations = [[at, 7, 0, 3, origin + relative, (origin + at) // 4096]
                       for at, relative in ((146, 84), (150, 115))]
    elif kind == 'cinema_scene_fields':
        require(type(group) is int and group in (0, 1), 'Unknown cinematic scene group')
        origin, source = origins[1 + group], 'cinema_scene_data.s'
        if group == 0:
            body = pack('<19h', *(BEFORE_SCENES.get(level, 0) for level in range(1, 20)))
        else:
            body = pack('<21h', *(AFTER_SCENES.get(level, 0) for level in range(1, 21)), FAILED_FINAL_SCENE)
        bindings = dict(CINEMA_SCENE_GROUP=group)
    elif kind == 'status_item_sequence_offsets':
        require(group is None, 'Status item offsets have no group selector')
        origin, source, body = origins[3], 'status_item_offsets.s', pack('<7h', *ITEM_OFFSETS)
    else:
        raise ValueError('Unknown timezone/scene data kind')
    return Fields(source, origin, body, dict(CODE_ORG=origin, **bindings), relocations)


def verify_fields(span, row, code=None):
    model = fields(row['kind'], row.get('release'), row.get('group'))
    expected = dict(offset=0, size=len(model.body), kind=row['kind'], release=row['release'])
    if row['kind'] == 'cinema_scene_fields':
        expected['group'] = row['group']
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            (code is None or code == model.body), 'Timezone/scene declarations or boundaries differ')
    require([r[:5] for r in span['relocations']] == [r[:5] for r in model.relocations],
            'Timezone/scene pointer operands differ')
