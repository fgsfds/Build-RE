"""Construct all three executables from assembly and typed metadata only.

Write accepted EXEs only when every complete size, CRC32 and SHA-256 matches.
Incomplete reconstructions exit 2; --diagnostics retains explicitly named
candidate .bin files and a report. Zero backing adds no restoration credit.
"""
import argparse
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def build_api():
    # The CLI installs its input guard before importing any local generator.
    directory = str(ROOT / 'tools')
    if directory not in sys.path:
        sys.path.insert(0, directory)
    import build_powerslave
    return build_powerslave


class SourceInputAudit:
    """Audit Python file reads; prohibit original game/stub input paths."""
    def __init__(self, output_root):
        self.output_root = Path(output_root).resolve()
        self.reads = set()
        self.forbidden_attempts = 0

    def __call__(self, event, args):
        if event != 'open' or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        path = Path(os.fsdecode(args[0])).resolve()
        flags = args[2]
        reading = (flags & (os.O_WRONLY | os.O_RDWR)) != os.O_WRONLY
        game_name = path.name.lower() in ('ps.exe', 'ex.exe')
        forbidden = (path.name.lower() == 'dos-stub.bin' or
                     'reference-archive' in (p.lower() for p in path.parts) or
                     game_name and (reading or not path.is_relative_to(self.output_root)))
        if forbidden:
            self.forbidden_attempts += 1
            raise RuntimeError(f'Source-only build forbids original/stub access: {path}')
        if reading:
            self.reads.add(path)


def check_source_includes():
    # Native assemblers do not inherit Python's audit hook. Reject binary
    # inclusion directives in source and nested source includes as well.
    for path in (ROOT / 'src').rglob('*'):
        if path.is_file() and path.suffix.lower() in ('.s', '.asm', '.inc'):
            # Remove quoted literals and line comments before looking for the
            # directive token, including after labels or a NASM TIMES prefix.
            text = path.read_text(encoding='utf-8')
            code = re.sub(r'''"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`|[;#][^\n]*''', '', text)
            require(not re.search(r'(?<![\w.$])\.?incbin\b', code, re.I),
                    f'Binary inclusion is not source restoration: {path}')


def put(buffer, mask, offset, body, name, size=None, pin=None):
    require(size is None or len(body) == size, f'{name}: source size differs')
    require(pin is None or sha256(body).hexdigest() == pin, f'{name}: source hash differs')
    require(len(mask) == len(buffer) and type(offset) is int and
            0 <= offset <= offset + len(body) <= len(buffer), f'{name}: invalid source extent')
    for site, value in enumerate(body, offset):
        require(not mask[site] or buffer[site] == value,
                f'{name}: conflicting source output at {site:#x}')
    buffer[offset:offset + len(body)] = body
    mask[offset:offset + len(body)] = bytes([1]) * len(body)


def source_stub(nasm, scratch):
    api = build_api()
    from dos_stub_sources import STUB_SIZE
    spans = api.stub_source_spans()
    result, mask = bytearray(STUB_SIZE), bytearray(STUB_SIZE)
    put(result, mask, 0, api.restored_mz_header(spans), 'MZ header', api.LOAD_BASE)
    put(result, mask, api.LOAD_BASE + api.LOAD_SIZE, api.restored_le_padding(), 'DOS/LE alignment')
    for span in spans:
        code = api.assemble(nasm, scratch, span['source'], **span['bindings'])
        api.verify_stub_code(code, span)
        put(result, mask, api.LOAD_BASE + span['load_offset'], code, span['source'], span['size'])
    api.verify_stub_relocations(result, spans)
    return bytes(result), mask


