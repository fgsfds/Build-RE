"""Minimal DWORD fill after historically bounded DATA and CONST pieces."""
from float_runtime_data import ORIGINS
from pointer_bank_data import RELEASES, require

# Historical OMF _DATA extents, preceding the next DWORD-aligned public piece.
DATA_EXTENTS = (('emu387',122),('hook387',2),('8087cw',2))
KEYBOARD_CONST_ORIGINS = dict(zip(RELEASES,(0x4760,0x4574,0x498c)))
KEYBOARD_CONST_SIZE = 594
# OMF LEDATA records omit these three string-to-DWORD gaps.
KEYBOARD_RECORD_ENDS = (170,346,521)

# Original CONST extents and origins from pinned OMF contributions.
ARCHIVED_CONST_LAYOUTS = {
    'powerslave-us-retail': (
        ('ailxdig.c', 0x5af8, 42),
        ('ailsfile.c', 0x5b24, 162),
        ('ailss.c', 0x5bc8, 363),
        ('ail.c', 0x5f40, 238),
        ('zone.c', 0x3c30, 1207),
        ('strerror', 0x6180, 317),
        ('abort', 0x62c0, 23),
        ('tzset', 0x62d8, 3),
        ('asctime', 0x6454, 57),
    ),
    'exhumed-eu-retail': (
        ('ailxdig.c', 0x590c, 42),
        ('ailsfile.c', 0x5938, 162),
        ('ailss.c', 0x59dc, 363),
        ('ail.c', 0x5d54, 238),
        ('zone.c', 0x3a44, 1207),
        ('strerror', 0x5f94, 317),
        ('abort', 0x60d4, 23),
        ('tzset', 0x60ec, 3),
        ('asctime', 0x6370, 57),
    ),
    'powerslave-1996-09-24-modified': (
        ('ailxdig.c', 0x5d24, 42),
        ('ailsfile.c', 0x5d50, 162),
        ('ailss.c', 0x5df4, 363),
        ('ail.c', 0x616c, 238),
        ('zone.c', 0x3e5c, 1207),
        ('strerror', 0x63ac, 317),
        ('abort', 0x64ec, 23),
        ('tzset', 0x6504, 3),
        ('asctime', 0x657c, 57),
    ),
}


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


def archived_const_alignment_spans(release):
    require(release in RELEASES,'Unknown archived CONST release')
    result = tuple((owner,origin+extent,(-(origin+extent))%4)
                   for owner,origin,extent in ARCHIVED_CONST_LAYOUTS[release])
    require(len(result) == 9 and sum(size for _,_,size in result) == 16 and
            all(size in (1,2,3) for _,_,size in result),'Archived CONST geometry differs')
    return result


def keyboard_record_alignment_spans(release):
    require(release in RELEASES,'Unknown keyboard record release')
    result = tuple((KEYBOARD_CONST_ORIGINS[release]+end,(-(KEYBOARD_CONST_ORIGINS[release]+end))%4)
                   for end in KEYBOARD_RECORD_ENDS)
    require(tuple(size for _,size in result) == (2,2,3),'Keyboard record geometry differs')
    return result


def zone_record_alignment_spans(release):
    require(release in RELEASES,'Unknown zone record release')
    origins = [origin for owner,origin,extent in ARCHIVED_CONST_LAYOUTS[release] if owner == 'zone.c' and extent == 1207]
    require(len(origins) == 1,'Zone contribution identity differs')
    start = origins[0]+737  # First LEDATA range ends here; next begins at740.
    require((-start)%4 == 3,'Zone record geometry differs')
    return ((start,3),)


def verify_alignment(span,code=None):
    rows = span.get('data_ranges',[])
    require(len(rows) == 1,'Runtime alignment requires exactly one classified gap')
    row = rows[0]
    release = row.get('release')
    source = span.get('source')
    if source == 'zone_record_alignment.s':
        allowed = set(zone_record_alignment_spans(release))
    elif source == 'keyboard_record_alignment.s':
        allowed = set(keyboard_record_alignment_spans(release))
    elif source == 'archived_const_alignment.s':
        allowed = {(start,size) for _,start,size in archived_const_alignment_spans(release)}
    elif source == 'keyboard_const_alignment.s':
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
