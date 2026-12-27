"""Compare a WMAKE stage with the validated EPB build, including WLIB order."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object
import restoration_build as rb


def fields(data):
    sections, publics = read_object(data)
    return (sections, publics, read_object(data, include_locals=True)[1],
            read_externals(data), read_fixups(data))


def verify(stage, controls, rekit):
    if stage.resolve() == controls.resolve():
        raise ValueError('Use separate native and validated build directories')
    rows = [r for r in json.loads(rb.MANIFEST.read_bytes())
            if r['name'].startswith(('gf1', 'gus')) or r['name'] in ('digital', 'digpos', 'os')]
    lib = stage / 'gf1.lib'
    command = [sys.executable, rekit, 'omf-layouts', lib, '--segment', '_TEXT']
    archive, = json.loads(subprocess.check_output(command))['inputs']
    modules = archive['modules']
    order = [PureWindowsPath(m['member']['name']).stem.lower() for m in modules]
    for target in ('retail-1.0', 'update'):
        ordered = sorted(rows, key=lambda r: r['targets'][target]['address'])
        if not order or order != [r['name'] for r in ordered]:
            raise ValueError(f'GF1 member order or membership differs for {target}')

    payload = lib.read_bytes()
    for name, module in zip(order, modules, strict=True):
        member = module['member']
        start = member['offset']
        data = payload[start:start + member['size']]
        if sha256(data).hexdigest() != module['sha256']:
            raise ValueError(f'Archive changed while reading {name}')
        if fields(data) != fields((stage / (name + '.obj')).read_bytes()):
            raise ValueError(f'WLIB changed {name}')

    total = 0
    for name in ['cache1d', 'mmulti', *order]:
        obj = name + '.obj'
        actual = fields((stage / obj).read_bytes())
        if actual != fields((controls / obj).read_bytes()):
            raise ValueError(f'Native sections, symbols or fixups differ for {obj}')
        total += sum(len(s['data']) for s in actual[0][1:] if s['cls'] == 'CODE')
    print(f'PASS: {len(order)} ordered members, cache1d.obj and mmulti.obj, {total} CODE bytes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('--controls', type=Path, default=ROOT / 'work/restoration-build')
    parser.add_argument('--rekit', type=Path, required=True, help='matching-decomp scripts/rekit.py')
    args = parser.parse_args()
    verify(args.stage, args.controls, args.rekit)
