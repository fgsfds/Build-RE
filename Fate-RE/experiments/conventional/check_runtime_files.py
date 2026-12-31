"""Validate the file, string and heap members in both DOS/4G address spaces."""
from hashlib import sha256

from check_runtime_state import check_archive
from verify import DEMO, report, require
from startup_bindings import check_file_storage, stored_data


# Archive order, CLIB3R 10.0a ordinal, demo CODE offset, size, LE sites, OMF fields.
FILES = (
    ('printf', 172, 0x40bb4, 34, 1, 2),
    ('itoa', 365, 0x62cbf, 138, 1, 2),
    ('ltoa', 366, 0x67491, 137, 1, 2),
    ('toupper', 391, 0x62dce, 14, 0, 0),
    ('fputc', 151, 0x64c57, 164, 0, 4),
    ('ioalloc', 166, 0x64932, 119, 0, 2),
    ('flush', 146, 0x64b31, 191, 0, 3),
    ('nmalloc', 304, 0x6126d, 227, 9, 12),
    ('strnicmp', 121, 0x6751a, 87, 0, 0),
    ('seterrno', 206, 0x64689, 59, 1, 4),
    ('strlen', 116, 0x60381, 25, 0, 0),
    ('nfree', 299, 0x6170a, 94, 6, 7),
    ('stricmp', 115, 0x62d95, 57, 0, 0),
    ('chktty', 134, 0x64901, 49, 0, 1),
    ('qwrit', 329, 0x6aebe, 124, 0, 3),
    ('lseek', 323, 0x615b6, 65, 0, 1),
    ('strcpy', 111, 0x60333, 31, 0, 0),
    ('dosret', 63, 0x65711, 114, 2, 4),
    ('allocfp', 133, 0x646c4, 255, 11, 16),
    ('fclose', 137, 0x60802, 322, 1, 15),
    ('isatt', 350, 0x656f3, 30, 0, 0),
    ('iomode', 169, 0x65783, 106, 5, 6),
    ('strchr', 109, 0x6e8f8, 26, 0, 0),
    ('memcpy', 251, 0x63245, 37, 0, 0),
    ('ftell', 158, 0x64bf0, 48, 0, 1),
    ('_clse', 311, 0x64c20, 50, 0, 2),
    ('tell', 332, 0x6adb5, 17, 0, 1),
    ('unlnk', 336, 0x6af3a, 31, 0, 1),
)
CAT = (('strcat', 108, 0x60223, 55, 0, 0),)
NAMES = tuple(r[0] for r in FILES)


def placements(stage, rekit, image, digest, *, demo, cat):
    rows = CAT if cat else FILES
    archive = 'rtcat.lib' if cat else 'rtfile.lib'
    # The concatenation intrinsic has no external references.
    options = [] if cat else ['--compare-providers', stage / 'startup.exe']
    if not demo:
        options = ['--wlink-map', stage / 'startup.map', '--require-clean-map', '--require-all-members']
    proof = report(rekit, 'omf-candidates', image, stage / archive, '--segment', '_TEXT',
                   '--min-literal-bytes', '1', *options)
    source, = proof['inputs']
    counts = source['counts']
    require(proof['image_sha256'] == (DEMO if demo else digest) and not source['skipped']
            and counts['modules'] == counts['compared'] == counts['placements'] == len(rows)
            and not proof['correlations']['conflicts'] and not proof['correlations']['competing_starts'],
            f'Incomplete comparison of {archive}')
    positions = {}
    for i, (layout, part) in enumerate(zip(rows, source['matches'], strict=True), 1):
        name, _, address, size, absolute, total = layout
        pos, = part['placements']
        require((part['member']['ordinal'], part['member']['name']) == (i, name)
                and part['segment']['size'] == size and part['literal_bytes'] == size - total * 4
                and len(pos['bindings']) == total and sum(not f['relative'] for f in pos['bindings']) == absolute,
                f'Wrong {name} CODE or fixups')
        require(pos['address'] == address if demo else pos['wlink']['supported'], f'Wrong {name} address')
        positions[name] = pos

    if demo and not cat:
        info = proof['provider_comparison']
        require(info['equal'] and info['control_sha256'] == digest and not info['shared']
                and info['external_names'] == info['providers'] == 43, 'Changed runtime providers')
    if not demo:
        info = proof['wlink_map']
        expected = (1, 0, 1) if cat else (51, 43, 28)
        require(not info['diagnostics'] and not info['unsupported_inputs']
                and (info['public_names'], info['referenced_names'], info['supported_placements']) == expected,
                f'Incomplete {archive} map')
    if not cat:
        check_file_storage(stored_data(image.read_bytes()), report(rekit, 'relocs', image), positions, demo)
    return {name: pos['address'] for name, pos in positions.items()}


def verify(stage, rekit, demo, digest, crt):
    cat = (stage / 'rtcat.lib').is_file()
    rows = FILES + (CAT if cat else ())
    result = dict(code=sum(r[3] for r in rows), absolute=38, relative=51, initialized_bytes=120,
                  initialized_fields=1, linked={}, demo={})
    for extra in ([False, True] if cat else [False]):
        members = tuple((r[0], r[1], None) for r in (CAT if extra else FILES))
        archive = 'rtcat.lib' if extra else 'rtfile.lib'
        check_archive(stage, rekit, None, crt, library_name=archive, members=members, wasm=set())
        if extra:
            require(sha256((stage / 'strcat.obj').read_bytes()).hexdigest() ==
                    '23423d2cb2e7d60965d8eaa88eb80b36a37c3607a9dcd9b4b294d2dcf6566dbc',
                    'Changed 9.5b strcat object')
        for target, image in (('linked', stage / 'startup.exe'), ('demo', demo)):
            result[target].update(placements(stage, rekit, image, digest, demo=target == 'demo', cat=extra))
    return result
