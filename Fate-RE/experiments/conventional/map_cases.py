"""Execute complete linked board loaders against synthetic map records."""
from collections import Counter
from struct import pack_into

from check_mapload import BASE, ENTRY, UNITS, board_loader, board_setup
from verify import require
import check_board_loader as fixture
from check_start_hook import DS, image
from verify_c_leaf import FUNCTION_ADDRESSES


def check(path, inputs):
    require(__debug__, 'Map execution requires assertions')
    memory = image(path.read_bytes())
    body, writes, _, _ = inputs
    # Use the same virtual data base for both layouts. The link reserves
    # the original offsets, so these are ordinary loader additions.
    code = bytearray(body)
    for site, target in writes.items():
        pack_into('<I', code, site, DS + target)
    functions = {k: BASE + v for k, v in ENTRY.items()}
    doors = fixture.activation
    activation = memory[doors.ENTRY:doors.ENTRY+doors.LENGTH]
    helpers, originals = {}, {}
    for name, size in (('register_pan_sector', 73), ('setinterpolation', 70)):
        native = ENTRY[name + '_']
        original = FUNCTION_ADDRESSES[name + '_']
        helpers[name] = bytes(code[native:native + size])
        originals[name] = memory[original:original + size]
    totals = {}
    for model, count in ((board_loader, 11), (board_setup, 8)):
        initial = model is board_setup
        start, length = model.ENTRY, model.LENGTH
        expected = fixture.trace(memory, memory[start:start+length], start, activation, helpers=originals)
        calls = Counter(k for events, _ in expected for k, _ in events)
        require(len(expected) == count and all(calls[k] > 0 for k in helpers),
                'Board cases missed an interpolation or panning path')
        for unit in model.PUBLICS:
            at, extent, _, _ = UNITS[unit]
            actual = fixture.trace(memory, bytes(code[at:at+extent]), BASE + at, activation,
                                   initial=initial, functions=functions, helpers=helpers)
            require(actual == expected, f'{unit} changed a callback or final map state')
        totals['initial' if initial else 'destination'] = dict(
            cases=count, contexts=len(model.PUBLICS), pan=calls['register_pan_sector'],
            interpolation=calls['setinterpolation'])
    return totals
