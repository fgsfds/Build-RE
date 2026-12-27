"""Evidence for Watcom's GRAPH mode selectors and their BIOS helpers."""
from hashlib import sha256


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
FONT = 0x968f0
# Only attributed inline ranges in these verified GRAPH members may
# inherit the VideoInt classification. Exclude the selector's switch table.
MODE_MEMBERS = {
    'setrows.obj': ('graphics/104', 0x96437, 0x9699e),
    'grsvga.obj': ('graphics/54', 0x95d74, 0x96106),
}


def tag_helpers(rows, image):
    """Mark only complete BIOS calls and the original 24-byte font loop."""
    for row in rows:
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
