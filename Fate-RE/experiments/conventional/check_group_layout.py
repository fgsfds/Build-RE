"""Verify the continuous WLINK layout from sprite placement to the end of the rasterizer."""
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import re

import check_runtime_entry
from check_group_audio import check_audio
from check_group_input import INTRO
from check_group_order import PRIVATE, map_rows
from check_library import LEGACY
from check_menus import PROVEN, UNITS, add_providers, provider_groups
from verify import DEMO, report, require

from capstone_helpers import verify_video_alignment
from match_objects import read_object
from omf_identity import records


START, END = 0x2e5fc, 0x753af
# Last address of the previous contribution (exclusive), next module, alignment.
# seg386 and environ have empty word-aligned CODE contributions.
GAPS = {
    0x40b81: ('whasm', 2), 0x5ff05: ('cstrt386', 4),
    0x601df: ('seg386', 2), 0x60321: ('386inite', 2),
    0x62ddc: ('__stos', 16), 0x6439b: ('dosinite', 2),
    0x64cfb: ('sostimer', 4), 0x6700f: ('stk386', 2),
    0x67571: ('environ', 2), 0x67a41: ('emu387', 4),
    0x6ad8d: ('ini87386', 2), 0x6bdb7: ('mixmix', 4),
    0x6dcfa: ('mixxfer', 4), 0x6e78d: ('error386', 2),
    0x73fe8: ('graster', 16),
}
# Several tiny routines have the same encoding. These are independent
# anchors in the demo, checked again against the surrounding contributions.
PAIRS = ({'labs': 0x602c3, 'close': 0x6219a}, {'intabs': 0x6032c, 'remove': 0x64c52})
HANDLER = 0x63414


def text_alignment(blob, segment='_TEXT'):
    segments, *_ = read_object(blob)
    definitions = [r for r in records(blob) if r[0] in (0x98, 0x99)]
    row, = [r for r, s in zip(definitions, segments[1:], strict=True)
            if s['name'].upper() == segment and s['cls'] == 'CODE']
    return {1: 1, 2: 2, 3: 16, 5: 4}[row[3] >> 5]


def check_fill(image, cursor, following, alignment):
    require(cursor >= 0x10000 and following == (cursor + alignment - 1) // alignment * alignment
            and following > cursor, 'Changed WLINK alignment')
    require(image[cursor - 0x10000:following - 0x10000] == bytes(following - cursor),
            'Nonzero CODE alignment')
    return following - cursor


def contributions(stage, modules):
    """Merge the CODE segments in address order, retaining empty contributions."""
    rows = []
    for _, name, line in map_rows(stage, modules):
        match = re.search(r'\s(\S+)\s+CODE\s+0001:([0-9a-f]+)\s+!\s+([0-9a-f]+)$', line)
        if match:
            rows.append((name, 0x10000 + int(match[2], 16), int(match[3], 16), match[1].upper()))
    return sorted(rows, key=lambda row: (row[1], row[2]))


def unit_key(name, segment):
    # bit.obj has two pieces separated by the C selectors.
    return 'bitcopy' if name == 'bit' and segment == 'BITCOPY_TEXT' else name


