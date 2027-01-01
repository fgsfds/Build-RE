"""Check the engine return shared by collision and rotation in the joint link."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from check_group_calls import code_map, direct_branch
from le_fixups import pointer_range, read_le_fixups
from verify import report, require


def shared_return(code, clip, rotate):
    """The collision test owns the nine-byte tail that also pops three arguments."""
    end = clip - 0x10000 + 216
    require(end >= 216 and code[end:end + 9] == bytes.fromhex('83c40c5d5f5ec20c00'),
            'Changed collision return')
    direct_branch(code, rotate + 142, clip + 216, 0xe9)


def check_rotation(stage, rekit, demo, old_code, new_code, before, after, symbols):
    """The signed displacement changes when WCC386 places the two functions together."""
    info = report(rekit, 'omf-candidates', stage / 'group.exe', stage / 'rotpair.obj',
                  '--segment', '_TEXT', '--wlink-map', stage / 'group.map', '--require-clean-map')
    unit, = info['inputs']
    match, = unit['matches']
    placement, = match['placements']
    require(not unit['skipped'] and placement['wlink']['supported'] and
            match['segment']['size'] == 371 and
            [(p['name'], p['offset'], p['local']) for p in match['publics']] ==
            [('clipinsideboxline_', 0, False), ('rotatepoint_', 225, False)],
            'Wrong collision or rotation object')
    old_clip, old_rotate = 0x4c1b2, 0x5437c
    clip = placement['address']
    rotate = clip + 225
    mapped = code_map((stage / 'group.map').read_text(encoding='ascii'))
    for name, origin, target in (('clipinsideboxline_', old_clip, clip), ('rotatepoint_', old_rotate, rotate)):
        require(name not in symbols and mapped[name] == [(target, 'rotpair.obj')],
                f'Shadowed rotation pair entry {name}')
        symbols[name] = origin, target

    shared_return(old_code, old_clip, old_rotate)
    shared_return(new_code, clip, rotate)
    # Neither CODE interval contains a relocation other than the sine table fields.
    pointers = read_le_fixups(demo.read_bytes())['pointers']
    old_obj, old_sine = before['_sintable']
    new_obj, new_sine = after['_sintable']
    require(old_obj == new_obj == 2 and not pointer_range(pointers, old_clip, 225) and
            pointer_range(pointers, old_rotate, 146) == {37: 0x80000 + old_sine, 70: 0x80000 + old_sine},
            'Wrong demo rotation operands')
    require([(r['site'], r['target'].get('external'), r['addend'], r['relative'], r['object'], r['offset'])
             for r in placement['bindings']] ==
            [(225 + i, '_sintable', 0, False, 2, new_sine) for i in (37, 70)],
            'Wrong linked rotation operands')

    def region(code, base, size):
        start = base - 0x10000
        require(0 <= start <= len(code) - size, 'Engine routine outside CODE')
        return code[start:start + size]

    require(region(old_code, old_clip, 225) == region(new_code, clip, 225), 'Changed collision instructions')
    source = region(old_code, old_rotate, 146)
    linked = region(new_code, rotate, 146)
    for start, end in ((0, 37), (41, 70), (74, 142)):
        require(source[start:end] == linked[start:end], 'Changed rotation instructions')
    return dict(regions=2, bytes=371, fields=2)
