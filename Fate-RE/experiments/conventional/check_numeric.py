"""Check the source-only DOS arithmetic link, including its cross-object short branch."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from verify_c_leaf import LEAVES, parsed_leaf_object

MODES = ('i32', 'u32', 'i16', 'u16', 'i8', 'u8')
ALIASES = tuple(f'truncate_for_{mode}_' for mode in MODES)
UNITS = {
    'rtdiv': ('div_',),
    'fltint': tuple(f'float_to_{mode}_' for mode in MODES),
    'flttrunc': ('truncate_float_', 'truncate_magnitude_', 'truncate_shift_left_',
                 'truncate_limit_', 'truncate_float_zero_'),
    'u32float': ('u32_to_float_',),
    'i32float': ('i32_to_float_',),
    'fltwiden': ('float_to_double_',),
    'fltedge': ('float_positive_zero_', 'float_largest_finite_'),
}
IMAGES = {
    11392: '3d20b68348999d061ec5c70440b6d0dd50fe8e2dbc63238ce9b958803b307b31',
    10832: '9c84c71448313a4aed51a0b03403e2a16ab8f134319090ee82d282c45616574b',
}


def layout(names):
    first = LEAVES[names[0]][0]
    size = 0
    entries = []
    for name in names:
        raw, length = LEAVES[name]
        require(raw == first + size, f'Gap before {name}')
        entries.append((name, size))
        size += length
    return first - 0x25600, size, entries


RANGES = [(start, size, 0) for start, size, _ in map(layout, UNITS.values())]


def check_code(code, demo):
    """All relative displacements survive because the conversion block moves intact."""
    cursor = 0
    offsets = {}
    for unit, (address, size, _) in zip(UNITS, RANGES, strict=True):
        raw = address + 0x25600
        offsets[unit] = cursor
        require(code[cursor:cursor + size] == demo[raw:raw + size], f'Different bytes in {unit}')
        cursor += size
    require(cursor == 348 and len(code) == cursor + 6, 'Unexpected arithmetic or exit size')
    # JNS has no OMF fixup. Its signed displacement must still land on the
    # unsigned entry, even if the separate relative CALL binds correctly.
    branch = offsets['i32float'] + 2
    require(code[branch] == 0x79 and branch + 2 + int.from_bytes(
        code[branch + 1:branch + 2], 'little', signed=True) == offsets['u32float'], 'Wrong signed tail')
    return offsets


def verify(stage, rekit, reference, controls):
    exe = stage / 'numeric.exe'
    le = report(rekit, 'le-summary', exe)
    require(not le['issues'] and le['sha256'] == IMAGES.get(le['header_offset'])
            and (le['objects'], le['pages'], le['records'], le['unique_sites']) == (3, 1, 0, 0),
            'Unexpected arithmetic image or relocations')
    require(not list(stage.rglob('*.lib')) and '.lib(' not in (stage / 'numeric.map').read_text('ascii').lower(),
            'Unexpected library in arithmetic link')
    page = le['layout']['data_pages']
    offsets = check_code(exe.read_bytes()[page['offset']:page['offset'] + page['bytes']], reference.read_bytes())
    objects = [stage / (unit + '.obj') for unit in UNITS]
    if controls:
        for obj in objects:
            require(parsed_leaf_object(obj.read_bytes()) == parsed_leaf_object((controls / obj.name).read_bytes()),
                    f'Exact-build object differs for {obj.name}')
    proof = report(rekit, 'omf-candidates', exe, *objects, '--companions', '--compare-providers', reference,
                   '--wlink-map', stage / 'numeric.map', '--wlink-aliases', stage / 'numeric.rsp', '--require-clean-map')
    link, graph = proof['wlink_map'], proof['provider_comparison']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (7, 17, 7),
            'Incomplete arithmetic map')
    require(graph['equal'] and graph['control_sha256'] == DEMO and
            (graph['external_names'], graph['providers']) == (7, 2), 'Changed arithmetic providers')
    require(tuple(a['alias'] for a in link['aliases']) == ALIASES and all(
        a['verified'] and a['target']['symbol'] == 'truncate_float_' and a['target']['object'] == 1
        and a['target']['offset'] == offsets['flttrunc'] for a in link['aliases']), 'Wrong truncation aliases')
    calls = []
    for (unit, names), source in zip(UNITS.items(), proof['inputs'], strict=True):
        match, = source['matches']
        pos, = match['placements']
        _, size, entries = layout(names)
        require(not source['skipped'] and pos['wlink']['supported'] and not pos['companions']
                and match['segment']['size'] == size and pos['address'] == 0x10000 + offsets[unit]
                and [(p['name'], p['offset']) for p in match['publics'] if not p['local']] == entries,
                f'Changed arithmetic placement for {unit}')
        for field in pos['bindings']:
            require(field['relative'] and field['object'] == 1 and not field['addend']
                    and not field['target']['local'], f'Unexpected fixup in {unit}')
            calls.append((unit, field['site'], field['target']['external'], field['offset']))
    expected = [('fltint', 10 * i + 4, name, offsets['flttrunc']) for i, name in enumerate(ALIASES)]
    expected.append(('i32float', 7, 'u32_to_float_', offsets['u32float']))
    require(calls == expected, 'Changed call order or target')
    return dict(sha256=le['sha256'], code=sum(size for _, size, _ in RANGES),
                entries=link['public_names'], calls=len(calls), aliases=len(ALIASES), sites=le['unique_sites'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--controls', type=Path)
    parser.add_argument('--repeat', type=Path, required=True)
    args = parser.parse_args()
    require(sha256(args.reference.read_bytes()).hexdigest() == DEMO, 'Unknown reference')
    require(args.stage.resolve() != args.repeat.resolve(), 'Use a second stage')
    result = verify(args.stage, args.rekit, args.reference, args.controls)
    require(verify(args.repeat, args.rekit, args.reference, args.controls) == result, 'Changed repeated link')
    for name in (*UNITS, 'strstart'):
        obj = name + '.obj'
        require((args.stage / obj).read_bytes() == (args.repeat / obj).read_bytes(), 'Changed object ' + obj)
    print(json.dumps(result, indent=2))
