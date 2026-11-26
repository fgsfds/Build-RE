"""A retained null-overlay LNAMES index in the utility CONST record."""
from dataclasses import dataclass
from remaining_literal_data import literals
from pointer_bank_data import RELEASES, require

SOURCE = 'utility_segment_metadata.asm'
KIND = 'utility_segment_metadata'
NULL_OVERLAY_LNAME_INDEX = 1


@dataclass(frozen=True)
class Group:
    offset: int
    body: bytes


def groups(release):
    fields = literals(release, 'asciiz')
    newline = [f for f in fields if f.body == b'\n\0']
    bad_hex = [f for f in fields if f.body == b'Bad hex number: %s\0']
    require(len(newline) == len(bad_hex) == 1 and
            bad_hex[0].origin == newline[0].origin + 4,
            'Utility first literal and successor differ')
    # SEGDEF: attribute, uint32 size, name index, class index, overlay index.
    # The normal data header replaces bytes0..4; the newline replaces5..6.
    # Only the overlay index at7 is retained. The next byte is not initialized.
    overlay_position = 1 + 4 + 1 + 1
    data_header_size = 1 + 4
    relative = overlay_position - data_header_size
    require(relative == len(newline[0].body), 'Utility metadata placement differs')
    return (Group(newline[0].origin + relative, bytes([NULL_OVERLAY_LNAME_INDEX])),)


def selected(variant):
    require(type(variant) is int and 0 <= variant < len(RELEASES), 'Invalid utility variant')
    return groups(RELEASES[variant])[0]


def verify_span(span, code=None):
    bindings = span.get('bindings', {})
    require(set(bindings) == {'CODE_ORG', 'TEXT_VARIANT'}, 'Utility metadata bindings differ')
    group = selected(bindings['TEXT_VARIANT'])
    origin = span.get('object_relative_offset', span.get('offset'))
    expected = [dict(offset=0, size=len(group.body), kind=KIND)]
    require(span.get('source') == SOURCE and span.get('object') == 3 and
            origin == group.offset and bindings['CODE_ORG'] == origin and
            span.get('size') == len(group.body) and span.get('data_ranges') == expected and
            span.get('relocations') == [] and (code is None or code == group.body),
            'Utility metadata origin, extent, classification, body or relocation differs')
    delta = span['offset'] - origin
    require(delta >= 0 and delta % 4096 == 0, 'Invalid utility physical context')
    return expected