def check_chain(stage, modules, regions, entry, original, linked):
    proven = {}
    for unit, first, second, slide, _ in regions:
        old, = first['placements']
        new, = second['placements']
        if START <= old['address'] < END:
            require(unit not in proven, 'Repeated layout unit')
            proven[unit] = old['address'], new['address'] + slide, first['segment']['size']
    delta = START - proven['spawnpos'][1]
    require(len(proven) == 83 and delta > 0 and delta % 16 == 0 and
            all(a - b == delta for a, b, _ in proven.values()), 'Moved game or engine member')
    # The standalone intro fills the end of the first menu slice.
    # Exclude the renderer alignment, switch table and body.
    slices = {**PROVEN, 'show_intro_': INTRO}
    for name, spec in slices.items():
        require(proven.pop(name) == (spec[-1], spec[-1] - delta, spec[0]), 'Moved menu slice')
    menu = UNITS['menuunit']
    excluded = menu[0] - sum(row[0] for row in slices.values())
    require(excluded == 1562, 'Changed menu exclusion')
    proven['menuunit'] = menu[-1], menu[-1] - delta, menu[0]
    proven['printf'] = proven.pop('rtprint')
    proven['graster'] = proven.pop('raster')
    proven['cstrt386'] = entry['demo'], entry['linked'], 727

    cursor = START
    padding = {}
    runtime = {}
    count = 0
    sections = Counter()
    for name, at, size, section in contributions(stage, modules):
        address = at + delta
        if not START <= address < END:
            continue
        if cursor in GAPS:
            expected, alignment = GAPS[cursor]
            blob = (stage / (name + '.obj')).read_bytes()
            require(name == expected and text_alignment(blob, section) == alignment,
                    f'Incorrect alignment before {expected}')
            fill = check_fill(original, cursor, address, alignment)
            require(check_fill(linked, cursor - delta, at, alignment) == fill, 'Changed gap length')
            padding[hex(cursor)] = fill
            cursor = address
        require(cursor == address, f'Unexpected gap or overlap before {name}')
        if not size:
            continue
        sections[section] += 1
        name = unit_key(name, section)
        if name in proven:
            require(proven.pop(name) == (address, at, size), f'Incorrect placement of {name}')
        else:
            require(address >= 0x601e0 and name not in runtime, f'Unexpected contribution {name}')
            runtime[name] = address, size
        count += 1
        cursor += size
    require(sections == Counter(_TEXT=234, GRAPH_TEXT=49, BITOPS_TEXT=2, BITCOPY_TEXT=1,
                                MATH_TEXT=6, RASTER_TEXT=1), 'Changed CODE segments')
    require(not proven and cursor == END and count == 293 and len(padding) == len(GAPS)
            and sum(padding.values()) == 30 and len(runtime) == 211, 'Incomplete joint layout')
    return runtime, delta, dict(start=START, end=END, linked_start=START - delta,
                                span=END - START, contributions=count, gaps=padding,
                                menu_excluded=excluded, matched=END - START - excluded)


def handler(stage, rekit, image, address, demo):
    """crwd386 has a private, one-byte RET. Follow the FPE handler pointer."""
    options = (['--target-range', '0x14468', '65'] if demo else
               ['--wlink-map', stage / 'group.map', '--require-clean-map'])
    path = stage / 'crwd386.obj'
    data = report(rekit, 'omf-candidates', image, path, '--data', '--object', '2', *options)
    part, = data['inputs'][0]['matches']
    pos, = [p for p in part['placements'] if demo or p['wlink']['supported']]
    binding, = pos['bindings']
    names = [s['name'] for s in part['publics'] if s['offset'] == 61]
    require(part['segment']['size'] == 65 and names == ['__FPE_handler', '___FPE_handler']
            and binding['site'] == 61 and binding['object'] == 1 and binding['addend'] == 0
            and binding['target'] == {'segment': 1, 'name': '_TEXT', 'size': 1, 'class': 'CODE'}
            and binding['offset'] + 0x10000 == address, 'Wrong DOS extender handler')
    code = report(rekit, 'omf-candidates', image, path, '--min-literal-bytes', '1',
                  '--target-range', str(binding['offset']), '1')
    match, = code['inputs'][0]['matches']
    target, = match['placements']
    require(match['literal_bytes'] == 1 and not target['bindings'] and target['address'] == address,
            'Wrong private handler')
    return match


# Identical returns, short instructions and the two GRAPH field setters
# can match more than one address. Restrict each to its own map position.
SHORT = ('timend', 'nmemneed', 'drvbegin', 'drvend', 'mixbegin', 'mixend', 'mixmix',
         'inend', 'mixxfer', 'outend', 'txpath', 'chspace', 'txalign', 'gstklowr')


