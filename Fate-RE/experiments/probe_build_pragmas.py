"""Compare a pinned early Build pragma header with Fate's helper ledger and room renderer."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from probe_compiler_mix import ROOT, compile_engine

import build_inline_evidence as evidence
from check_drawrooms_scan import check_object
from compare_exe import TARGET_SHA256
from compare_watcom_markers import compare as compare_markers
from mark_watcom_aux import instrument
from restoration_build import Unit, load_units, staged_sources
from verify_c_leaf import LEAVES, parsed_leaf_object


# Git c5e398ba in missingno7/lameduke_recon, src/engine/PRAGMAS.H.
# Accept either Git checkout line ending. No external source is a build input.
HEADER_LF = '4aad176380ed2d9f58bfcd019814f2cb3aa01c2110a8b01300bb39ef7dc3d4b8'
SCALES = ('mulscale8', 'mulscale16', 'mulscale24')


def declarations(header, helpers):
    text = header.replace(b'\r\n', b'\n')
    if evidence.digest(text) != HEADER_LF:
        raise ValueError('Expected the pinned LameDuke PRAGMAS.H')
    result = {}
    for match in re.finditer(r'^#pragma aux (\w+) = *\\\n.*?(?=\n\s*\n|\Z)',
                             text.decode('ascii'), re.M | re.S):
        # Keep the original C name while compiling the witness.
        name = match[1]
        key = name.replace('doublemulscale', 'dmulscale')
        if key in helpers:
            if key in result:
                raise ValueError(f'Ambiguous helper {key}')
            result[key] = (name, match[0].strip().rstrip('\\'))
    if len(result) != 75:
        raise ValueError('Review changed helper selection')
    return result


def witness(entries):
    """Compile one call per public so markers exclude caller setup and returns."""
    bodies = []
    for key, (name, pragma) in entries.items():
        parm = re.search(r'parm ((?:\[\w+\])+)', pragma)
        if not parm and key not in ('limitrate', 'setupmouse'):
            raise ValueError(f'Check parameters of {name}')
        args = [f'a{i}' for i in range(parm[1].count('[') if parm else 0)]
        params = ', '.join('long ' + arg for arg in args) or 'void'
        kind = 'void'
        if key.startswith(('scale', 'mulscale', 'dmulscale', 'divscale', 'klabs', 'ksgn', 'setupmouse')):
            kind = 'long'
        elif key in ('readpixel', 'kinp'):
            kind = 'unsigned char'
        call = ('' if kind == 'void' else 'return ') + name + '(' + ', '.join(args) + ')'
        bodies.append(f'extern {kind} {name}({params});\n{pragma};\n'
                      f'{kind} witness_{name}({params}) {{ {call}; }}\n')
    source = '\n'.join(bodies)
    marked, count = instrument(source)
    if count != len(bodies):
        raise ValueError('Incomplete helper instrumentation')
    return source, marked


def compile_probes(folder, entries, kit):
    aliases = staged_sources(load_units())
    sources = {'buildmsg.h': aliases['buildmsg.h']}
    units = []

    def add(name, text):
        unit = Unit('probe/' + name, name, '/4r /s /or /bt=dos')
        path = folder / unit.filename
        path.write_text(text, encoding='ascii')
        sources[unit.filename] = path
        units.append(unit)

    normal, marked = witness(entries)
    add('ldwit', normal)
    add('ldmark', marked)
    original = aliases['rooms.c'].read_text(encoding='ascii')
    for mask in range(8):
        text = original
        for bit, name in enumerate(SCALES):
            if mask & (1 << bit):
                text, count = re.subn(r'^#pragma aux ' + name + r' = .*?;',
                                      lambda _: entries[name][1] + ';', text, flags=re.M | re.S)
                if count != 1:
                    raise ValueError(f'Check room renderer declaration of {name}')
        add(f'r{mask}', text)
        add(f'm{mask}', instrument(text)[0])
    stage = folder / 'compile'
    compile_engine(stage, units, sources, ROOT / 'tools/inputs/dosbox/DOSBox.exe', kit)
    return {u.name: (stage / (u.name + '.obj')).read_bytes() for u in units}


def compare(objects, entries, sites, image):
    # The original declaration set is the control. Check unbound bytes,
    # publics, ordered fixups and marked output for every combination.
    check_object(objects['r0'])
    for prefix in ('r', 'm'):
        control = parsed_leaf_object(objects[prefix + '0'])
        for mask in range(1, 8):
            if parsed_leaf_object(objects[prefix + str(mask)]) != control:
                raise ValueError(f'Changed room renderer in {prefix}{mask}')
    start, size = LEAVES['drawrooms_']
    length, inline, spans, widened, uses = compare_markers(objects['r0'], objects['m0'], 'drawrooms_')
    expected = {(lo - start, hi - start) for lo, hi, key, owner in sites
                if owner == 'drawrooms' and key in SCALES}
    if ((length, inline, uses) != (size, 80, 14) or widened
            or len(expected) != 9 or not expected.issubset(spans)):
        raise ValueError('Check marked scale expansions in the room renderer')
    names = tuple(name for name, _ in entries.values())
    compiled = evidence.compiled_helpers(objects['ldwit'], objects['ldmark'], names)
    different = set()
    observed = set()
    matches = []
    for lo, hi, key, owner in sites:
        if key not in entries:
            continue
        observed.add(key)
        if compiled[entries[key][0]] == image[lo:hi]:
            matches.append((lo, hi, key, owner))
        else:
            different.add(key)
    if observed != set(entries) or any(key in different for _, _, key, _ in matches):
        raise ValueError('Incomplete or inconsistent helper evidence')
    return dict(compared=len(entries), matched=len(entries) - len(different), sites=len(matches),
                bytes=sum(end - start for start, end, _, _ in matches),
                routines=len({owner for _, _, _, owner in matches}),
                different=sorted(different), room_combinations=8,
                matched_sites=dict(sorted(Counter(key for _, _, key, _ in matches).items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('header', type=Path)
    parser.add_argument('image', type=Path, help='Exact demo executable for comparison')
    parser.add_argument('--watcom100a', type=Path, help='Also repeat the probe with the pinned 10.0a kit')
    args = parser.parse_args()
    if sys.flags.optimize:
        parser.error('Enable Python assertions')
    image = args.image.read_bytes()
    if evidence.digest(image) != TARGET_SHA256:
        parser.error('Expected the exact demo image')
    ledger = json.loads(evidence.LEDGER.read_bytes())
    entries = declarations(args.header.read_bytes(), ledger['helpers'])
    members = json.loads((ROOT / 'tools/data/historical-members.json').read_bytes())
    sites = evidence.ranges(image, members, ledger)
    work = ROOT / 'work'
    work.mkdir(exist_ok=True)
    results = {}
    kits = {'10.5': None}
    if args.watcom100a:
        kits['10.0a'] = args.watcom100a.resolve()
    for label, kit in kits.items():
        with TemporaryDirectory(dir=work, prefix='pragmas-') as tmp:
            objects = compile_probes(Path(tmp), entries, kit)
            results[label] = compare(objects, entries, sites, image)
    print(json.dumps(results, indent=2))
    if any(row != results['10.5'] for row in results.values()):
        raise ValueError('The two compiler profiles disagree')


if __name__ == '__main__':
    main()
