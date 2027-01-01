"""Check the original input and intro controls against the joint DOS objects."""
from collections import Counter

from verify import require
from match_objects import read_object
from omf_fixups import read_externals, read_fixups


# The scalar control names each key separately. Use the operands in the
# demo to check which 22 of the 25 editable scan codes are read here.
KEYS = (
    'forward', 'backward', 'left', 'right', 'run', 'strafe', 'action_11', 'action_10',
    'action_0', 'action_1', 'action_2', 'action_3', 'reset_view', 'strafe_left', 'strafe_right',
    'action_12', 'action_4', 'action_5', 'latched_secondary', 'toggle_mode',
    None, None, 'toggle_word', None, 'adjust_view',
)
SLOTS = {'_key_' + name: index for index, name in enumerate(KEYS) if name}
INTRO = (140, 1, 6, 9, 0x38a16)


def collector(blob, scalar):
    segments, publics = read_object(blob)
    code = bytes(segments[1]['data'])
    require(segments[1]['name'] == '_TEXT' and len(code) == 3097
            and publics == [(1, 0, 'collect_input_')], 'Changed input control')
    externals = read_externals(blob)
    result, keys = [], Counter()
    cursor = 0
    for item in read_fixups(blob):
        site = item.offset
        require((item.segment, item.width, item.location, item.frame, item.target[0], item.displacement)
                == (1, 4, 9, (1, 2), 2, 0) and cursor <= site <= len(code) - 4,
                'Unexpected input fixup')
        name = externals[item.target[1]]
        addend = int.from_bytes(code[site:site + 4], 'little')
        if name in SLOTS:
            require(scalar and not item.relative and not addend, 'Stale scalar key provider')
            name, addend = '_active_key_bindings', SLOTS[name]
        elif name == '_active_key_bindings':
            require(not scalar and not item.relative and addend in SLOTS.values(), 'Unexpected key index')
        if name == '_active_key_bindings':
            keys[addend] += 1
        result.append((site, code[cursor:site], item.relative, name, addend))
        cursor = site + 4
    require(len(result) == 281 and keys == Counter(SLOTS.values()) + Counter({2: 1, 3: 1, 5: 1, 6: 2, 18: 1}),
            'Changed input key reads')
    return result, code[cursor:]


def controls(stage):
    original = collector((stage / 'inp100.obj').read_bytes(), True)
    current = collector((stage / 'keyinput.obj').read_bytes(), False)
    require(original == current, 'Unexpected instruction or field change in input collector')
    # The next public follows the renderer switch table. The separate C
    # function ends before its two alignment bytes and seven pointers.
    intro, symbols = read_object((stage / 'showintr.obj').read_bytes())
    menu, entries = read_object((stage / 'menuunit.obj').read_bytes())
    start, = [at for segment, at, name in entries if segment == 1 and name == 'show_intro_']
    require(start == 1654 and symbols == [(1, 0, 'show_intro_')] and len(intro[1]['data']) == INTRO[0]
            and menu[1]['data'][start:start + INTRO[0]] == intro[1]['data'], 'Changed intro control')


def check_intro(first, second, slide, original, linked):
    """Check every byte outside the 15 independently paired operands."""
    start = first['placements'][0]['address'] - 0x10000
    other = second['placements'][0]['address'] + slide - 0x10000
    entries = [p['offset'] for p in second['publics'] if p['name'] == 'show_intro_' and p['segment'] == 1]
    require(entries == [slide] and slide == 1654 and start + 0x10000 == INTRO[-1]
            and first['segment']['size'] == INTRO[0] and start + INTRO[0] <= len(original)
            and 0 <= other <= len(linked) - INTRO[0], 'Wrong intro entry')
    cursor = 0
    for row in first['placements'][0]['bindings']:
        site = row['site']
        require(cursor <= site <= INTRO[0] - 4 and original[start + cursor:start + site] ==
                linked[other + cursor:other + site], 'Changed intro instructions')
        cursor = site + 4
    require(original[start + cursor:start + INTRO[0]] == linked[other + cursor:other + INTRO[0]]
            and original[start + INTRO[0] - 1] == 0xc3, 'Changed intro return')
