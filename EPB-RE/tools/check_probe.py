"""Check menu hit regions and both versions of the numeric tag renderer."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


# Inclusive screen limits in the order in which EPB tests them.
SUPPLIES = [
    (95, 115, 105, 135, 'increase', 1), (190, 115, 200, 135, 'decrease', 2),
    (110, 115, 185, 135, 'buy_amount', 3), (110, 160, 185, 170, 'refill_team', 3),
]
GUNS = [
    (10, 150, 20, 165, 'previous_page', 1), (120, 150, 130, 165, 'next_page', 2),
    (5, 170, 35, 190, 'back_store', 3), (5, 30, 120, 140, 'buy_gun', 4),
]
AREAS = {
    0: [(75, 100, 100, 150, 'store', 0), (5, 165, 70, 200, 'quick_start', 1),
        (235, 125, 275, 175, 'tournament_start', 2), (205, 45, 285, 75, 'practice', 3),
        (105, 155, 200, 180, 'quit', 4)],
    100: [(35, 40, 90, 70, 'roster', 1), (35, 80, 85, 105, 'guns', 2),
          (155, 140, 280, 200, 'paint', 3), (140, 60, 169, 165, 'air', 4),
          (230, 60, 290, 125, 'road', 5)],
    102: [(30, 175, 115, 185, 'surplus', 1), (210, 175, 275, 185, 'return_store', 2)],
    103: [(30, 175, 115, 185, 'back_roster', 1)],
    200: [(45, 130, 100, 155, 'tournament_setup', 1), (170, 40, 300, 200, 'road', 2)],
    150: GUNS, 151: GUNS, 152: GUNS, 153: GUNS, 160: SUPPLIES, 170: SUPPLIES,
}


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {'CONTROL_GetMouseSensitivity': 0, 'MOUSE_GetPosition': 2,
             'menutextc': 5, 'KB_FlushKeyboardQueue': 0, 'rotatesprite': 12}
    if update:
        stubs['integer_abs'] = 1
    sym, put, get, expect, call, _, calls = scripted_game(target, objects, sections, rows, build, stubs)

    def probe(menu, x, y, buttons, controller=1, present=1):
        put(sym['_ControllerType'], 'i', controller)
        put(sym['_CONTROL_MousePresent'], 'i', present)
        put(sym['_current_menu'], 'i', menu)
        put(sym['_menu_dz'], 'i', -305)
        put(sym['_menu_yaw'], 'i', 701)
        put(sym['_buttonstat'], 'h', buttons)
        put(sym['_escape_pressed'], 'B', 1)

        def position(px, py):
            put(px, 'i', x)
            put(py, 'i', y)

        expect('CONTROL_GetMouseSensitivity', result=0x197)
        if controller == 1 and present:
            put(sym['_menu_x'], 'i', -1)
            put(sym['_menu_y'], 'i', -1)
            expect('MOUSE_GetPosition', sym['_menu_x'], sym['_menu_y'], effect=position)
            movement = (-305, 701)
        else:
            # With no new mouse sample the previous position is still tested.
            position(sym['_menu_x'], sym['_menu_y'])
            movement = (0, 0)
        label, selection = sym['_menu_empty'], 100
        for left, top, right, bottom, key, number in AREAS.get(menu, ()):
            if left <= x <= right and top <= y <= bottom:
                label, selection = sym['_label_' + key], number
        expect('menutextc', 150, 197, 0, 0, label)
        expect('KB_FlushKeyboardQueue')
        result = call('probe', 186, 124, 0, 0, full=True)
        expected = selection if buttons & 1 else -1 if buttons & 2 else 100
        require(result == (expected & 0xffffffff), f'Menu {menu} at {x},{y} buttons {buttons}')
        require(get(sym['_escape_pressed'], 'B') == (0,), 'Escape key release')
        actual = (get(sym['_menu_dz'], 'i')[0], get(sym['_menu_yaw'], 'i')[0])
        require(actual == movement, 'Mouse motion reset')

    for menu, areas in AREAS.items():
        for x, y, right, bottom, _, _ in areas:
            for px, py in ((x, y), (right, bottom), (x - 1, y), (right + 1, bottom),
                           (x, y - 1), (right, bottom + 1)):
                probe(menu, px, py, 1)
    for menu in (-1, 101, 149, 154, 159, 161, 171):
        probe(menu, 100, 120, 1)
    for buttons in (0, 1, 2, 3, 4):
        probe(100, 160, 155, buttons)
        probe(100, 160, 155, buttons, controller=0)
        probe(100, 160, 155, buttons, present=0)

    put(sym['_xdim'], 'i', 641)
    put(sym['_ydim'], 'i', 481)
    widths = [4, 8, 13, 5, 7, 9, 12, 11, 3, 10]
    put(sym['_tilesizx'] + 1306 * 2, '10h', *widths)

    def draw(tile, x):
        expect('rotatesprite', x << 16, -3 << 16, 65536, 0, tile, 0, 0, 26, 0, 0, 640, 480)

    for mode in (0, 1):
        for value in (0, 1, 151, 809, -1, -72, -1000, -2147483648, 2147483647):
            x = 42
            if value == 0 or (value < 0 and not update):
                draw(1306, x)
                result = 1
            else:
                if value < 0:
                    draw(1335, x - 50)
                # The update passes the signed C remainder to integer_abs.
                digits = [int(d) for d in reversed(str(abs(value)))]
                if update:
                    for digit in digits:
                        expect('integer_abs', -digit if value < 0 else digit, result=digit)
                x -= sum(widths[digit] - 1 for digit in digits) // 2
                for digit in digits:
                    if update:
                        expect('integer_abs', -digit if value < 0 else digit, result=digit)
                    draw(1306 + digit, x)
                    x -= widths[digit] + 2
                result = x
            actual = call('tag_number', 42, 9, value, mode, full=True)
            require(actual == (result & 0xffffffff), f'Tag advance for {value}')
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path)
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    units = {u['name']: u for u in registrations()}
    for target, info in versions.items():
        rows = [units['probe'], units['tagnumu' if target == 'update' else 'tagnum']]
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'menu probe and tag calls passed')


if __name__ == '__main__':
    main()