def source_executable(nasm, scratch, stub, target, registration, jobs=1):
    api = build_api()
    release, name, size, crc, pin, seed, shared_return = target
    layout, debug = api.restored_layout(release), api.restored_debug(release)
    trailer = api.encode_debug(debug)
    image = replace(layout.image, payload=bytes(layout.payload_size), debug=trailer)
    payload, mask = bytearray(layout.payload_size), bytearray(layout.payload_size)
    covered = api.covered_source_spans(registration)
    legacy = {
        'random.asm': dict(SEED_A=seed, SEED_B=seed + 4, SEED_C=seed + 8),
        'angle.asm': dict(ANG_TABLE=debug.symbol('trigdat.c', '_AngTable', 3)),
        'engine_math.asm': dict(CODE_ORG=debug.symbol('engine.c', 'ksqrt_', 1), SHARED_RETURN=shared_return,
            SQRT_TABLE=debug.symbol('engine.c', '_sqrtable', 3),
            SQRT_BIAS=debug.symbol('engine.c', '_sqrtable', 3) - 2,
            RECIP_TABLE=debug.symbol('engine.c', '_reciptable', 3),
            FPU_TEMP=debug.symbol('engine.c', '_fpuasm', 3)),
    }
    for source, bindings in legacy.items():
        if source not in covered:
            offset, span_size, span_pin = registration[source]
            put(payload, mask, offset, api.assemble(nasm, scratch, source, **bindings),
                source, span_size, span_pin)
    offset, span_size, span_pin = registration['angle_table.asm']
    put(payload, mask, offset, api.assemble(nasm, scratch, 'angle_table.asm'),
        'AngTable', span_size, span_pin)
    for span, code in api.assemble_spans(nasm, scratch, registration['extra_sources'], jobs):
        api.verify_module_relocations(code, span)
        api.verify_covered_subspans(registration, span, code)
        put(payload, mask, span['offset'], code, span['source'], span['size'], span['sha256'])
    for span, code in api.assemble_spans(nasm, scratch, api.object_source_spans(registration), jobs):
        physical = api.physical_object_span(span, registration, image)
        api.verify_module_relocations(code, physical)
        put(payload, mask, physical['offset'], code, span['source'], span['size'], span['sha256'])
    for site, (width, _) in layout.operands.items():
        # The terminal three-byte stored pointer omits only an implicit high zero.
        end = min(site + width, len(payload))
        require(0 <= site < end and all(mask[site:end]),
                f'{release}: LE operand lacks assembled source at {site:#x}')
    # Verify actual assembled operands; never patch them from fixup catalogs.
    loader = layout.loader(stub, bytes(payload))
    result = loader + payload + trailer
    return bytes(result), dict(assembled_payload_bytes=sum(mask), payload_bytes=len(payload),
        zero_backed_payload_bytes=len(mask) - sum(mask), loader_bytes=len(loader), debug_bytes=len(trailer))


def file_pin(body):
    return len(body), zlib.crc32(body), sha256(body).hexdigest()


def write_accepted(results, targets, output_root):
    """Validate the complete set before creating or changing any EXE file."""
    targets = tuple(targets)
    releases = [t[0] for t in targets]
    require(targets and len(releases) == len(set(releases)) and set(results) == set(releases),
            'Missing, duplicate or unexpected target results')
    for release, name, size, crc, pin, *_ in targets:
        require(Path(release).name == release and release not in ('.', '..') and
                Path(name).name == name and name not in ('', '.', '..'), 'Invalid target output path')
        require(file_pin(results[release]) == (size, crc, pin),
                f'{release}: independent complete-file pin does not match')
    for release, name, *_ in targets:
        path = Path(output_root) / release / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(results[release])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'out' / 'source-only')
    parser.add_argument('--diagnostics', type=Path,
                        help='Retain nonaccepted .candidate.bin files and a construction report')
    parser.add_argument('--nasm', help='NASM executable override, as in the reference-assisted builder')
    parser.add_argument('--jobs', type=int, default=min(8, os.cpu_count() or 1),
                        help='Parallel host assemblers (1 for serial construction)')
    args = parser.parse_args(argv)
    audit = SourceInputAudit(args.out)
    sys.addaudithook(audit)
    try:
        api = build_api()
        check_source_includes()
        nasm = api.select_nasm(args.nasm)
        raw = (api.INPUTS / 'source-spans.json').read_bytes()
        registrations = json.loads(raw)
        results, reports = {}, {}
        with tempfile.TemporaryDirectory(prefix='ps-independent-') as temporary:
            scratch = Path(temporary)
            stub, stub_mask = source_stub(nasm, scratch)
            for target in api.TARGETS:
                release, name, size, crc, pin, *_ = target
                result, stats = source_executable(nasm, scratch, stub, target, registrations[release], args.jobs)
                actual = file_pin(result)
                matched = actual == (size, crc, pin)
                results[release] = result
                reports[release] = dict(stats, size=actual[0], crc32=f'{actual[1]:08X}', sha256=actual[2],
                    expected_sha256=pin, whole_pin_matches=matched,
                    source_stub_bytes=sum(stub_mask), stub_bytes=len(stub))
                print(f'{release}: {actual[0]} bytes SHA256 {actual[2]} '
                      f'({"MATCH" if matched else "INCOMPLETE"})', flush=True)
        if args.diagnostics:
            args.diagnostics.mkdir(parents=True, exist_ok=True)
            for release, name, *_ in api.TARGETS:
                path = args.diagnostics / release / (name + '.candidate.bin')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(results[release])
            report = dict(format_version=1, manifest_sha256=sha256(raw).hexdigest(), releases=reports,
                python_read_audit=dict(forbidden_attempts=audit.forbidden_attempts,
                    repository_inputs=sorted(str(p.relative_to(ROOT)) for p in audit.reads if p.is_relative_to(ROOT))))
            (args.diagnostics / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        if not all(row['whole_pin_matches'] for row in reports.values()):
            print('Independent reconstruction is incomplete; no accepted EXE output was written.', file=sys.stderr)
            return 2
        write_accepted(results, api.TARGETS, args.out)
        print('All three independent complete-file pins match.', flush=True)
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print(f'Source-only build failed: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
