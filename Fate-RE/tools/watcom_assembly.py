"""Corroborate retained assembly using pinned Watcom members and source declarations."""
import argparse
import hashlib
import json
from pathlib import Path
import re


EVIDENCE = json.loads((Path(__file__).parent / 'data/watcom-assembly-evidence.json').read_bytes())


def assembly_source(kind, member):
    """Use with verified full member images, pinned provenance and LE fields."""
    key = kind + '/' + member['name']
    witness = EVIDENCE['members'].get(key)
    if witness is None:
        return None
    path = witness['source']
    provenance = EVIDENCE['early_clib'] if kind == 'crt' else EVIDENCE
    if member['sha256'] != witness['member_sha256'] or path not in provenance['sources']:
        raise ValueError('Stale Watcom assembly evidence for ' + key)
    return path


def declarations(source):
    """Read only the public declarations used by the pinned 32-bit modules."""
    names = set()
    for line in source.splitlines():
        text = line.split(';', 1)[0].strip()
        entry = re.fullmatch(r'(?:public|xdefp)\s+(.+)', text, re.I)
        if entry:
            args = [s.strip() for s in entry.group(1).split(',')]
            if len(args) == 2 and args[0] == '"C"':
                names.add(args[1] + '_')
            else:
                names.update(args)
    return names

def recorded_segments(kind, rows, library_hash, image, archive):
    """Check the complete bound CODE, independently of any selected library slices."""
    from historical_crt import CODE_BASE, RAW_BIAS, bound_member_images

    if archive is not None:
        pairs = bound_member_images(archive.read_bytes(), library_hash, rows)
    else:
        def recorded(row):
            start = row['address'] + RAW_BIAS
            return image[start:start + row['size']] if image is not None else None

        pairs = ((row, recorded(row)) for row in rows)
    for row, code in pairs:
        witness = EVIDENCE['members'][kind + '/' + row['name']]
        assembly_source(kind, row)
        if row.get('address') == CODE_BASE and 'begtext' in witness:
            witness = witness['begtext']
        if code is not None and hashlib.sha256(code).hexdigest() != witness['linked_sha256']:
            raise ValueError(f"Historical {kind} CODE differs for {row['name']}")
        yield kind, row, code


def math_evidence(image=None, archive=None):
    from historical_vendor import PACKAGES, inventory
    rows = [r for r in inventory('math') if 'math/' + r['name'] in EVIDENCE['members']]
    yield from recorded_segments('math', rows, PACKAGES['math'][1], image, archive)


def crt_evidence(image=None, archive=None):
    """Verify both startup CODE segments and the other assembler members."""
    from historical_crt import CODE_BASE, LIB_SHA256, inventory
    rows = []
    for row in inventory():
        witness = EVIDENCE['members'].get('crt/' + row['name'])
        if witness is None:
            continue
        rows.append(row)
        if 'begtext' in witness:
            part = witness['begtext']
            rows.append(dict(row, address=CODE_BASE, code_segment=part['segment'],
                             size=part['size'], fixups=[]))

    # Verify complete objects independently of the optional build's selected
    # contributions. Only the DOS error handler has a relative call here.
    history = json.loads((Path(__file__).parent / 'data/historical-members.json').read_bytes())
    for key, witness in EVIDENCE['members'].items():
        if not key.startswith('crt/') or 'unselected' not in witness:
            continue
        name = key.split('/')[1]
        entry, = (r for r in history['members'] if r['package'] == 'crt' and r['member'] == name)
        fixes = witness['unselected'].get('fixups', [])
        if history['packages']['crt']['sha256'] != LIB_SHA256 or entry['references'] != len(fixes):
            raise ValueError('Unexpected runtime archive or fixups for ' + name)
        rows.append(dict(witness['unselected'], name=name, sha256=entry['member_sha256'],
                         address=int(entry['address'], 16), size=entry['size'], fixups=fixes))
    yield from recorded_segments('crt', rows, LIB_SHA256, image, archive)



