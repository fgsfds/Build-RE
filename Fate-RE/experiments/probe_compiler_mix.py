"""Try complete 10.0a and 9.5b modules together in the existing exact builder."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile, copytree
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import build_watcom100a as w100
import build_watcom95 as w95
from compare_exe import TARGET_SHA256
from component_inventory import CODE, CODE_END, historical_ranges, inventory, number
from mark_watcom_aux import instrument
from match_objects import read_object
from omf_identity import content_digest
from restoration_build import (dependencies, digest, load_units, run_compiler_batch,
                               staged_sources, tool_identity, write_json)
from validation_workflow import validation_inputs


# These five complete units replace fragmented functions without losing
# a single instruction or table byte that 10.5 already generates from C.
WHOLE = ('pan100.obj', 'inp100.obj', 'mode100.obj', 'ov100.obj', 'frame100.obj')


def check_inputs(build):
    receipt = json.loads((build / 'validation.json').read_bytes())
    if (receipt.get('status') != 'passed' or receipt.get('mode') != 'full'
            or not receipt.get('reference_compared') or not receipt.get('whole_image_verified')
            or receipt.get('executable_sha256') != TARGET_SHA256
            or receipt.get('validation_inputs') != validation_inputs()):
        raise ValueError('Run full validation against the reference with both optional compilers')
    hashes = receipt['artifact_hashes']
    if (any(hashes.get(name) != TARGET_SHA256 for name in
            ('FATE.EXE', 'wat100a/FATE.EXE', 'wat95/FATE.EXE'))
            or any(digest(build / name) != pin for name, pin in hashes.items())):
        raise ValueError('Missing or changed build artifacts')
    markers = build / 'markers.json'
    if json.loads(markers.read_bytes())['totals']['unknown_bytes']:
        raise ValueError('Unmeasured bytes in the bundled marker report')
    base = inventory(build, markers)
    if base['selected_library_code'] or base['temporary_object_bytes']:
        raise ValueError('Expected source-built CODE')
    return base['spans']


def compare_sources(spans, modules):
    """Compare every byte, including switch tables and retained inline helpers."""
    kinds = {}
    for row in spans:
        if row['region'] == 'CODE':
            start = number(row['raw_offset'])
            kinds.update(dict.fromkeys(range(start, start + row['bytes']), row['implementation']))
    if len(kinds) != CODE_END - CODE:
        raise ValueError('Incomplete bundled coverage')
    gains = Counter()
    for module in modules:
        for start, size, new in historical_ranges(module):
            for pos in range(start, start + size):
                old = kinds.pop(pos, None)
                if old is None:
                    raise ValueError(f'Missing or overlapping replacement at {pos:#x}')
                if old == new:
                    continue
                if old not in ('inline assembly', 'standalone assembly') or new != 'compiler instructions':
                    raise ValueError(f'{module.name} would change {old} at {pos:#x} to {new}')
                gains[old] += 1
    return gains


def engine_candidates(build, spans):
    """Select whole CODE objects without a placement list or partial owners."""
    totals = Counter()
    outside = set()
    for row in spans:
        name = row.get('object')
        if row['region'] != 'CODE' or not name:
            continue
        if row['component'] in ('Build engine', 'Build cache', 'Build multiplayer'):
            totals[name] += row['bytes']
        else:
            outside.add(name)
    return {name: size for name, size in sorted(totals.items())
            if name not in outside and size == len(read_object((build / name).read_bytes())[0][1]['data'])}


def compile_engine(stage, units, sources, dosbox, kit, *, marked=False):
    stage.mkdir()
    if kit is None:
        compiler = ROOT / 'tools/inputs/watcom/binw'
        tool_identity(compiler, dosbox, '105')
        for name in ('wcc386.exe', 'w32run.exe'):
            copyfile(compiler / name, stage / name)
    else:
        w100.stage_compiler(kit, stage)
    for name, path in sources.items():
        if marked:
            text, _ = instrument(path.read_text(encoding='latin-1'))
            (stage / name).write_text(text, encoding='latin-1')
        else:
            copyfile(path, stage / name)
    run_compiler_batch(stage, units, dosbox)


def engine_link(build, spans, alternatives, kit):
    """Compile a whole-object subset under 10.0a, preserving compiler ownership."""
    sizes = engine_candidates(build, spans)
    if not sizes:
        raise ValueError('No complete Build objects to compare')
    replaced = {n for module in alternatives for n in module.replaces}
    if sizes.keys() & replaced:
        raise ValueError('Engine objects overlap the selected whole-function replacements')
    all_units = load_units()
    by_name = {u.name + '.obj': u for u in all_units}
    units = [by_name[n] for n in sizes]
    # Some groups include sources also compiled as standalone controls.
    aliases = staged_sources(all_units)
    needed = set()
    for unit in units:
        needed.update(dependencies(aliases[unit.filename], aliases))
    sources = {k: p for k, p in aliases.items() if p.relative_to(ROOT).as_posix() in needed}
    dosbox = ROOT / 'tools/inputs/dosbox/DOSBox.exe'
    with TemporaryDirectory(prefix='engmix-', dir=build.parent) as tmp:
        root = Path(tmp)
        stage = root / 'ordinary'
        newer, older = root / 'marks105', root / 'marks100'
        compile_engine(newer, units, sources, dosbox, None, marked=True)
        compile_engine(older, units, sources, dosbox, kit, marked=True)
        compile_engine(stage, units, sources, dosbox, kit)
        matched = {}
        for name, size in sizes.items():
            obj = (stage / name).read_bytes()
            if content_digest(obj) != content_digest((build / name).read_bytes()):
                raise ValueError(f'Changed ordinary OMF output for {name}')
            if content_digest((older / name).read_bytes()) != content_digest((newer / name).read_bytes()):
                raise ValueError(f'Changed inline markers for {name}')
            matched[name] = dict(code_bytes=size, object_sha256=sha256(obj).hexdigest())
        # Build from verified source objects, never from the reference image.
        for path in build.glob('*.obj'):
            if path.name not in matched:
                copyfile(path, stage / path.name)
        copytree(build / 'asm', stage / 'asm')
        image = w100.link(stage, alternatives)
        return image, dict(objects=matched, code_bytes=sum(sizes.values()))


def probe(build, engine_kit=None):
    spans = check_inputs(build)
    available = {m.name: m for m in w100.inventory_modules(build)}
    selected = [available[name] for name in WHOLE]
    if len(selected) != len(WHOLE) or any(len(m.replaces) < 2 for m in selected):
        raise ValueError('Revisit the fragmented unit selection')
    runtime = w95.inventory_modules(build)
    gains = compare_sources(spans, [*selected, *runtime])
    if gains != {'inline assembly': 28, 'standalone assembly': 8}:
        raise ValueError(f'Review changed compiler gains {gains}')

    historic = build / 'wat100a'
    report = json.loads((historic / 'report.json').read_bytes())
    objects = {m: (historic / m.name).read_bytes() for m in selected}
    alternatives = {m: m.bind(blob) for m, blob in objects.items()}
    rows = {m.name: report['modules'][m.name] for m in selected}
    replacements, details = w95.inspect_objects(build / 'wat95')
    if set(replacements) != set(runtime) or rows.keys() & details.keys():
        raise ValueError('Unexpected or competing module selection')
    alternatives.update(replacements)
    rows.update(details)
    engine = None
    if engine_kit is not None:
        image, engine = engine_link(build, spans, alternatives, engine_kit)
    else:
        image = w100.link(build, alternatives)
    w100.verify(image, alternatives, rows)
    if image != (build / 'FATE.EXE').read_bytes():
        raise ValueError('Mixed image differs from the verified bundled executable')
    for module, blob in objects.items():
        module.check_fixture(blob, image)
    fixtures = w95.run_fixtures(image, build / 'wat95')
    if fixtures != json.loads((build / 'wat95/report.json').read_bytes())['fixtures']:
        raise ValueError('Changed runtime fixture results')
    return image, dict(sha256=sha256(image).hexdigest(), bytes=len(image), modules=rows,
                       replaced_100a_ranges=sum(len(m.prior) for m in selected),
                       replaced_95b_ranges=sum(len(m.prior) for m in runtime),
                       recovered_from=gains, engine=engine)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path, help='Full build with both optional kits and markers')
    parser.add_argument('--out', type=Path, help='New separate directory directly under work/')
    parser.add_argument('--engine-kit', type=Path,
                        help='Recompile whole Build engine, cache and multiplayer units with DOS Watcom 10.0a')
    args = parser.parse_args()
    build = args.build.resolve()
    work = (ROOT / 'work').resolve()
    if sys.flags.optimize or build.parent != work or not build.is_dir():
        parser.error('Use a named work/ build and enable Python assertions')
    out = args.out.resolve() if args.out else None
    if out and (out.parent != work or out.exists()):
        parser.error('Choose a new output directory directly under work/')
    image, result = probe(build, args.engine_kit)
    if result['engine']:
        engine = result['engine']
        print(f"Engine: {len(engine['objects'])} more 10.0a objects, {engine['code_bytes']} CODE bytes")
    if out:
        out.mkdir()
        (out / 'FATE.EXE').write_bytes(image)
        write_json(out / 'report.json', result)
    print(f"PASS: {len(result['modules'])} complete replacements for "
          f"{result['replaced_100a_ranges'] + result['replaced_95b_ranges']} prior ranges, "
          f"{len(image)} bytes, {result['sha256']}")


if __name__ == '__main__':
    main()
