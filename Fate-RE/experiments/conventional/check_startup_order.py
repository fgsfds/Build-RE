"""Compare loader order, destinations and priorities for startup and bitmap callbacks."""
import argparse
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
from struct import unpack_from

from check_data_order import content_digest, encounter_order, symbols
from verify import DEMO, report, require


# In input order each member supplies its own XI and YI records. WLINK
# concatenates like segments for storage, but visits the fixups by module.
UNITS = ('argcv386', '386inite', '_8087386', 'stinit', 'stk386', 'environ',
         'bit', 'bmpmasks', 'emu387', 'dosinite', 'hook387')
INPUTS = '40551751ec6cc99e08f04375f51cc64f5ff389625b602d34deaef3b8d9dcd6ca'
STARTUP = '393df5c78499cb0cd3ef1eef00e912f6232a0b9b39dbabb3d3fdd4e979b4e7db'
JOINED = '8bb9c1ba9ae9226728118929832e9573eff6e3f926394c9901cbe1aaf68945fa'

# Module, logical slot, public, priority and verified demo CODE address.
# The two bitmap fields share one LEDATA record, reversed by WLINK 10.0.
TABLE = (
    ('argcv386', 0, '__Init_Argv_', 32, 0x63415),
    ('386inite', 1, '__init_387_emulator', 1, 0x60322),
    ('386inite', 6, '__fini_387_emulator', 1, 0x60327),
    ('_8087386', 2, '__chk8087_', 2, 0x6463b),
    ('stinit', 3, '__InitFiles_', 32, 0x6adc6),
    ('stinit', 7, '__full_io_exit_', 32, 0x6ae3e),
    ('stk386', 4, 'save_stack_selector', 32, 0x67010),
    ('environ', 5, '__setenvp_', 32, 0x6e6b9),
    ('bit', 1, 'replace_byte_run_', None, 0x73b6f),
    ('bit', 0, 'replace_masked_byte_', None, 0x73b60),
)


def check_table(blob, rows, callbacks, bitmap, targets=None):
    header = unpack_from('<I', blob, 60)[0]
    objects = header + unpack_from('<I', blob, header + 64)[0]
    _, data, _, page, _, _ = unpack_from('<6I', blob, objects + 24)
    base = unpack_from('<I', blob, header + 128)[0] + (page - 1) * 4096
    # The final YI pointer extends into implicit zero fill by one byte
    # in the demo and two in the smaller startup link.
    missing = 1 if targets is None else 2
    require(len(blob) == base + callbacks + 48 - missing, 'Unexpected initialized tail')
    blob += bytes(missing)
    expected = {}
    for _, slot, name, priority, original in TABLE:
        if priority is None:
            off = bitmap + 4 * slot
        else:
            off = callbacks + 6 * slot
            require(blob[base + off:base + off + 2] == bytes((0, priority)), f'Changed {name} priority')
            off += 2
        dest = original - 0x10000 if targets is None else targets[name]
        require(unpack_from('<I', blob, base + off)[0] == dest, f'Changed {name} address')
        expected[data + off] = dict(object=1, offset=dest)
    seen = []
    for _, group in groupby(rows, key=lambda row: row['page']):
        fields = [row for row in group if row['object'] == 2]
        if not any(row['site'] in expected for row in fields):
            continue
        for field in encounter_order(fields):
            site = field['site']
            if site in expected:
                require(field['width'] == 4 and field['target'] == expected[site], 'Changed callback fixup')
                seen.append(site)
    require(len(expected) == 10 and seen == list(expected), 'Changed callback order')


def verify(stage, repeat, rekit, reference):
    require(not stage.samefile(repeat), 'Use independent WMAKE stages')
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unexpected demo')
    check_table(demo, report(rekit, 'relocs', reference), 0x199b4, 0x199ac)
    image = stage / 'joined.exe'
    layout = report(rekit, 'le-summary', image)
    require(not layout['issues'] and layout['records'] == 979, 'Unexpected startup link')
    rows = report(rekit, 'relocs', image)
    names = symbols(stage / 'joined.map')
    for trial in (stage, repeat):
        inputs = ''.join(content_digest((trial / (u + '.obj')).read_bytes()) for u in UNITS)
        require(sha256(inputs.encode('ascii')).hexdigest() == INPUTS, 'Unexpected registration provider')
        require(sha256((trial / 'startup.exe').read_bytes()).hexdigest() == STARTUP,
                'Ordinary startup changed')
        raw = (trial / 'joined.exe').read_bytes()
        require(sha256(raw).hexdigest() == JOINED, 'Unexpected joined image')
        path = trial / 'joined.map'
        require(len(names) == 374 and symbols(path) == names, 'Changed mapped symbols')
        text = path.read_text('ascii')
        modules = re.findall(r'^Module: (\w+)\.obj\(', text, re.M)
        require(tuple(u for u in modules if u in UNITS) == UNITS, 'Changed loose module order')
        start = modules.index('argcv386')
        require([u for u, _ in groupby(r[0] for r in TABLE)] == modules[start:start + 7],
                'Unexpected registration sequence')
        code = {name: int(off, 16) for obj, off, name in names if obj == '0001'}
        data = {name: int(off, 16) for obj, off, name in names if obj == '0002'}
        # The eight-byte local selector saver precedes the first public in stk386.
        code['save_stack_selector'] = code['__CHK'] - 8
        xi, yi = [(int(off, 16), int(size, 16)) for off, size in
                  re.findall(r'^(?:XI|YI)\s+DATA\s+DGROUP\s+0002:(\w+)\s+(\w+)', text, re.M)]
        require(xi[1] == 36 and yi == (xi[0] + 36, 12), 'Unexpected initializer tables')
        start = data['_masked_byte_op']
        require(data['_byte_run_op'] == start + 4, 'Split bitmap callbacks')
        check_table(raw, rows, xi[0], start, code)
    return dict(sha256=JOINED, modules=len(UNITS), fields=len(TABLE), records=len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', required=True, type=Path)
    parser.add_argument('--repeat', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.stage, args.repeat, args.rekit, args.reference), indent=2))