def reproduced_members():
    """WASM 10.5 reproduced the complete historical OMF records for these members."""
    from historical_crt import LIB_SHA256
    root = Path(__file__).resolve().parents[1]
    history = json.loads((root / 'tools/data/historical-members.json').read_bytes())
    if history['packages']['crt']['sha256'] != LIB_SHA256:
        raise ValueError('Unexpected process runtime library')
    for name, proof in EVIDENCE['reproduced'].items():
        member, = (row for row in history['members']
                   if row['package'] == 'crt' and row['member'] == name)
        if ((member['ordinal'], member['member_sha256']) != (proof['ordinal'], proof['member_sha256'])
                or proof['source'] not in proof['inputs']):
            raise ValueError('Stale WASM member identity for ' + name)
        for path, expected in proof['inputs'].items():
            data = (root / path).read_bytes().replace(b'\r\n', b'\n').rstrip()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError('Changed WASM evidence input ' + path)
        if set(proof['publics']) != declarations((root / proof['source']).read_text('ascii')):
            raise ValueError('Changed WASM exports for ' + name)
        yield member, proof


def verify_reproduced_image(member, proof, image, pointers):
    """Check the complete demo range and the independent LE records without rebinding it."""
    from historical_crt import RAW_BIAS
    from le_fixups import pointer_range
    address, size = int(member['address'], 16), member['size']
    start = address + RAW_BIAS
    sites = pointer_range(pointers, address, size)
    encoded = json.dumps(sorted(sites.items()), separators=(',', ':')).encode()
    if (hashlib.sha256(image[start:start + size]).hexdigest() != proof['linked_sha256']
            or len(sites) != proof['le_sites'] or hashlib.sha256(encoded).hexdigest() != proof['sites_sha256']
            or any(address - n in pointers for n in (1, 2, 3))):
        raise ValueError('Changed linked WASM range or LE fields for ' + member['member'])
    return start, start + size


def historical_module(source, name):
    """Restore the historical MODSTART name without changing any instruction."""
    text, count = re.subn(r'^(\s*modstart\s+)\w+(?=\s*$)', r'\g<1>' + name, source, flags=re.M)
    if count != 1:
        raise ValueError('Missing or duplicate MODSTART for ' + name)
    if name == 'error386':
        # Only the external name differs. The two XREF forms and CALL must agree.
        text, count = re.subn(r'\b__set_errno_dos\b', '__set_errno_dos_', text)
        if count != 3:
            raise ValueError('Unexpected DOS error callback')
    return text


def verify_runtime_objects(wasm, sources):
    """Assemble pinned, local source texts and compare every byte of five OMF members."""
    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    import restoration_build as build

    dosbox = build.TOOLS / 'inputs/dosbox/DOSBox.exe'
    runner = build.TOOLS / 'inputs/watcom/binw/w32run.exe'
    if (build.digest(wasm) != '06c5bb2488d3b5f936d01c1006712ba618c8c802e1cecb8372db16d5e75adad8'
            or build.digest(runner) != build.RUNNER_HASH or build.digest(dosbox) != build.DOSBOX_HASH):
        raise ValueError('Unexpected Watcom assembler, runner or DOSBox')

    # The narrowing helper is byte-identical in the 10.0a and 10.5 archives.
    # Use it as a control without counting its CODE twice in the inventory.
    members = {key.split('/')[1]: EVIDENCE['members'][key] for key in
               ('clib105/fdfs386', 'crt/fsfd386', 'crt/fsi386', 'crt/ifs386', 'crt/error386')}
    work = build.ROOT / 'work'
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work, prefix='wasm-') as folder:
        stage = Path(folder)
        (stage / 'wasm.exe').write_bytes(wasm.read_bytes())
        (stage / 'w32run.exe').write_bytes(runner.read_bytes())
        for header in ('mdef.inc', 'struct.inc'):
            (stage / header).write_text(sources['bld/watcom/h/' + header] + '\n', encoding='ascii')
        units = []
        for name, member in members.items():
            source = historical_module(sources[member['source']], name)
            (stage / (name + '.asm')).write_text(source + '\n', encoding='ascii')
            command = f'wasm -zq -3 -ms -fpc -fo={name}.obj {name}.asm > {name}.log'
            units.append(SimpleNamespace(name=name, command=command))
        build.run_compiler_batch(stage, units, dosbox)
        for name, member in members.items():
            if build.digest(stage / (name + '.obj')) != member['member_sha256']:
                raise ValueError('WASM object differs for ' + name)


