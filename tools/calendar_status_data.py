"""Published calendar declarations and DOS-width status fields; no binary inputs."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
from struct import pack

from pointer_bank_data import RELEASES,require

MONTH_NAMES = ('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec')
WEEKDAY_NAMES = ('Sun','Mon','Tue','Wed','Thu','Fri','Sat')
MONTH_LENGTHS = (31,28,31,30,31,30,31,31,30,31,30,31)
DAY_TABLES = ('___diyr','___dilyr')
# Explicit stored declarations, independent of later startup assignments.
STATUS_FIELDS = (
    (('_ammodelay','i16',1,3),),
    (('_nCounterBullet','i16',1,-1),),
    (('_message_timer','i16',1,0),),
    (('_nAnimsFree','i16',1,0),('_airpages','i16',1,0)),
    (('status_previous_score','i16',8,0),('status_score_deadline','i32',8,0)),
)
ORIGINS = dict(zip(RELEASES,((25684,25800,44624,44628,44678,44786,44804),
                            (25456,25572,44192,44196,44246,44354,44372),
                            (25980,26356,45128,45132,45182,45290,45308))))
BYTE_PIN = 'de9ac61f4e3b15b66110672f7b79641702d3f70540418b167f9fc0aa0fa694a2'
ORIGIN_PINS = dict(zip(RELEASES,('2a2c38473836106aaf70fac0b83be7fa9ab4d500c92fd1f0b15d5371c39365cb',
    '6bf8a5ff609901ac0926bfc963fbe66a3386b910b6199355601c17be7c7b9fe6',
    '39fd143229da3224099bf198689342f06d8bba5b2d7c288b6535e01d539f1960')))
KINDS = {'watcom_calendar_fields':('watcom_calendar_data.s','CALENDAR_DATA_GROUP',0,2),
         'status_runtime_fields':('status_runtime_data.s','STATUS_RUNTIME_GROUP',2,5)}


@dataclass(frozen=True)
class Fields:
    source: str
    origin: int
    selector: int
    selector_name: str
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,**{self.selector_name:self.selector})


def transposed_names(names):
    require(all(isinstance(name,str) and len(name) == 3 and name.isascii() for name in names),
            'Calendar abbreviations must contain three ASCII characters')
    return ''.join(name[position] for position in range(3) for name in names).encode('ascii')


def cumulative_days(leap):
    lengths = tuple(length + int(leap and month == 1) for month,length in enumerate(MONTH_LENGTHS))
    return (0,*accumulate(lengths))


def all_fields(release):
    require(release in RELEASES,'Unknown calendar/status release')
    bodies = [transposed_names(MONTH_NAMES)+transposed_names(WEEKDAY_NAMES),
              b''.join(pack('<13h',*cumulative_days(leap)) for leap in (False,True))]
    bodies += [b''.join(pack('<h' if kind == 'i16' else '<i',initial)*count for _,kind,count,initial in group)
               for group in STATUS_FIELDS]
    require([len(body) for body in bodies] == [57,52,2,2,2,4,48] and
            sha256(b''.join(bodies)).hexdigest() == BYTE_PIN and
            sha256(pack('<7I',*ORIGINS[release])).hexdigest() == ORIGIN_PINS[release],
            'Calendar/status fields differ from independent original inventory')
    result = []
    for source,selector_name,start,count in KINDS.values():
        result.extend(Fields(source,ORIGINS[release][start+group],group,selector_name,bodies[start+group])
                      for group in range(count))
    return tuple(result)


def verify_fields(span,row,code=None):
    require(row['kind'] in KINDS,'Unknown calendar/status field kind')
    _,_,start,count = KINDS[row['kind']]
    group = row.get('group')
    require(type(group) is int and 0 <= group < count,'Unknown calendar/status selector')
    model = all_fields(row.get('release'))[start+group]
    expected = dict(offset=0,size=len(model.body),kind=row['kind'],release=row['release'],group=group)
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset',span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Calendar/status values, placement, fixups or data classification differ')
