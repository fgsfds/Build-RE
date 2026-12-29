"""Verify the packed, source-initialized runtime defaults against DOS DATA."""
from hashlib import sha256

from compare_exe import TARGET_SHA256
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_fixups import read_fixups
from research_startup import layout

# Kind, object offset, size, original DATA offset.
FIELDS = (
    ('runtime control alignment', 0, 2, 0x1748e),
    ('runtime heap hook flag', 2, 2, 0x17492),
    ('runtime stack selector and overflow message', 4, 20, 0x16c50),
)


def verify(exe, blob):
    if sha256(exe).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown executable')
    segments, publics = read_object(blob)
    initialized, _ = layout(blob)
    populated = [(i, s) for i, s in enumerate(segments) if s and s['data']]
    if len(populated) != 1:
        raise ValueError('Expected one initialized runtime DATA segment')
    index, segment = populated[0]
    payload = bytes(segment['data'])
    if (segment['name'] != '_DATA' or segment['cls'] != 'DATA' or len(payload) != 24
            or publics != [(index, 0, '_runtime_defaults')]
            or initialized != {index: set(range(24))} or read_fixups(blob)):
        raise ValueError('Unexpected runtime DATA layout or fixups')
    pointers = read_le_fixups(exe)['pointers']
    rows = []
    for kind, offset, size, ds in FIELDS:
        raw = 0x9b600 + ds
        if (payload[offset:offset+size] != exe[raw:raw+size]
                or any(site < 0x80000+ds+size and site+4 > 0x80000+ds for site in pointers)):
            raise ValueError(f'{kind} differs or contains a loader relocation')
        rows.append(dict(kind=kind, object='rtdefs.obj', object_sha256=sha256(blob).hexdigest(),
                         object_data_offset=offset, bytes=size, raw_offset=hex(raw), ds_offset=hex(ds),
                         payload_sha256=sha256(payload[offset:offset+size]).hexdigest()))
    return rows
