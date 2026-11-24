"""Published object arrays with the original DOS widths and release extents."""
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,(26672,26472,27220)))
BYTE_PINS = dict(zip(RELEASES,('48efaa057fce77893fdaebe8074c503821df0ba42ef4dd0e68369f4b2e594adb',
    '48efaa057fce77893fdaebe8074c503821df0ba42ef4dd0e68369f4b2e594adb',
    'eddde20ca1d33b2f27ed205e475f7552ccd55f8e0faa8122277cb915253a1547')))
ORIGIN_PIN = 'f53d4b30469e5a96d131a585fb5aef91816968c979490c5342f4c65e50620051'
OBJECT_SEQUENCES = (46,-1,72,-1)
OBJECT_STATUS = (141,152,98,97)


def initial_fields(release):
    require(release in RELEASES,'Unknown object initial-data release')
    early = release == 'powerslave-1996-09-24-modified'
    count = 3 if early else 4
    body = pack('<h',-1)  # ElevCount.
    body += pack('<'+str(count)+'h',*OBJECT_SEQUENCES[:count])
    body += pack('<'+str(count)+'h',*OBJECT_STATUS[:count])
    body += pack('<h',0)  # nBobs.
    if not early:
        body += pack('<2h',0,0)  # nDronePitch and nSmokeSparks.
    body += pack('<h',-1)+pack('<i',0)  # WallFaceCount; DOS SlideCount is a dword.
    require(len(body) == (22 if early else 30) and sha256(body).hexdigest() == BYTE_PINS[release] and
            sha256(pack('<3I',*(ORIGINS[r] for r in RELEASES))).hexdigest() == ORIGIN_PIN,
            'Object fields/release layout/placement differ from independent original pins')
    return body


def verify_fields(span,row,code=None):
    release = row.get('release')
    body = initial_fields(release)
    expected = dict(offset=0,size=len(body),kind='object_initial_fields',release=release)
    bindings = dict(CODE_ORG=ORIGINS[release],OBJECT_EARLY=int(release == 'powerslave-1996-09-24-modified'))
    require(span.get('object') == 3 and span['source'] == 'object_initial_data.s' and
            span.get('object_relative_offset',span['offset']) == ORIGINS[release] and
            span['size'] == len(body) and span.get('bindings') == bindings and row == expected and
            span.get('data_ranges') == [expected] and not span['relocations'] and (code is None or code == body),
            'Object fields, placement, bindings, fixups or full-span classification differ')
