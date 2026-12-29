"""Build every registered assembly source once; strict verification remains separate."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import re
from verify_assembly_suite import ROUTINES, NON_ROUTINE_UNITS


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_dependencies(path, root, seen=None):
    seen = {} if seen is None else seen
    relative = path.relative_to(root).as_posix()
    if relative in seen:
        return seen
    seen[relative] = digest(path)
    for directive, operand in re.findall(
            r'^\s*(%include|incbin)\s+([^\r\n;]+)', path.read_text(encoding='ascii'), re.M | re.I):
        match = re.fullmatch(r'["\']([^"\']+)["\']\s*', operand)
        if match is None:
            raise ValueError('Cannot cache computed assembly dependency: '+str(path))
        included = root / match[1]
        if directive.lower() == '%include':
            source_dependencies(included, root, seen)
        else:
            seen[included.relative_to(root).as_posix()] = digest(included)
    return seen


def build(nasm, destination, incremental=False):
    root = Path(__file__).resolve().parents[1]
    nasm = nasm.resolve(strict=True)
    destination.mkdir(parents=True, exist_ok=True)
    report_path = destination/'assembly-build.json'
    previous = json.loads(report_path.read_text(encoding='utf-8')) if incremental and report_path.exists() else {}
    old_units = {row['binary']: row for row in previous.get('units', [])}
    tool_hash = digest(nasm)
    driver_hash = digest(Path(__file__))
    units = {}
    for _, source, binary, *_ in ROUTINES+NON_ROUTINE_UNITS:
        if binary in units and units[binary] != source:
            raise ValueError('Conflicting assembly output: '+binary)
        units[binary] = source
    # Executable instructions stored in original DATA, excluded from CODE totals.
    units['ipx_receive_callback.bin'] = 'network/ipx_receive_callback.asm'
    units['remaining_initialized_data.bin'] = 'runtime/remaining_initialized_data.asm'
    units['realcom.bin'] = 'network/realcom.asm'
    version = subprocess.run([str(nasm), '-v'], check=True, capture_output=True,
                             text=True).stdout.strip()
    rows, reused = [], 0
    for binary, source in sorted(units.items()):
        path = root/'src'/source
        output = destination/binary
        dependencies = source_dependencies(path, root)
        old = old_units.get(binary, {})
        if (incremental and previous.get('assembler_sha256') == tool_hash
                and previous.get('driver_sha256') == driver_hash
                and old.get('dependencies') == dependencies and output.is_file()
                and old.get('binary_sha256') == digest(output)):
            reused += 1
        else:
            subprocess.run([str(nasm), '-f', 'bin', str(path), '-o', str(output)],
                           cwd=root, check=True)
        rows.append(dict(source='src/'+source, source_sha256=digest(path),
                          dependencies=dependencies,
                         binary=binary, binary_sha256=digest(output),
                         bytes=output.stat().st_size))
    result = dict(assembler_version=version, assembler_sha256=tool_hash, driver_sha256=driver_hash,
                  format='bin', units=rows, exact_original_match_checked=False)
    (destination/'assembly-build.json').write_text(json.dumps(result, indent=2)+'\n',
                                                 encoding='utf-8', newline='\n')
    print(f'Assembly: {len(rows)-reused} assembled, {reused} unchanged')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('nasm', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--incremental', action='store_true')
    args = parser.parse_args()
    result = build(args.nasm, args.destination, incremental=args.incremental)
    print(f"Built {len(result['units'])} NASM source units")
