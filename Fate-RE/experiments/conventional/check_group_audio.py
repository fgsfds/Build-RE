"""Verify the split resident objects against the complete audio controls."""
from collections import Counter

from verify import require
from match_objects import read_object
from omf_fixups import read_externals, read_fixups


# Order within the independent control objects, before interleaving.
GROUPS = {
    'hmiprot': ('hmimem', 'hmifree', 'hmicopy', 'hmitable', 'hmirec', 'hmixchg',
                'hmibuf', 'hmicmd11', 'sostimer', 'hmiset', 'hmirst'),
    'timerirq': ('hmimask', 'hmipit'),
    'audiocmd': ('hmiprim', 'hmisec', 'hmiaddr'),
    'mixserv': ('mixirq',),
    'inbegin': ('mixmix',),
    'outbegin': ('mixxfer',),
}
RANGES = (
    ('audio_empty_range_stub_64cfc_', 'timer_vector_noop_', 0x64cfc, 0x64f9d),
    ('audio_backend_region_start_', 'audio_helper_region_end_', 0x66390, 0x66b73),
    ('audio_empty_range_stub_66b74_', 'audio_empty_range_stub_67005_', 0x66b74, 0x67005),
    ('audio_input_region_start_', 'audio_input_region_end_', 0x6bdb8, 0x6dcf9),
    ('audio_output_region_start_', 'audio_output_region_end_', 0x6dcfc, 0x6e665),
)


def procedures(blob, name):
    """Compare symbol-relative operands as well as the instructions between them."""
    segments, publics = read_object(blob)
    code = bytes(segments[1]['data'])
    starts = sorted((offset, key) for segment, offset, key in publics if segment == 1)
    require(starts and starts[0][0] == 0 and segments[1]['name'] == '_TEXT',
            f'Missing audio entry in {name}')
    names = read_externals(blob)
    fields = list(read_fixups(blob))
    used = 0
    for (start, key), end in zip(starts, [p for p, _ in starts[1:]] + [len(code)], strict=True):
        cursor = start
        items = []
        for field in fields:
            at = field.offset
            if not start <= at < end:
                continue
            require(cursor <= at <= end - 4 and field.segment == 1 and field.width == 4
                    and field.location == 9 and not field.displacement, 'Unexpected driver operand')
            addend = int.from_bytes(code[at:at + 4], 'little')
            if field.target == (0, 1):
                # The unsplit assembler knows its own IRQ offset. WLINK
                # resolves the same reference between separate objects.
                require(name == 'hmiprot' and key == 'install_timer_vector_' and
                        at - start in (97, 141) and (addend, 'timer_irq_') in starts,
                        'Wrong local interrupt handler')
                symbol, addend = 'timer_irq_', 0
            else:
                require(field.target[0] == 2, 'Unexpected audio segment reference')
                symbol = names[field.target[1]]
            items.append((code[cursor:at], at - start, field.relative, field.frame, symbol, addend))
            cursor = at + 4
            used += 1
        require(start < end, 'Overlapping audio entry')
        if name == 'sostimer' and not start:
            require(key == RANGES[0][0] and code[:end] == b'\xc3' and not items,
                    'Changed timer boundary')
        else:
            yield key, items, code[cursor:end]
    require(used == len(fields), 'Missed driver fixup')


def controls(stage):
    def entries(name):
        return procedures((stage / (name + '.obj')).read_bytes(), name)

    count = fields = 0
    for control, names in GROUPS.items():
        baseline = list(entries(control))
        current = [item for name in names for item in entries(name)]
        require(current == baseline, f'Split code differs from {control}')
        count += len(current)
        fields += sum(len(items) for _, items, _ in current)
    require((count, fields) == (34, 98), 'Missing audio control procedures')


def check_vectors(position, handler):
    pointers = [(b['site'], b['target'].get('external'), b['offset'] + 0x10000)
                for b in position['bindings'] if b['object'] == 1 and not b['relative']]
    require(pointers == [(97, 'timer_irq_', handler), (141, 'timer_irq_', handler)],
            'The DOS and DPMI paths must install the same timer')


def locked_ranges(position, image, delta):
    """Verify both lock and unlock operations in the complete backend."""
    ends = {}
    expected = Counter()
    for first, last, start, stop in RANGES:
        ends[first], ends[last] = start - delta, stop - delta
        expected[first], expected[last] = 4, 2
    actual = Counter()
    for field in position['bindings']:
        name = field['target'].get('external')
        if name in ends:
            pc = ends[name] - 0x10000
            require(not field['relative'] and not field['addend'] and field['object'] == 1
                    and field['offset'] == pc and 0 <= pc < len(image) and image[pc] == 0xc3,
                    f'Changed memory lock boundary {name}')
            actual[name] += 1
    require(actual == expected, 'Incomplete audio memory lock references')


def check_audio(stage, regions, original, linked, old, new, delta):
    controls(stage)
    (_, a, b, _, _), = [row for row in regions if row[0] == 'hmilock']
    for code, locks, matches, slide in ((original, a, old, 0), (linked, b, new, delta)):
        locked_ranges(locks['placements'][0], code, slide)
        irq = matches['sostimer']['placements'][0]['address'] + 1
        require(irq + slide == 0x64cfd, 'Misplaced interrupt entry')
        check_vectors(matches['hmiset']['placements'][0], irq)
