"""Build bounded routine contexts and export individual verified CODE spans."""
from hashlib import sha256
import json
from pathlib import Path
import re

from compare_exe import TARGET_SHA256
from le_fixups import read_le_fixups
from restoration_build import ROOT, write_json

RAW_CODE_DELTA = 0x25600
IMAGE_BASE = 0x10000


def reference_span(context, selector):
    symbol = selector.rstrip('_')
    enclosing = context.get('enclosing_routine')
    if enclosing and enclosing['symbol'].rstrip('_') == symbol:
        return int(enclosing['loaded_address'], 16), enclosing['bytes']
    exact = [r for r in context['routines'] if r['symbol'].rstrip('_') == symbol]
    assembly = [r for r in context['assembly'] if r['symbol'].rstrip('_') == symbol]
    if len(exact) + len(assembly) != 1:
        raise ValueError('Reference context requires one unambiguous routine symbol')
    if exact:
        row = exact[0]
        return row['raw_offset'] - RAW_CODE_DELTA, row['bytes']
    row = assembly[0]
    return int(row['loaded_address'], 16), row['bytes']


def add_reference_context(context, selector, blob, export_dir=None, *, rea_span=False, fields=None):
    try:
        from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    except ImportError as error:
        raise ValueError('Reference context needs Capstone. Supply --dependencies.') from error

    address, size = reference_span(context, selector)
    start = address + RAW_CODE_DELTA
    end = address + size
    if address < IMAGE_BASE or size <= 0 or start + size > len(blob):
        raise ValueError('Routine span is outside the reference image')
    if fields is None:
        fields = read_le_fixups(blob)['pointers']
    pointers = fields.between(address, end)
    body = blob[start:start + min(size, 1024)]
    decoded = list(Cs(CS_ARCH_X86, CS_MODE_32).disasm_lite(body, address, count=64))
    context['reference'] = dict(
        sha256=TARGET_SHA256, symbol=selector, address=hex(address),
        raw_offset=hex(start), bytes=size,
        decoded_bytes=decoded[-1][0] + decoded[-1][1] - address if decoded else 0,
        instructions=[dict(address=hex(pc), bytes=width, mnemonic=op, operands=args)
                      for pc, width, op, args in decoded],
        relocation_count=len(pointers),
        relocation_sample=[dict(site=hex(site), target=hex(target))
                           for site, target in pointers[:32]],
    )
    if export_dir is None:
        return

    from check_start_hook import image
    directory = Path(export_dir).resolve()
    if directory.parent != ROOT / 'work' or not re.fullmatch(r'[A-Za-z0-9_-]+', directory.name):
        raise ValueError('--ghidra-dir must be a named directory directly under work/')
    mapped = image(blob)
    if end > len(mapped):
        raise ValueError('Routine span is outside the mapped image')
    directory.mkdir(parents=False, exist_ok=False)
    filename = 'fate-mapped.bin'
    (directory / filename).write_bytes(mapped)
    context['ghidra'] = dict(image=filename, base='0x0', entry=hex(address),
                             span_bytes=size, language='x86:LE:32:default')
    if rea_span:
        # REA maps file offset zero at its raw import entry point.
        span = mapped[address:end]
        name = 'rea-span.bin'
        (directory / name).write_bytes(span)
        context['rea'] = dict(image=name, sha256=sha256(span).hexdigest(),
                              format='raw-binary', architecture='x86',
                              entry_point=hex(address), bytes=len(span))
    write_json(directory / 'context.json', context)


def brief_context(row):
    def some(values, limit=4):
        return ' '.join(values[:limit]) + (f' +{len(values)-limit} more' if len(values) > limit else '')

    parts = [f"{u['source']} -> {u['object']} {u['flags']}" for u in row['units']]
    if row['routines']:
        parts.append('raw offset/bytes ' + some([
            f"{r['symbol']}@{r['raw_offset']:#x}/{r['bytes']}" for r in row['routines']]))
    for r in row['assembly']:
        parts.append(f"ASM {r['symbol']} {r['source']} loaded={r['loaded_address']} "
                     f"bytes={r['bytes']} refs={r['relocation_count']}")
    for name in ('assembly_source', 'enclosing_routine'):
        if row[name]:
            parts.append(f"{name} {row[name]['bytes']} bytes")
    if 'reference' in row:
        ref = row['reference']
        parts.append(f"LE {ref['address']} refs={ref['relocation_count']} decoded={ref['decoded_bytes']}")
    for key, version in (('optional_watcom100a', '10.0a'), ('optional_watcom95', '9.5b')):
        for unit in row.get(key, ()):
            parts.append(f"{version} {unit['source']} -> {unit['object']} {unit.get('fixture') or ''}".strip())
    for key in ('fixtures', 'behavior_fixtures'):
        if row[key]:
            parts.append(key + ' ' + some(row[key]))
    for hint in [*row['source_hints'], row['attempts']]:
        if hint['lines']:
            parts.append(hint['path'] + ':' + ','.join(str(r['line']) for r in hint['lines']))
    for key in ('omitted_units', 'omitted_routines', 'omitted_assembly'):
        if row[key]:
            parts.append(f'{key}={row[key]}')
    return ' | '.join(parts)


def display_context(args, resolve, blob):
    fields = read_le_fixups(blob)['pointers'] if blob is not None else None

    def lookup(key):
        row = resolve(key)
        if blob is not None:
            add_reference_context(row, key, blob, args.ghidra_dir, rea_span=args.rea_span, fields=fields)
        return row

    if args.rekit:
        from runpy import run_path
        api = args.rekit.resolve(strict=True).with_name('attempt_reports.py')
        if args.rekit.name != 'rekit.py' or not api.is_file():
            raise ValueError('Use trusted matching-decomp 2.5.248 or newer scripts/rekit.py')
        report = run_path(str(api))['print_context']
        raise SystemExit(report(args.routines, lookup, brief_context, ROOT / 'work/contexts'))
    rows = {key: lookup(key) for key in dict.fromkeys(args.routines)}
    print(json.dumps(rows[args.routines[0]] if len(args.routines) == 1 else rows, indent=2))
