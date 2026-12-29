"""Reproduce original Watcom pragmas and verify their complete DOS library callers."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copy2
import subprocess
import sys
from tempfile import TemporaryDirectory

from capstone import Cs, CS_ARCH_X86, CS_MODE_32

from compare_exe import TARGET_SHA256
from component_inventory import HISTORY, read, require
from historical_crt import CODE_BASE, RAW_BIAS, sha
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_fixups import read_fixups
import restoration_build as build
from verify_graph_services import check_code
from watcom_inline import CALLS, HELPERS, SOURCE_PINS, helper_sites, member_rows

# Last definition in the pinned sources selects real INT 21h (no ZDP) and
# DOS EACCES. We only need these definitions to assemble the pragma bodies.
MACROS = {
    'watcom/h/tinyio.h': ('_INT _INT_21 _USE16 _MOV_AL _MOV_AH _XOR_AX_AX _JC _TEST_BL '
                          '_TEST_CL _JZ _STC _SBB_CX_CX _MOV_CX_AX _MOV_AX_CX'),
    'hdr/watcom/dosfunc.mh': 'DOS_CHMOD',
    'hdr/watcom/errno.mh': 'EACCES',
}


def sources(directory):
    paths = set(MACROS) | {p for p, _ in HELPERS.values()} | {c[2] for c in CALLS}
    texts = {path: (directory / 'bld' / path).read_text(encoding='ascii').rstrip() for path in paths}
    data = json.dumps(texts, sort_keys=True, separators=(',', ':')).encode()
    require(sha256(data).hexdigest() == SOURCE_PINS, 'Changed Watcom source inputs')
    return texts


def pragma(text, name):
    """Select the first definition (386) from the pinned texts, without its ABI."""
    if name == '__doalloca':
        text = re.sub(r'^:segment PENPOINT\n.*?^:endsegment\n', '', text, flags=re.S | re.M)
    text = re.sub(r'/\*.*?\*/', ' ', text.replace('\\\n', ' '), flags=re.S)
    match = re.search(r'(?m)^\s*#\s*pragma\s+aux\s+' + re.escape(name) +
                      r'\s*=\s*(.+?)(?=;|\b(?:__)?(?:parm|value|modify)\b)', text)
    require(match, 'Missing Watcom pragma ' + name)
    return ' '.join(match[1].split())


def check_callers(texts):
    """Verify the reviewed call lines separately from the declaration bytes."""
    for key, _, source, calls in CALLS:
        lines = texts[source].splitlines()
        for _, name, *locations in calls:
            called = re.sub(r'^_n?(?=Tiny)', '', name)
            if name == '__doalloca':
                called = r'(?:__)?alloca'
            if name == '_dos':
                require(pragma(texts[source], name) == pragma(texts[HELPERS[name][0]], name),
                        'Different console pragmas')
            for index, line in enumerate(locations):
                # The four expansions of os_write share its internal TinyWrite.
                call = 'os_write' if index and key == 'crt/337' else called
                require(re.search(r'\b' + call + r'\s*\(', lines[line-1].split('//')[0]),
                        f'Missing {name} call in {source}:{line}')


def translation_unit(texts):
    """Compile only the instruction bodies. This object is never run or linked."""
    lines = []
    for path, macros in MACROS.items():
        for name in macros.split():
            choices = re.findall(r'(?m)^[ \t]*#define[ \t]+' + name + r'[ \t]+(.*)', texts[path])
            require(choices, 'Missing Watcom macro ' + name)
            lines.append(f'#define {name} {choices[-1]}')
    for i, (name, (path, _)) in enumerate(HELPERS.items()):
        lines.extend([f'extern void test{i}(void);',
                      f'#pragma aux test{i} = {pragma(texts[path], name)} modify exact [];',
                      f'void check{i}(void) {{test{i}();}}'])
    return '\n'.join(lines) + '\n'


def verify_bodies(blob):
    segments, publics = read_object(blob)
    require(not list(read_fixups(blob)) and segments[1]['cls'] == 'CODE', 'Unexpected probe layout')
    code = bytes(segments[1]['data'])
    offsets = {name: pos for seg, pos, name in publics if seg == 1}
    require(len(publics) == len(offsets) == len(HELPERS) and min(offsets.values()) == 0,
            'Missing or duplicate Watcom probes')
    # WCC may combine identical bodies, e.g. the two CS readers.
    for i, (name, (_, body)) in enumerate(HELPERS.items()):
        start = offsets[f'check{i}_']
        stop = min((pos for pos in offsets.values() if pos > start), default=len(code))
        require(code[start:stop] == bytes.fromhex(body) + b'\xc3', 'Changed helper body ' + name)


def verify_pragmas(directory, stage):
    texts = sources(directory)
    check_callers(texts)
    kit = build.TOOLS / 'inputs/watcom/binw'
    dosbox = build.TOOLS / 'inputs/dosbox/DOSBox.exe'
    build.tool_identity(kit, dosbox, '105')
    for filename in ('wcc386.exe', 'w32run.exe'):
        copy2(kit / filename, stage / filename)
    (stage / 'verify.c').write_text(translation_unit(texts), encoding='ascii')
    unit = build.Unit('verify', 'verify', '/4r /ms /s /or /bt=dos /fpc /zl /zld')
    build.run_compiler_batch(stage, [unit], dosbox)
    verify_bodies((stage / 'verify.obj').read_bytes())


def verify_enable(image, address):
    # STI/RET occurs at other addresses too. Check the independent near calls
    # in game input, network initialization and serial shutdown before use.
    for site in (0x5484f, 0x672ca, 0x6734b):
        end = site + 5
        target = end + int.from_bytes(image[site+1:end], 'little', signed=True)
        require(image[site] == 0xe8 and target == address + RAW_BIAS, 'Wrong _enable_ target')


def verify_archive(rekit, demo, lib, stage, history, package, rows, sites, image, pointers):
    """Use one unique placement per complete member and recheck all OMF and LE fields."""
    archive = lib.read_bytes()
    require(sha(archive) == history['packages'][package]['sha256'], 'Wrong ' + package + ' library')
    select = [r for r in rows.values() if r['package'] == package]
    selected = ','.join(str(r['ordinal']) for r in select)
    output = stage / f"{package}-{select[0]['ordinal']}.json"
    command = [sys.executable, str(rekit), 'omf-candidates', str(demo), str(lib),
               '--members', selected, '--companions', '-o', str(output)]
    if package == 'crt':
        command.extend(['--segment', '_TEXT'])
    if len(select) == 1 and select[0]['member'] == 'enable':
        address = int(select[0]['address'], 16)
        verify_enable(image, address)
        command.extend(['--min-literal-bytes', '2', '--target-range', hex(address-CODE_BASE), '2'])
    else:
        command.append('--code-links')
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
    survey = read(output)
    report, = survey['inputs']
    require(survey['image_sha256'] == TARGET_SHA256 and report['sha256'] == sha(archive)
            and not report['skipped'] and not survey['correlations']['competing_starts']
            and not survey['correlations']['conflicts'], 'Ambiguous Watcom survey')
    decoder = Cs(CS_ARCH_X86, CS_MODE_32)
    counts = Counter()
    matches = sorted(report['matches'], key=lambda m: m['member']['ordinal'])
    for row, match in zip(sorted(select, key=lambda r: r['ordinal']), matches, strict=True):
        info = match['member']
        member = archive[info['offset']:info['offset'] + info['size']]
        place, = match['placements']
        address = int(row['address'], 16)
        require(row['ordinal'] == info['ordinal'] and row['member'] == info['name']
                and sha(member) == row['member_sha256'] == match['sha256']
                and address == place['address'] and address - CODE_BASE == place['offset']
                and row['size'] == match['segment']['size'], 'Wrong Watcom member or placement')
        start = address + RAW_BIAS
        code = image[start:start + row['size']]
        entries, fixes, le = check_code(member, match['segment']['segment'], place, code,
                                        row['references'], pointers)
        counts.update(members=1, code=len(code), fixups=len(fixes), le=le)
        for lo, hi, name in sites[package + '/' + str(row['ordinal'])]:
            pos, stop = lo-start, hi-start
            require(all(f.offset >= stop or f.offset + 4 <= pos for f in fixes), 'Relocated helper ' + name)
            entry = max(offset for offset in entries if offset <= pos)
            ins = list(decoder.disasm(code[entry:stop], entry))
            require(any(i.address == pos for i in ins) and ins[-1].address + ins[-1].size == stop,
                    'Invalid instruction boundary for ' + name)
            counts.update(sites=1, helper_bytes=hi-lo)
    return counts


def verify(demo, libraries, directory, rekit):
    image = demo.read_bytes()
    history = read(HISTORY)
    require(sha(image) == history['target_sha256'] == TARGET_SHA256, 'Wrong reference')
    rows = member_rows(history)
    sites = defaultdict(list)
    for start, end, key, _, name in helper_sites(history, image):
        sites[key].append((start, end, name))
    pointers = read_le_fixups(image)['pointers']
    work = build.ROOT / 'work'
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work, prefix='inline-') as folder:
        stage = Path(folder)
        verify_pragmas(directory, stage)
        counts = Counter(helpers=len(HELPERS))
        # Keep the tiny, caller-anchored entry out of both unrestricted surveys.
        enable = rows.pop('crt/271')
        for package, selected in [('crt', rows), ('crt', {'crt/271': enable}), ('graphics', rows)]:
            archive = libraries / history['packages'][package]['file']
            counts.update(verify_archive(rekit, demo, archive, stage, history, package,
                                         selected, sites, image, pointers))
    require(counts['sites'] == sum(map(len, sites.values())), 'Missing helper caller')
    return dict(counts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('demo', 'libraries', 'open_watcom', 'rekit'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(verify(args.demo, args.libraries, args.open_watcom, args.rekit))
