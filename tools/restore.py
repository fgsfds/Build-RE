"""EPB restoration context, exact probes, whole-image validation and provenance."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import build_crt
import build_epb
import build_raster
from c_restoration import registrations, bind_payload, select_section, omf_original
from link_omf import link_section
from restoration_build import DEFAULT_FLAGS, ROOT, TOOLS, compile_units, digest, write_json, load_units, assert_fresh
from verification_diagnostics import code_mismatch


def snapshot():
    paths = [p for folder in ('src', 'tools') for p in (ROOT / folder).rglob('*')
             if p.is_file() and '__pycache__' not in p.parts]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def context_lookup(details=False):
    runtime = json.loads((TOOLS / 'inputs/runtime-layout.json').read_text())
    manifest = json.loads((TOOLS / 'inputs/omf/layout.json').read_text())
    units = {}
    for row in registrations():
        for key in {row['name'], row['source']}:
            units.setdefault(key, []).append(row)
    return lambda name: context_record(name, details, units.get(name, []), runtime, manifest)


def context_record(name, details, units, runtime, manifest):
    result = {'query': name, 'targets': {}, 'units': units}
    for target, sections in runtime.items():
        matches = [dict(section, source_path='src/' + section['source'] + '.asm')
                   for section in sections if name == section['source']]
        omf_matches = []
        for member, source in build_crt.SOURCES.items():
            if name in (member, member + '.asm', 'runtime/' + member, source):
                row = build_crt.placement(manifest, target, member)
                omf_matches.append(dict(row, source_path=source, input=manifest['inputs'][row['sha256']]))
        if name in ('raster', 'build/raster', 'a.asm', build_raster.SOURCE):
            row = build_raster.placement(manifest, target)
            omf_matches.append(dict(row, source_path=build_raster.SOURCE,
                                    input=manifest['inputs'][row['sha256']]))
        for unit in result['units']:
            placement = unit['targets'].get(target, {})
            if 'omf' in placement:
                original, _ = omf_original(placement, manifest, target)
                omf_matches.append(dict(original, input=manifest['inputs'][original['sha256']]))
        if omf_matches:
            result.setdefault('omf_targets', {})[target] = omf_matches
        if not details:
            for section in matches:
                bindings = section.get('bindings', {})
                relocations = section.get('relocations', [])
                section['binding_count'] = len(bindings)
                section['relocation_count'] = len(relocations)
                section['bindings'] = dict(list(bindings.items())[:8])
                section['relocations'] = relocations[:8]
        result['targets'][target] = matches
    if not result['units'] and not result.get('omf_targets') and not any(result['targets'].values()):
        raise ValueError(f'Unknown runtime source or C unit: {name}')
    result['details'] = details
    return result


def brief_context(row):
    parts = []
    for unit in row['units']:
        parts.append(f"src/{unit['source']}.c -> {unit['name']}.obj {unit.get('flags', DEFAULT_FLAGS)}")
        for target, entry in unit['targets'].items():
            owner = entry.get('source', 'OMF')
            parts.append(f"{target} {owner} section={entry['section']} "
                         f"at={entry['address']:#x} bindings={len(entry['bindings'])}")
    for target, sections in row['targets'].items():
        for section in sections:
            parts.append(f"{target} {section['source_path']} at={section['address']:#x} "
                         f"bytes={section['size']} bindings={section.get('binding_count', len(section.get('bindings', {})))} "
                         f"LE={section.get('relocation_count', len(section.get('relocations', [])))}")
        for section in row.get('omf_targets', {}).get(target, []):
            parts.append(f"{target} {section['input']['file']} section={section['section']} "
                         f"at={section['address']:#x} bytes={section['size']}")
    return ' | '.join(parts)


def display_context(args):
    lookup = context_lookup(args.details or bool(args.rekit))
    if args.rekit:
        from runpy import run_path
        api = args.rekit.resolve(strict=True).with_name('attempt_reports.py')
        if args.rekit.name != 'rekit.py' or not api.is_file():
            raise ValueError('Use trusted matching-decomp 2.5.248 or newer scripts/rekit.py')
        report = run_path(str(api))['print_context']
        raise SystemExit(report(args.units, lookup, brief_context, ROOT / 'work/contexts'))
    rows = {key: lookup(key) for key in dict.fromkeys(args.units)}
    print(json.dumps(rows[args.units[0]] if len(args.units) == 1 else rows, indent=2))


def probe(names, build):
    registry = registrations()
    selected = {}
    for name in names:
        rows = [r for r in registry if name in (r['name'], r['source'])]
        if len(rows) != 1:
            raise ValueError(f'Probe requires exactly one registered C unit for {name}')
        selected[rows[0]['name']] = rows[0]
    if not selected:
        raise ValueError('Select at least one C unit')
    compile_units(build, list(selected), incremental=True)
    runtime = json.loads((TOOLS / 'inputs/runtime-layout.json').read_text())
    versions = json.loads((TOOLS / 'inputs/versions.json').read_text())
    manifest = json.loads((TOOLS / 'inputs/omf/layout.json').read_text())
    nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
    for row in selected.values():
        probe_unit(row, build, runtime, versions, manifest, nasm)
    print('Focused probes passed. Whole-image validate is required for acceptance.')


def probe_unit(row, build, runtime, versions, manifest, nasm):
    with TemporaryDirectory(prefix='epb-probe-') as scratch:
        for target, placement in row['targets'].items():
            module = None
            if 'omf' in placement:
                section, module = omf_original(placement, manifest, target)
                native = module.module if placement.get('data_only') else module
                code, sites = link_section(section, native, versions[target]['objects'])
                expected_code = bytes(code)
                expected_fixups = tuple((site-section['address'], *record)
                                        for site, record in sorted(sites.items()))
            else:
                section = select_section(placement, runtime[target])
                expected, = build_epb.runtime_spans(nasm, Path(scratch), versions[target]['objects'], [section])
                expected_code, expected_fixups = expected.payload, expected.fixups
            payload, fixups = bind_payload(row, placement, section, versions[target]['objects'], build, module)
            if payload != expected_code:
                raise ValueError(code_mismatch(row['name'], payload, expected_code, section['address']))
            if sorted(map(tuple, fixups)) != sorted(map(tuple, expected_fixups)):
                raise ValueError(f"{row['name']} {target}: LE relocation sites/classes/targets differ")
            print(f"{row['name']} {target}: exact probe, {len(payload)} bytes, {len(fixups)} LE sites")


def validate(build, full=False):
    build.mkdir(parents=True, exist_ok=True)
    report = build / 'validation.json'
    write_json(report, {'status': 'pending'})
    before = snapshot()
    if full:
        subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tools/tests'],
                       cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(TOOLS / 'build_epb.py'), '--c-build', str(build)],
                   cwd=ROOT, check=True)
    if snapshot() != before:
        raise ValueError('Source/tool inputs changed during validation')
    versions = json.loads((TOOLS / 'inputs/versions.json').read_text())
    outputs = {}
    for target, version in versions.items():
        path = ROOT / 'out' / target / 'GAME.EXE'
        if path.stat().st_size != version['size'] or digest(path) != version['sha256']:
            raise ValueError(f'Pinned output differs: {target}')
        outputs[target] = {'size': path.stat().st_size, 'sha256': digest(path)}
    write_json(report, {'status': 'passed', 'mode': 'full' if full else 'exact',
                       'inputs': before, 'outputs': outputs})
    print('PASS: both production executables rebuilt and verified, including LE records.')


def doctor(build):
    report = json.loads((build / 'validation.json').read_text())
    if report.get('status') != 'passed' or report['inputs'] != snapshot():
        raise ValueError('Missing, failed or stale validation')
    if load_units():
        assert_fresh(build)
    versions = json.loads((TOOLS / 'inputs/versions.json').read_text())
    for target, expected in report['outputs'].items():
        path = ROOT / 'out' / target / 'GAME.EXE'
        if (digest(path) != expected['sha256'] or path.stat().st_size != expected['size']
                or expected['sha256'] != versions[target]['sha256']):
            raise ValueError(f'Output changed: {target}')
    print('PASS: current inputs and both verified output hashes match the report.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('context')
    p.add_argument('units', nargs='+')
    p.add_argument('--rekit', type=Path, help='Use trusted matching-decomp rekit.py for a brief view and full local JSON')
    p.add_argument('--details', action='store_true', help='include all bindings and relocations')
    for command in ('probe', 'compile', 'validate', 'doctor'):
        p = commands.add_parser(command)
        if command == 'probe':
            p.add_argument('units', nargs='+')
        p.add_argument('--build', type=Path, default=ROOT / 'work/restoration-build')
        if command == 'validate':
            p.add_argument('--full', action='store_true')
            p.add_argument('--exact', action='store_true', help='default whole-image gate')
    args = parser.parse_args()
    try:
        if args.command == 'context':
            display_context(args)
        elif args.command == 'probe':
            probe(args.units, args.build.resolve())
        elif args.command == 'compile':
            compile_units(args.build, incremental=True)
        elif args.command == 'validate':
            validate(args.build.resolve(), args.full)
        else:
            doctor(args.build.resolve())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
