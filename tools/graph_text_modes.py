"""Evidence for Watcom's GRAPH mode selectors and their BIOS helpers."""
from hashlib import sha256
import json


# Compare the 32-bit InitGener sequence from setrows.c and the VideoInt
# definition in gbios.h with GRAPH.LIB 10.0a member 104 and the linked CODE.
# The source revision and the comparison procedure are in RECONSTRUCTION.md.
HELPERS = {
    'source_sha256': 'd937a79c7df6f67a3577a6ee024f9af5685dfdd266a6a4f0ea8d203b3a5025bc',
    'charset_sha256': 'c13411e29e0504b7c87eda84d5cb67182f768e8036fb0b65a1dfd5b23741fbde',
    'bios_header_sha256': '92f3e39c3680af69295faead2557940909205c6b8f8e25e414ba5980d4a9d738',
    'member_sha256': '9de5a04dffc16ce08839134e65039572ceefb36658f5252d75e14a01ed6b9649',
}
VIDEO_INT = bytes.fromhex('66 55 cd 10 66 5d')
IDLE = bytes.fromhex('eb 00 eb 00 eb 00')
FONT = 0x968f0
# Only attributed inline ranges in these verified GRAPH members may
# inherit the VideoInt classification. Exclude the selector's switch table.
MODE_MEMBERS = {
    'setrows.obj': ('graphics/104', 0x96437, 0x9699e),
    'grsvga.obj': ('graphics/54', 0x95d74, 0x96106),
}


# Reviewed GRAPH 10.0a CODE offsets, relative to the member, and active
# call sites in the pinned Open Watcom sources. Two palette branches
# converge on one interrupt. Cirrus has no active caller in that revision.
# Its arguments, service and result checks are present in member 50 itself.
# These are ownership checks only. Neither build consumes this table.
DISPLAY_SERVICES = {
    49: ('sysmtype.obj', ((0x00f, 'VideoInt', 82), (0x02c, 'VideoInt_bx', 84),
                          (0x0e9, 'VideoInt_cx', 143), (0x109, 'EGA_Memory', 144),
                          (0x184, 'GetVideoMode', 169), (0x26e, 'Idle', 237))),
    50: ('svgainfo.obj', ((0x02a, 'VideoInt', 81), (0x213, 'VideoInt_bx', 165),
                          (0x235, 'VideoInt', 170), (0x304, 'VideoInt'))),
    51: ('setmode.obj', ((0x09f, 'VideoInt', 133), (0x0b0, 'GetVideoMode', 135))),
    56: ('vidmode.obj', ((0x0ea, 'EGA_Memory', 133),)),
    95: ('txtpos.obj', ((0x0b9, 'VideoInt', 86),)),
    100: ('vidmode.obj', ((0x1ed, 'EGA_Memory', 544), (0x46e, 'VideoInt', 889),
                          (0x486, 'VideoInt', 890), (0x49c, 'VideoInt', 892))),
    108: ('palrepl.obj', ((0x1a5, 'VideoInt', 330, 346),)),
    116: ('outtext.obj', ((0x191, 'VideoInt', 149), (0x2a1, 'VideoInt', 304))),
    142: ('stdrows.obj', ((0x110, 'GetVideoMode', 212), (0x16a, 'EGA_Memory', 218))),
    149: ('stdrows.obj', ((0x0b2, 'VideoInt', 118),)),
    154: ('bkgcolor.obj', ((0x044, 'VideoInt', 72),)),
}
MEMBER_PINS = '80f53dd408b7d3ded08762a378171d14a00ea6d2147643ff3d5564e8074df3de'
MODE_SHIFT = bytes.fromhex('d3 e2')


def display_members(history):
    """Use the existing member survey without accepting a changed placement or provider."""
    members = sorted((row for row in history['members'] if row['package'] == 'graphics'
                      and row['ordinal'] in DISPLAY_SERVICES and row['status'] == 'candidate'),
                     key=lambda row: row['ordinal'])
    keys = ('ordinal', 'member', 'member_sha256', 'address', 'size', 'references')
    pins = [[row[k] for k in keys] for row in members]
    if sha256(json.dumps(pins, separators=(',', ':')).encode()).hexdigest() != MEMBER_PINS:
        raise ValueError('GRAPH display member evidence differs')
    return members


def display_sites(history):
    from historical_crt import RAW_BIAS

    sites = {}
    for member in display_members(history):
        ordinal = member['ordinal']
        obj, calls = DISPLAY_SERVICES[ordinal]
        for offset, helper, *_ in calls:
            raw = int(member['address'], 16) + RAW_BIAS + offset
            body = IDLE if helper == 'Idle' else VIDEO_INT
            if raw in sites or not 0 <= offset <= member['size'] - len(body):
                raise ValueError('Invalid GRAPH display helper offset')
            sites[raw] = (obj, f'graphics/{ordinal}', helper, body)
    return sites


def tag_helpers(rows, image, *, sites=None):
    """Keep the mode shift separate from the historical assembly evidence."""
    for row in rows:
        if sites and row['region'] == 'CODE' and row['implementation'] == 'inline assembly':
            raw = int(row['raw_offset'], 16)
            if (raw == 0x9775a and row.get('object') == 'setmode.obj'
                    and row.get('alternatives') == ['graphics/51']):
                if row['bytes'] != len(MODE_SHIFT) or image[raw:raw+len(MODE_SHIFT)] != MODE_SHIFT:
                    raise ValueError('Changed GRAPH mode bit shift')
                yield dict(row, required_assembly='386 masked shift count')
                continue
            if raw in sites:
                obj, owner, helper, body = sites[raw]
                if row.get('object') == obj and row.get('alternatives') == [owner]:
                    if row['bytes'] != len(body) or image[raw:raw + len(body)] != body:
                        raise ValueError('Changed GRAPH display helper')
                    yield dict(row, historical_assembly=True, historical_helper=helper)
                    continue
        member = MODE_MEMBERS.get(row.get('object'))
        if (not member or row['region'] != 'CODE' or row.get('alternatives') != [member[0]]
                or row['implementation'] != 'inline assembly'):
            yield row
            continue
        start = int(row['raw_offset'], 16)
        end = start + row['bytes']
        if not member[1] <= start < end <= member[2]:
            raise ValueError('Mode helper outside its GRAPH routine')
        while start < end:
            if start == FONT and end == FONT + 24 and sha256(image[start:end]).hexdigest() == HELPERS['charset_sha256']:
                stop, helper = end, 'InitGener'
            elif start + len(VIDEO_INT) <= end and image[start:start + len(VIDEO_INT)] == VIDEO_INT:
                stop, helper = start + len(VIDEO_INT), 'VideoInt'
            else:
                raise ValueError('Unrecognized inline graphics mode operation')
            yield dict(row, raw_offset=hex(start), bytes=stop - start,
                       historical_assembly=True, historical_helper=helper)
            start = stop


def original_font_sites(transfer, row, sites):
    """Reject any C-to-inline change outside the two previously split sites."""
    if (transfer.get('original_helpers') != HELPERS or row.get('object') != 'setrows.obj'
            or row.get('symbol') != 'Load_MCGA_' or row.get('raw_offset') != FONT - 61
            or row.get('bytes') != 212 or row.get('compiler_slice') != [0, 212]
            or row.get('prior_slices') != ['other_font_video_segment_', 'graphics_byte_op_96903_']
            or row.get('compiler_to_original_inline_ranges') != [[62, 69], [80, 82]]
            or not set(range(61, 85)) <= sites):
        raise ValueError('Missing original MCGA font loop evidence')
    return set(range(62, 69)) | {80, 81}