def verify_sources(root, math=None, *, early_clib=None, crt=None, wasm=None):
    """Optional offline source cross-check. No external tree is needed for the build."""
    from historical_vendor import bundled_members

    sources, early = {}, {}
    if wasm and not early_clib:
        raise ValueError('Use --early-clib with --wasm for assembly sources')
    if crt and not early_clib:
        raise ValueError('Use --early-clib with --crt to check the earlier declarations')
    for directory, evidence, texts in ((root, EVIDENCE, sources), (early_clib, EVIDENCE['early_clib'], early)):
        if directory is None:
            continue
        for path, expected in evidence['sources'].items():
            raw = (directory / path).read_bytes().replace(b'\r\n', b'\n').rstrip()
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError('Watcom source hash differs for ' + path)
            texts[path] = raw.decode('ascii')

    graphics = sources['bld/graphlib/fix/master.mif']
    if '/fsmath.obj' not in graphics or '-m=_GR* -s=stb.tmp' not in graphics:
        raise ValueError('Missing GRAPH.LIB symbol prefix rule')
    emulator = sources['bld/fpuemu/386/asm/emu387.asm']
    if ('emu387.obj: emu387.asm' not in sources['bld/fpuemu/386/master.mif']
            or not re.search(r'^\s*include\s+386fpemu\.inc\b', emulator, re.I | re.M)):
        raise ValueError('Missing emulator assembly rule')

    verified = {}
    runtime = crt_evidence(archive=crt) if early_clib else ()
    for kind, member, _ in (*bundled_members(), *math_evidence(archive=math), *runtime):
        path = assembly_source(kind, member)
        if path is None:
            continue
        names = declarations(early[path] if kind == 'crt' else sources[path])
        if path == 'bld/graphlib/386asm/fsmath.asm':
            names = {'_GR' + item for item in names}
        key = kind + '/' + member['name']
        # The early startup module also declares DATA symbols (e.g. TIB
        # and TIE) outside the two measured CODE segments.
        expected = {name for segment, _, name in member['publics']
                    if kind != 'crt' or segment == member.get('code_segment', 1)}
        if not expected or not expected <= names:
            raise ValueError(f'{key} missing assembly declarations: {sorted(expected - names)}')
        verified[key] = verified.get(key, 0) + len(expected)
    required = {k for k in EVIDENCE['members'] if early_clib or not k.startswith('crt/')}
    if early_clib:
        for member, proof in reproduced_members():
            if 'declarations' in proof:
                path = proof['declarations']
                if not set(proof['publics']) <= declarations(early[path]):
                    raise ValueError('Missing earlier public declarations for ' + member['member'])
                key = 'crt/' + member['member']
                verified[key] = len(proof['publics'])
                required.add(key)
    if set(verified) != required:
        raise ValueError('Watcom assembly evidence missing from the verified archives')
    if wasm:
        verify_runtime_objects(wasm, early)
    return verified


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Open Watcom source at ' + EVIDENCE['revision'])
    parser.add_argument('--math', type=Path, help='Reverify full bound segments from Watcom 10.0a MATH387R.LIB')
    parser.add_argument('--early-clib', type=Path, help='Open Watcom source at ' + EVIDENCE['early_clib']['revision'])
    parser.add_argument('--crt', type=Path, help='Reverify bound segments from Watcom 10.0a DOS CLIB3R.LIB')
    parser.add_argument('--wasm', type=Path, help='Reassemble five runtime objects using 10.5 BINW/WASM.EXE')
    args = parser.parse_args()
    result = verify_sources(args.source, args.math, early_clib=args.early_clib, crt=args.crt, wasm=args.wasm)
    if args.wasm:
        print('Reproduced five complete runtime OMF members.')
    print(f'Verified {sum(result.values())} public names across {len(result)} assembly members.')
