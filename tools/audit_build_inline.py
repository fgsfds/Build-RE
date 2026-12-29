"""Map the experimental Build engine's inline bodies. Never execute a marked object."""
import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import tempfile

import restoration_build as rb
from link_omf import INPUTS, load_module
from qualify_shared_engine import compare


def require(ok, message):
    if not ok:
        raise ValueError(message)


# The three dispatches in drawvox use eight, nine and nine DWORD entries.
# All 26 cells and all three base operands are local segment fixups.
TABLE_BYTES = 26 * 4
ALIGN = (b'', b'\x90', b'\x8b\xc0', b'\x8d\x40\x00')
REVIEWED = '043f77e4f3a8c546fa8366859507dc6fe5ea843b8657b13ed8803cc834fac310'


def split_code(module):
    sections, names, _, fixups = module
    raw = bytes(sections[1]['data'])
    end, = [pos for seg, pos, name in names if seg == 1 and name == 'drawvox_']
    start = end - TABLE_BYTES
    local = {f.offset: struct.unpack_from('<I', raw, f.offset)[0]
             for f in fixups if f.segment == 1 and f.target == (0, 1)
             and not f.relative and f.width == 4 and f.displacement == 0}
    cells = set(range(start, end, 4))
    bases = {k: v for k, v in local.items() if k not in cells}
    require(cells <= local.keys() and sorted(bases.values()) == [start, start + 32, start + 68],
            'Unexpected drawvox jump tables')
    require(all(raw[k-3:k] in (b'\xff\x24\x85', b'\xff\x24\xb5') for k in bases),
            'Unexpected indirect jump')
    # A near jump ends the preceding public. The padding is neither
    # authored instructions nor part of the first jump table.
    stops = [start - n for n, pad in enumerate(ALIGN)
             if raw[start-n:start] == pad and raw[start-n-5] == 0xe9]
    require(len(stops) == 1, 'Unknown alignment before drawvox tables')
    return raw, start, stops[0], bases


def decode(module, tags):
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32

    raw, start, stop, bases = split_code(module)
    stream, positions, spans = [], {}, []
    decoder = Cs(CS_ARCH_X86, CS_MODE_32)
    decoder.detail = True
    for begin, end in ((0, stop), (start + TABLE_BYTES, len(raw))):
        opened = None
        pos = begin
        for op in decoder.disasm(raw[begin:end], begin):
            require(op.address == pos, 'Gap in engine disassembly')
            positions[pos] = len(stream)
            pos += op.size
            if op.mnemonic != 'int' or op.bytes[-1] < 0x80:
                stream.append(op)
            elif op.bytes == b'\xcd\x80':
                require(tags and opened is None, 'Unexpected opening tag')
                opened = len(stream)
            else:
                tag = op.bytes.hex()
                require(opened is not None and opened < len(stream) and tag in tags,
                        'Missing opening or invalid closing tag')
                spans.append((opened, len(stream), tags[tag]))
                opened = None
        require(pos == end and opened is None, 'Truncated engine instruction or open tag')
    targets = [positions[v] for v in struct.unpack_from('<26I', raw, start)]
    definitions = [(s, positions[o] if s == 1 else o, n) for s, o, n in module[1]]
    return stream, positions, spans, start, bases, targets, definitions


def examine(clean, marked, tags, decoded):
    """Compare at instruction boundaries. Branch growth and table moves are expected."""
    from capstone import CS_GRP_JUMP, CS_GRP_CALL, CS_OP_IMM

    require(clean[0][2:] == marked[0][2:] and clean[2] == marked[2] and
            all(clean[0][1][k] == marked[0][1][k] for k in ('name', 'cls')),
            'Storage or externals changed')
    left, positions, _, table, bases, targets, names = decoded
    right, dests, spans, other, jumps, cases, definitions = decode(marked, tags)
    require(len(left) == len(right) and names == definitions and targets == cases,
            'Instruction count, labels or switch destinations changed')
    relocated = {f.offset for f in clean[3] if f.segment == 1 and f.relative}
    sites = {table + i: other + i for i in range(0, TABLE_BYTES, 4)}
    growth = 0
    for a, b in zip(left, right):
        x, y = a.address, b.address
        require(a.mnemonic == b.mnemonic, f'Opcode changed at {x:#x}')
        sites.update((x + j, y + j) for j in range(a.size))
        if x + a.size - 4 in bases:
            require(a.bytes[:-4] == b.bytes[:-4] and
                    bases[x + a.size - 4] - table == jumps[y + b.size - 4] - other,
                    'Dispatch base changed')
            continue
        if a.group(CS_GRP_JUMP) or a.group(CS_GRP_CALL) or a.mnemonic.startswith('loop'):
            if a.operands[0].type == CS_OP_IMM and x + a.imm_offset not in relocated:
                require(b.operands[0].type == CS_OP_IMM and
                        positions[a.operands[0].imm] == dests[b.operands[0].imm],
                        f'Branch target changed at {x:#x}')
                if a.size == b.size:
                    require(a.bytes[:a.imm_offset] == b.bytes[:b.imm_offset],
                            f'Branch prefix changed at {x:#x}')
                else:
                    require((a.bytes[0] == 0xeb and b.bytes[0] == 0xe9 and b.size == 5) or
                            (0x70 <= a.bytes[0] <= 0x7f and b.size == 6 and
                             b.bytes[:2] == bytes((15, a.bytes[0] + 16))),
                            'Unexpected branch growth')
                    growth += 1
                continue
        require(a.bytes == b.bytes, f'Changed instruction at {x:#x}')
    mapped = [replace(f, offset=sites[f.offset]) if f.segment == 1 else f for f in clean[3]]
    require(mapped == marked[3], 'Ordered OMF fixups changed')
    ranges = []
    for i, j, tag in spans:
        begin = left[i].address
        end = left[j-1].address + left[j-1].size
        require(all(a.bytes == b.bytes for a, b in zip(left[i:j], right[i:j])),
                f'Inline instruction changed at {begin:#x}')
        ranges.append((begin, end, tag['source'] + ':' + tag['name']))
    return ranges, growth


