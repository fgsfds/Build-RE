"""Use the optional DOS Watcom 9.5b kit for complete CRT and GRAPH modules."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from build_watcom100a import Module, header_digests, link, needs_review, verify
from compare_exe import TARGET_SHA256
from mark_watcom_aux import instrument
from restoration_build import ROOT, TOOLS, Unit, digest, run_compiler_batch, write_json

# Same compiler and extender as Lot7P-RE's legacy C build. No library inputs.
PINS = json.loads((TOOLS / 'data/watcom95-compiler.json').read_bytes())
FLAGS = '/4r /ms /r /s /or /fpc /zl /zld /bt=dos'
# Raw members 108, 128 and 337 in Watcom 10.0a DOS CLIB3R.LIB. GRAPH.LIB member 107
# supplies the fourth control. Only the conventional link reads those archives.
OBJECTS = {
    'cat95.obj': '23423d2cb2e7d60965d8eaa88eb80b36a37c3607a9dcd9b4b294d2dcf6566dbc',
    'strs95.obj': 'e4c63e02990db2b478357f138c3977031c3bd13bfd69eff35806b296622e03f7',
    'rtwrite.obj': 'e4cc8303ae697f7d06f0651a7fcac12dbe213dcbb56b5e417f355c45712ac846',
    'txtscrl.obj': '6273da8d6e840e4ccc6c8bee6effba693cd842a04efef7fb876de8ed524f25f3',
}
MODULES = (
    Module(Unit('runtime/strcat95', 'cat95', FLAGS + ' /nm=strcat'),
           'strcat_', 55, 0, (), 'check_runtime_strings'),
    Module(Unit('runtime/strstr', 'strs95', FLAGS + ' /nm=strstr /dFATE_WATCOM95'),
           'strstr_', 194, 0, (), 'check_string_search'),
    Module(Unit('runtime/write_descriptor', 'rtwrite', FLAGS + ' /nm=write /dFATE_WATCOM95'),
           'write_', 465, 0, (), 'check_dos_write',
           ('__IOMode_', '__set_errno_', '__set_errno_dos_', 'stackavail_', '__STKOVERFLOW_'),
           marker_name='rtwrite', headers=('dosmode.h',), target_frame=True,
           inline_ranges=((75, 83), (129, 135), (217, 219), (275, 281), (365, 371), (415, 421))),
    Module(Unit('runtime/txtscrl', 'txtscrl',
                '/3r /s /ors /ms /r /bt=dos /fpc /zp1 /zl /zld /nt=graph_text /nm=scrollwr /dFATE_WATCOM95'),
           '_ScrollWindow_', 986, 0,
           ('__GrMode', '__Tx_Row_Max', '__Tx_Row_Min', '__Tx_Col_Max', '__Tx_Col_Min',
            '__ConfigBuffer', '__ErrorStatus', '__Screen', '__MonoOff', '__MonoSeg',
            '__CgaOff', '__CgaSeg', '__BiosOff', '__BiosSeg', '__CurrActivePage'),
           'check_scroll_window',
           ('_TxtClear_', '_GrClear_', '_RowLen_', '_GetStackLow_', '_setplotaction_',
            '_StartDevice_', '_ResetDevice_'), marker_name='txtscrl', target_frame=True, private_entries=True,
           inline_ranges=((534, 536),), following=((455, 'GrShift_'), (760, 'TxtShift_'))),
)


def artifacts():
    return ['wat95/FATE.EXE', 'wat95/report.json',
            *('wat95/' + prefix + m.name for m in MODULES for prefix in ('', 'mark/'))]


def source(module):
    return ROOT / 'src' / (module.unit.source + '.c')


def compile_pair(kit, stage, marked):
    for name, expected in PINS.items():
        dest = stage / Path(name).name
        shutil.copyfile(kit / name, dest)
        if digest(dest) != expected:
            raise ValueError('Wrong DOS Watcom 9.5b dependency: ' + name)
    for m in MODULES:
        text = source(m).read_text(encoding='ascii')
        if needs_review(text, m.headers):
            raise ValueError('Review runtime dependencies or assembly: ' + m.name)
        header_digests(m, source(m), stage)
        if marked:
            text, _ = instrument(text)
        (stage / m.unit.filename).write_text(text, encoding='ascii')
    run_compiler_batch(stage, [m.unit for m in MODULES], TOOLS / 'inputs/dosbox/DOSBox.exe')
    for m in MODULES:
        log = (stage / (m.unit.name + '.log')).read_text(encoding='ascii')
        if 'Version 9.5b' not in log or ', 0 warnings, 0 errors' not in log or 'Error!' in log:
            raise ValueError(f'Compiler diagnostics for {m.name}: {log[-512:]}')


def bind_pair(module, ordinary, marker):
    """Verify all CODE, including the target-framed calls and marker boundaries."""
    from compare_watcom_markers import compare
    from verify_c_leaf import parsed_leaf_object
    if module.marker:
        spans = []
        for start, end, name in module.regions:
            size, count, ranges, _, uses = compare(ordinary, marker, name)
            if (size != end - start or count != sum(b - a for a, b in ranges)
                    or uses != len(ranges) or any(not 0 <= a < b <= size for a, b in ranges)):
                raise ValueError('Changed 9.5b inline instructions in ' + name)
            spans.extend((start + a, start + b) for a, b in ranges)
        if tuple(spans) != module.inline_ranges:
            raise ValueError('Changed 9.5b inline instructions in ' + module.name)
    elif ordinary != marker or module.inline_ranges:
        raise ValueError('Unexpected inline instructions in ' + module.name)
    segments, publics, externals, flat, _ = parsed_leaf_object(ordinary)
    entries = tuple((1, lo, name) for lo, _, name in module.regions)
    targets = (*module.data, *module.calls, *(name for _, name in module.following))
    segment = 'graph_text' if module.name == 'txtscrl.obj' else '_TEXT'
    if (publics != entries or flat or len(segments) < 2 or not segments[1]
            or segments[1]['name'] != segment or (not module.following and externals != (None, *targets))
            or any(s['data'] for s in segments[2:])
            or len(externals) != len(targets) + 1 or set(externals) != {None, *targets}):
        raise ValueError('Different 9.5b runtime object layout in ' + module.name)

    result = module.bind(ordinary)
    expected = {'rtwrite.obj': (0, 0, 8), 'txtscrl.obj': (44, 0, 10)}
    if tuple(map(len, result[1:])) != expected.get(module.name, (0, 0, 0)):
        raise ValueError('Different 9.5b runtime bindings in ' + module.name)
    if sha256(ordinary).hexdigest() != OBJECTS[module.name]:
        raise ValueError('Different 10.0a library member content in ' + module.name)
    return result


def inspect_objects(out):
    alternatives, rows = {}, {}
    for m in MODULES:
        obj, marker = out / m.name, out / 'mark' / m.name
        alternatives[m] = bind_pair(m, obj.read_bytes(), marker.read_bytes())
        rows[m.name] = dict(source=source(m).relative_to(ROOT).as_posix(), source_sha256=digest(source(m)),
                            command=m.unit.command, object_sha256=digest(obj), marker_sha256=digest(marker),
                            headers=header_digests(m, source(m)),
                            inline_offsets=[list(pair) for pair in m.inline_ranges],
                            inline_bytes=sum(b - a for a, b in m.inline_ranges))
    return alternatives, rows


def run_fixtures(image, out):
    import check_dos_write
    import check_write_buffer_size
    import check_scroll_window
    import check_graphics_move_rows
    import check_text_rows
    import check_runtime_strings
    import check_string_search
    from check_start_hook import image as load_image
    memory = load_image(image)
    calls = check_runtime_strings.verify(memory)
    for case in check_string_search.CASES:
        check_string_search.check(memory, *case)
    writer = (out / 'rtwrite.obj').read_bytes()
    scroll, = (m for m in MODULES if m.name == 'txtscrl.obj')
    blob = (out / scroll.name).read_bytes()
    if sha256(blob).hexdigest() != OBJECTS[scroll.name]:
        raise ValueError('Unexpected 9.5b scroll fixture input')

    def relocated(address):
        return scroll.bind(blob, base=address)[0]

    return dict(scroll_cases=check_scroll_window.check(image, relocated(check_scroll_window.CANDIDATE)),
                graphics_rows=check_graphics_move_rows.check(image, relocated(check_graphics_move_rows.BASE)),
                text_rows=check_text_rows.check(image, relocated(check_text_rows.BASE)),
                runtime_calls=calls, search_cases=len(check_string_search.CASES),
                writes=check_dos_write.check(image, writer, check_dos_write.WRITE95),
                buffer_cases=check_write_buffer_size.check(image, writer, check_dos_write.WRITE95))


def rebuild(build, kit, fixtures):
    from verify_ci_build import verify_inputs
    verify_inputs()
    out = build / 'wat95'
    (out / 'mark').mkdir(exist_ok=True, parents=True)
    write_json(out / 'report.json', dict(status='pending'))
    for marked in (False, True):
        # Identical DOS filenames also keep THEADR comparable.
        with TemporaryDirectory(prefix='w95-', dir=ROOT / 'work') as tmp:
            stage = Path(tmp)
            compile_pair(kit, stage, marked)
            for m in MODULES:
                shutil.copyfile(stage / m.name, (out / 'mark' if marked else out) / m.name)
    alternatives, rows = inspect_objects(out)
    image = link(build, alternatives)
    verify(image, alternatives, rows)
    checks = run_fixtures(image, out) if fixtures else {}
    (out / 'FATE.EXE').write_bytes(image)
    write_json(out / 'report.json', dict(status='passed', executable_sha256=TARGET_SHA256,
                                         compiler=PINS, modules=rows, fixtures=checks))
    print(f'PASS: {len(MODULES)} complete 9.5b modules, {len(image)} exact bytes, SHA-256 {TARGET_SHA256}')


def inventory_modules(build):
    """Recheck all OMF pairs and reject unsealed or stale optional outputs."""
    from validation_workflow import validation_inputs
    receipt = json.loads((build / 'validation.json').read_bytes())
    hashes = receipt.get('artifact_hashes', {})
    if (receipt.get('status') != 'passed' or receipt.get('mode') != 'full'
            or not receipt.get('whole_image_verified') or receipt.get('executable_sha256') != TARGET_SHA256
            or any(name not in hashes or not (build / name).is_file()
                   or digest(build / name) != hashes[name] for name in artifacts())
            or receipt.get('validation_inputs') != validation_inputs()):
        raise ValueError('Run full --watcom95 validation before reporting coverage')
    out = build / 'wat95'
    report = json.loads((out / 'report.json').read_bytes())
    alternatives, rows = inspect_objects(out)
    image = (out / 'FATE.EXE').read_bytes()
    verify(image, alternatives, rows)
    if (report.get('status') != 'passed' or report.get('compiler') != PINS
            or report.get('executable_sha256') != TARGET_SHA256
            or report.get('modules') != rows or report.get('fixtures') != run_fixtures(image, out)):
        raise ValueError('Stale 9.5b runtime report')
    return MODULES


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('kit', type=Path)
    parser.add_argument('--fixtures', action='store_true')
    args = parser.parse_args()
    build = args.build.resolve()
    if sys.flags.optimize or build.parent != ROOT / 'work' or not build.is_dir():
        parser.error('Use a named work/ build and enable Python assertions')
    rebuild(build, args.kit.resolve(), args.fixtures)
