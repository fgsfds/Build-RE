"""Check the CRT entry, exit, DOS EXEC and file startup members in both LE images."""
from pathlib import Path
import sys

from check_runtime_state import check_archive
from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from startup_bindings import HOOKS, check_data, check_hooks, stored_data


# WLIB order, CLIB3R 10.0a ordinal, demo address, length, absolute and total fields.
LAYOUT = (
    ('cmain386', 191, 0x6332b, 79, 5, 9),
    ('exit', 195, 0x60352, 47, 4, 6),
    ('spawn386', 12, 0x67790, 206, 19, 20),
    ('initfile', 165, 0x6adc6, 120, 8, 11),
    ('ioexit', 198, 0x6ae3e, 99, 3, 6),
)
NAMES = tuple(row[0] for row in LAYOUT)
RANGES = tuple(row[2:5] for row in LAYOUT)


def placements(stage, rekit, image, digest, *, demo):
    options = (['--compare-providers', stage / 'startup.exe'] if demo else
               ['--wlink-map', stage / 'startup.map', '--require-clean-map', '--require-all-members'])
    proof = report(rekit, 'omf-candidates', image, stage / 'rtlife.lib', '--segment', '_TEXT',
                   '--min-literal-bytes', '1', *options)
    source, = proof['inputs']
    counts = source['counts']
    require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
            and counts['modules'] == counts['compared'] == counts['placements'] == len(LAYOUT)
            and not proof['correlations']['conflicts'] and not proof['correlations']['competing_starts'],
            'Incomplete CRT entry and exit comparison')
    positions = {}
    for ordinal, (layout, part) in enumerate(zip(LAYOUT, source['matches'], strict=True), 1):
        name, _, address, size, absolute, total = layout
        pos, = part['placements']
        require((part['member']['ordinal'], part['member']['name']) == (ordinal, name)
                and (part['segment']['name'], part['segment']['size']) == ('_TEXT', size)
                and part['literal_bytes'] == size - 4 * total and len(pos['bindings']) == total
                and sum(not b['relative'] for b in pos['bindings']) == absolute,
                f'Wrong {name} CODE or fixups')
        require(pos['address'] == address if demo else pos['wlink']['supported'], f'Wrong {name} placement')
        if name == 'exit':
            symbols = [(p['segment'], p['offset'], p['name'], p['local']) for p in part['publics']]
            require(symbols == [(1, 0, '__null_int23_exit_', False), (1, 0, '_null_exit_rtn_', True),
                                (1, 1, 'exit_', False), (1, 25, '_exit_', False)] +
                    [(4, 4 * i, hook, False) for i, hook in enumerate(HOOKS)], 'Wrong exit hook symbols')
        positions[name] = pos
    if demo:
        info = proof['provider_comparison']
        require(info['equal'] and info['control_sha256'] == digest
                and (info['external_names'], info['providers']) == (23, 22)
                and [g['references'] for g in info['shared']] == [['_nmalloc_', 'malloc_']],
                'Wrong CRT entry and exit providers')
    else:
        info = proof['wlink_map']
        require(not info['diagnostics'] and not info['unsupported_inputs']
                and (info['public_names'], info['referenced_names'], info['supported_placements']) == (8, 23, 5),
                'Incomplete CRT entry and exit map')
    check_data(stored_data(image.read_bytes()), report(rekit, 'relocs', image), positions, demo)
    return {name: pos['address'] for name, pos in positions.items()}


def verify(stage, rekit, demo, digest, crt):
    members = tuple((name, ordinal, None) for name, ordinal, *_ in LAYOUT)
    check_archive(stage, rekit, None, crt, library_name='rtlife.lib', members=members, wasm={'spawn386'})
    check_hooks(report(rekit, 'relocs', stage / 'rtlife.lib'))
    return dict(linked=placements(stage, rekit, stage / 'startup.exe', digest, demo=False),
                demo=placements(stage, rekit, demo, digest, demo=True),
                code=551, absolute=39, relative=13, initialized_bytes=60, initialized_fields=3, zero_bytes=40)