def summarize(sources, clean, ranges):
    # The source has two pragmas shadowed by later headers, and a commented
    # alternative implementation. A name without a source file is ambiguous.
    from inline_audit import clean_source
    declarations = []
    for name, text in sources.items():
        for decl in re.findall(r'^[ \t]*#\s*pragma\s+aux\s+(\w+)\s*=', clean_source(text), re.M):
            declarations.append(name + ':' + decl)
    require(len(set(declarations)) == len(declarations), 'Duplicate body within one source')
    code = bytes(clean[0][1]['data'])
    end, examples, by_file = 0, {}, Counter()
    sites = []
    for first, last, name in sorted(ranges):
        require(end <= first < last <= len(code), 'Overlapping or invalid inline ranges')
        require(name in declarations, 'Unknown active declaration')
        emitted = code[first:last].hex()
        require(examples.setdefault(name, emitted) == emitted,
                f'Inconsistent encodings for {name}')
        by_file[name.split(':')[0]] += last - first
        sites.append(dict(offset=first, declaration=name, bytes=emitted))
        end = last
    return dict(code_sha256=sha256(code).hexdigest(),
                declarations=len(declarations), emitted=len(examples), sites=len(sites),
                unused_or_shadowed=sorted(set(declarations) - examples.keys()),
                authored_bytes=sum(by_file.values()), bytes_by_source=dict(by_file),
                ranges_sha256=sha256(json.dumps(sites, sort_keys=True).encode()).hexdigest(),
                production_credit=0), sites


def compile_copy(build, sources, compiler, dosbox):
    build.mkdir()
    for name in ('wcc386.exe', 'w32run.exe'):
        shutil.copyfile(compiler / name, build / name)
    for name, text in sources.items():
        (build / name).write_text(text, encoding='utf-8', newline='\n')
    rb.run_compiler_batch(build, [rb.Unit('engine', 'engine')], dosbox)
    obj = build / 'engine.obj'
    return load_module(obj, rb.digest(obj), include_locals=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--marker-script', required=True, type=Path,
                        help='Path to matching-decomp scripts/mark_watcom_aux.py')
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('mark_watcom_aux', args.marker_script)
    marker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(marker)
    compiler = INPUTS / 'watcom/binw'
    dosbox = INPUTS / 'dosbox-staging/dosbox.exe'
    tools = rb.tool_identity(compiler, dosbox, '105')
    base = rb.ROOT / 'experiments/conventional/engine'
    sources = {name: (base / name).read_text(encoding='utf-8') for name in
               ('build.h', 'builddos.h', 'engine.c', 'pragmas.h', 'ves2.h')}
    sources['dosregs.h'] = (rb.ROOT / 'src/runtime/dosregs.h').read_text(encoding='utf-8')
    work = rb.ROOT / 'work'
    work.mkdir(exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='engine-markers-', dir=work))
    print(stage, flush=True)
    clean = compile_copy(stage / 'clean', sources, compiler, dosbox)
    qualification = compare(stage / 'clean/engine.obj')
    decoded = decode(clean, {})
    ranges, passes = [], []
    for i, (copies, tags) in enumerate(marker.instrument_batches(sources), 1):
        directory = stage / f'pass{i}'
        marked = compile_copy(directory, copies, compiler, dosbox)
        rb.write_json(directory / 'tags.json', tags)
        mapping = {row['end']: row for row in tags}
        require(len(tags) == len(mapping), 'Repeated tag in pass')
        spans, widened = examine(clean, marked, mapping, decoded)
        passes.append(dict(expansions=len(spans), widened=widened))
        ranges.extend(spans)
    report, sites = summarize(sources, clean, ranges)
    report.update(passes=passes, instructions=len(decoded[0]), tools=tools,
                  marker_sha256=rb.digest(args.marker_script),
                  sources={n: sha256(t.encode()).hexdigest() for n, t in sources.items()},
                  qualification=qualification)
    rb.write_json(stage / 'report.json', report)
    rb.write_json(stage / 'ranges.json', sites)
    require(report['ranges_sha256'] == REVIEWED, 'Engine inline ranges need fresh review')
    print(json.dumps({k: report[k] for k in ('declarations', 'emitted', 'sites', 'authored_bytes',
                                             'instructions', 'passes', 'ranges_sha256')}))


if __name__ == '__main__':
    main()
