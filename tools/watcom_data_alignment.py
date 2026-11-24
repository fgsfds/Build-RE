"""Minimal DWORD fill after historically bounded DATA and CONST pieces."""
from float_runtime_data import ORIGINS
from pointer_bank_data import RELEASES, require

# Historical OMF _DATA extents, preceding the next DWORD-aligned public piece.
DATA_EXTENTS = (('emu387',122),('hook387',2),('8087cw',2))
KEYBOARD_CONST_ORIGINS = dict(zip(RELEASES,(0x4760,0x4574,0x498c)))
KEYBOARD_CONST_SIZE = 594


def alignment_spans(release):
    require(release in RELEASES,'Unknown runtime alignment release')
    result = []
    for origin,(owner,extent) in zip(ORIGINS[release],DATA_EXTENTS):
        start = origin+extent
        size = (-start)%4
        require(size == 2,'Historical runtime DATA boundary differs')
        result.append((owner,start,size))
    return tuple(result)


def keyboard_alignment_span(release):
    require(release in RELEASES,'Unknown keyboard CONST release')
    start = KEYBOARD_CONST_ORIGINS[release]+KEYBOARD_CONST_SIZE
    size = (-start)%4
    require(size == 2,'Historical keyboard CONST boundary differs')
    return start,size


def verify_alignment(span,code=None):
    rows = span.get('data_ranges',[])
    require(len(rows) == 1,'Runtime alignment requires exactly one classified gap')
    row = rows[0]
    release = row.get('release')
    source = span.get('source')
    if source == 'keyboard_const_alignment.s':
        allowed = {keyboard_alignment_span(release)}
    else:
        require(source == 'watcom_data_alignment.s','Unknown contribution alignment source')
        allowed = {(start,size) for _,start,size in alignment_spans(release)}
    origin = span.get('object_relative_offset',span['offset'])
    size = span['size']
    expected = dict(offset=0,size=size,kind='zero_alignment',boundary=4,release=release)
    require(span.get('object') == 3 and
            (origin,size) in allowed and span.get('bindings') == dict(CODE_ORG=origin) and
            row == expected and not span['relocations'] and
            (code is None or code == bytes(size)),
            'Runtime alignment placement, minimal fill, bindings, fixups or classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
