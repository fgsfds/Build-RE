"""Minimal DWORD fill after the three historically bounded runtime DATA pieces."""
from float_runtime_data import ORIGINS
from pointer_bank_data import RELEASES, require

# Historical OMF _DATA extents, preceding the next DWORD-aligned public piece.
DATA_EXTENTS = (('emu387',122),('hook387',2),('8087cw',2))


def alignment_spans(release):
    require(release in RELEASES,'Unknown runtime alignment release')
    result = []
    for origin,(owner,extent) in zip(ORIGINS[release],DATA_EXTENTS):
        start = origin+extent
        size = (-start)%4
        require(size == 2,'Historical runtime DATA boundary differs')
        result.append((owner,start,size))
    return tuple(result)


def verify_alignment(span,code=None):
    rows = span.get('data_ranges',[])
    require(len(rows) == 1,'Runtime alignment requires exactly one classified gap')
    row = rows[0]
    release = row.get('release')
    allowed = {(start,size) for _,start,size in alignment_spans(release)}
    origin = span.get('object_relative_offset',span['offset'])
    size = span['size']
    expected = dict(offset=0,size=size,kind='zero_alignment',boundary=4,release=release)
    require(span.get('object') == 3 and span['source'] == 'watcom_data_alignment.s' and
            (origin,size) in allowed and span.get('bindings') == dict(CODE_ORG=origin) and
            row == expected and not span['relocations'] and
            (code is None or code == bytes(size)),
            'Runtime alignment placement, minimal fill, bindings, fixups or classification differ')