def batches(runtime):
    small = PAIRS[0] | PAIRS[1]
    require(all(runtime[k][0] == a for k, a in small.items()) and runtime['crwd386'] == (HANDLER, 1),
            'Moved short runtime procedure')
    require(all(runtime[name] == (address, size) for name, (address, size, _) in PRIVATE.items()),
            'Unexpected private CODE placement')
    separate = {*small, 'crwd386', *PRIVATE, *SHORT, 'bitcopy'}
    for start, end in ((0x601e0, 0x64cfb), (0x64cfc, 0x6e912), (0x6e912, 0x73fe8)):
        names = [n for n, (a, _) in runtime.items() if start <= a < end and n not in separate]
        yield names, [(start, end - start)], True
    for pair in PAIRS:
        yield list(pair), [(a, 1) for a in pair.values()], True
    for name in (*SHORT, *PRIVATE):
        yield [name], [(runtime[name][0], 1)], name not in PRIVATE


@contextmanager
def group_aliases(stage):
    # WLINK follows nested response files. Expand the includes for
    # rekit's alias reader only, without writing to the build directory.
    response = (stage / 'group.rsp').read_text(encoding='ascii')
    for name in ('rtlink.rsp', 'netbind.rsp', 'syncall.rsp', 'drawbind.rsp'):
        require(response.count('@' + name) == 1, f'Missing or repeated {name}')
        response = response.replace('@' + name, (stage / name).read_text(encoding='ascii').strip())
    require('@' not in response, 'Unexpected response include')
    with TemporaryDirectory() as temp:
        aliases = Path(temp) / 'flat.rsp'
        aliases.write_text(response, encoding='ascii')
        yield aliases


def placements(stage, rekit, image, runtime, digest, *, delta=0):
    with group_aliases(stage) as aliases:
        return find_code(stage, rekit, image, runtime, digest, aliases, delta)


def find_code(stage, rekit, image, runtime, digest, aliases, delta):
    result = {'crwd386': handler(stage, rekit, image, HANDLER - delta, not delta)}
    for names, ranges, mapped in batches(runtime):
        files = [stage / (name + '.obj') for name in names]
        args = []
        for start, length in ranges:
            args.extend(('--target-range', hex(start - delta - 0x10000), str(length)))
        if delta and mapped:
            args.extend(('--wlink-map', stage / 'group.map', '--require-clean-map'))
            if 'dosio' in names:
                args.extend(('--wlink-aliases', aliases))
        info = report(rekit, 'omf-candidates', image, *files, '--all-code',
                      '--min-literal-bytes', '1', '--fixup-order', *args)
        require(info['image_sha256'] == digest and info['base'] == 0x10000 and
                not info['correlations']['conflicts'] and not info['correlations']['competing_starts'],
                'Ambiguous runtime placement')
        for name, source in zip(names, info['inputs'], strict=True):
            require(not source['skipped'] and len(source['matches']) == (2 if name == 'bit' else 1),
                    f'Unexpected CODE scope for {name}')
            for match in source['matches']:
                key = unit_key(name, match['segment']['name'].upper())
                pos, = match['placements']
                require(key not in result and (not delta or not mapped or pos['wlink']['supported'])
                        and (pos['address'] + delta, match['segment']['size']) == runtime[key],
                        f'Unconfirmed runtime placement for {key}')
                result[key] = match
    require(runtime.keys() == result.keys(), 'Incomplete runtime comparison')
    return result


def pair_targets(forward, reverse, a, b, delta):
    """Moving a section cannot split, merge or change the class of a target."""
    require(a[0] == b[0] and forward.setdefault(a, b) == b and reverse.setdefault(b, a) == a,
            'Split or merged runtime target')
    if a[0] == 1 and START <= 0x10000 + a[1] < END:
        require(a[1] == b[1] + delta, 'Changed relative position within the chain')


