"""Verify the ten heap, startup and formatting services in the combined startup link."""
from hashlib import sha256
from pathlib import Path
import sys

from check_library import LEGACY, check_sections
import check_runtime_format as formats
import check_runtime_heap as heap
import check_runtime_io as streams
import check_runtime_startup as startup
from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from startup_bindings import check_service_order


# Reuse the source sections and original ranges proven in the smaller links.
MEMBERS = (startup.MEMBERS + streams.MEMBERS[2:] + heap.MEMBERS
           + (formats.MEMBERS[0], formats.MEMBERS[2]))
RANGES = (startup.RANGES + streams.RANGES[2:] + heap.RANGES
          + (formats.RANGES[0], formats.RANGES[2]))
ORDINALS = (189, 197, 354, 150, 170, 208, 3, 308, 106, 173)
OBJECTS = tuple(name for name, _ in MEMBERS)
# fmtsp.obj declares the module sprintf. The WLINK search order differs from WLIB.
NAMES = OBJECTS[:-2] + ('sprintf', 'prtf')
ORDER = 'sprintf prtf fprtf initargv chk8087 noefgfmt xmsg grownear setenvp sbrk386'.split()


def placements(stage, rekit, image, digest, *, demo, legacy):
    opts = (['--compare-providers', stage / 'startup.exe'] if demo else
            ['--wlink-map', stage / 'startup.map', '--require-clean-map', '--require-all-members'])
    proof = report(rekit, 'omf-candidates', image, stage / 'rtsvc.lib', '--companions', '--fixup-order', *opts)
    source, = proof['inputs']
    counts = source['counts']
    require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
            and counts['modules'] == counts['compared'] == counts['placements'] == len(MEMBERS)
            and not proof['correlations']['conflicts'], 'Incomplete startup service placements')
    positions = {}
    parts = dict(zip(NAMES, source['matches'], strict=True))
    for i, (name, member, bounds) in enumerate(zip(NAMES, MEMBERS, RANGES, strict=True), 1):
        part = parts[name]
        pos, = part['placements']
        address, size, absolute = bounds
        fields = member[1][0][2]
        require((part['member']['ordinal'], part['member']['name']) == (i, name)
                and (part['segment']['name'], part['segment']['size']) == ('_TEXT', size)
                and part['literal_bytes'] == size - 4 * fields and len(pos['bindings']) == fields
                and sum(not b['relative'] for b in pos['bindings']) == absolute
                and (name == 'noefgfmt' or not pos['companions'])
                and (pos['address'] == address if demo else pos['wlink']['supported']),
                f'Wrong startup service CODE or fixups in {name}')
        positions[name] = pos

    for trial, (index, *_) in startup.TRIALS.items():
        startup.check_private(trial, positions[NAMES[index - 1]])
    heap.check_fields(positions)
    for name in ('sprintf', 'prtf'):
        formats.check_fields(name, parts[name], positions[name], positions['prtf']['offset'])
    table = 0x173d0 if demo else 0x1330
    streams.check_callbacks(positions['fprtf'], positions['noefgfmt'], positions['xmsg'],
                            0x1e8c if demo else 0x54, table)
    check_service_order(report(rekit, 'relocs', image), positions, table, demo=demo, legacy=legacy)
    if demo:
        info = proof['provider_comparison']
        require(info['equal'] and info['control_sha256'] == digest
                and (info['external_names'], info['providers']) == (47, 46)
                and [g['references'] for g in info['shared']] == [['_nmalloc_', 'malloc_']],
                'Startup service providers changed')
    else:
        info = proof['wlink_map']
        require(not info['diagnostics'] and not info['unsupported_inputs']
                and (info['public_names'], info['referenced_names'], info['supported_placements']) == (18, 47, 10),
                'Incomplete startup service map')
    return {name: pos['address'] for name, pos in positions.items()}


def verify(stage, rekit, demo, controls, runtime, digest, crt):
    check_sections(stage, rekit, stage / 'rtsvc.lib', MEMBERS)
    if controls:
        for name in OBJECTS:
            obj = name + '.obj'
            require((stage / obj).read_bytes() == (controls / obj).read_bytes(), f'Changed exact object {obj}')
    if crt:
        require(sha256(crt.read_bytes()).hexdigest() == LEGACY, 'Expected 10.0a CLIB3R')
        check_sections(stage, rekit, crt, MEMBERS, ORDINALS)
    return dict(linked=placements(stage, rekit, stage / 'startup.exe', digest, demo=False, legacy=runtime == LEGACY),
                demo=placements(stage, rekit, demo, digest, demo=True, legacy=True),
                code=5413, absolute=81, relative=57, initialized_bytes=44, initialized_fields=2)