def compare_runtime(first, second, original, linked, delta, regions):
    """Check every field, including private calls, tail jumps and segment references."""
    from check_group_calls import direct_branch

    counts = Counter()
    forward, reverse = {}, {}
    old, new = {}, {}
    for name in first:
        a, b = first[name], second[name]
        require(a['segment'] == b['segment'] and a['publics'] == b['publics'] and
                a['literal_bytes'] == b['literal_bytes'], f'Changed runtime scope in {name}')
        left, = a['placements']
        right, = b['placements']
        counts['bytes'] += a['segment']['size']
        counts['literals'] += a['literal_bytes']
        for x, y in zip(left['bindings'], right['bindings'], strict=True):
            require(all(x[k] == y[k] for k in ('site', 'relative', 'frame', 'target', 'addend', 'object')),
                    f'Changed runtime binding in {name}')
            pair_targets(forward, reverse, (x['object'], x['offset']), (y['object'], y['offset']), delta)
            if x['relative']:
                pc = left['address'] + x['site']
                opcode = original[pc - 0x10000 - 1]
                conditional = 0x80 <= opcode <= 0x8f
                require(opcode in (0xe8, 0xe9) or conditional, f'Unexpected runtime branch in {name}')
                if conditional:
                    require(original[pc - 0x10002] == linked[pc - delta - 0x10002] == 0x0f,
                            'Missing conditional jump prefix')
                require(x['object'] == 1 and (not x['addend'] or
                        (x['target'] == {'segment': 2, 'name': '_TEXT', 'class': 'CODE', 'size': 12838}
                         and name == 'emu387' and x['offset'] + 0x10000 == left['address'] + x['addend']
                         and 0 <= x['addend'] < 12838)), f'Wrong branch target in {name}')
                direct_branch(original, pc, 0x10000 + x['offset'], opcode)
                direct_branch(linked, pc - delta, 0x10000 + y['offset'], opcode)
                counts['conditional' if conditional else 'calls' if opcode == 0xe8 else 'jumps'] += 1
            else:
                counts['absolute'] += 1
        # Local symbols such as mem_putc_ can name distinct private functions.
        for targets, pos in ((old, left), (new, right)):
            add_providers(targets, {'bindings': [r for r in pos['bindings'] if not r['target'].get('local')]})
    require(counts == Counter(bytes=56705, literals=46897, absolute=1609, calls=731, jumps=93,
                              conditional=19)
            and len(forward) == 780 and old.keys() == new.keys() and len(old) == 336
            and provider_groups(old) == provider_groups(new) and len(provider_groups(old)) == 332,
            'Changed runtime CODE or providers')
    shared = set()
    for _, a, b, slide, _ in regions:
        for targets, match, start in ((old, a, 0), (new, b, slide)):
            pos, = match['placements']
            for row in pos['bindings']:
                key = row['target'].get('external')
                if key in targets and start <= row['site'] < start + a['segment']['size']:
                    require(targets[key] == (row['object'], row['inferred_base']),
                            f'Conflicting game and runtime references to {key}')
                    shared.add(key)
    require(len(shared) == 25, 'Missing common game and runtime references')
    return dict(contributions=len(first), targets=len(forward), shared=len(shared), **counts)


def verify_layout(stage, modules, rekit, demo, control, regions, original, linked, digest):
    verify_video_alignment((stage / 'whasm.obj').read_bytes(), (stage / 'vgapal.obj').read_bytes())
    entry = check_runtime_entry.verify(stage, rekit, demo, LEGACY, digest, trial='group',
                                       clib=control / 'lib386/dos/clib3r.lib')
    runtime, delta, result = check_chain(stage, modules, regions, entry, original, linked)
    old = placements(stage, rekit, demo, runtime, DEMO)
    new = placements(stage, rekit, stage / 'group.exe', runtime, digest, delta=delta)
    check_audio(stage, regions, original, linked, old, new, delta)
    result['startup'] = entry
    result['runtime'] = compare_runtime(old, new, original, linked, delta, regions)
    runtime_regions = [(name, part, new[name], 0, None) for name, part in old.items()]
    return result, runtime_regions
