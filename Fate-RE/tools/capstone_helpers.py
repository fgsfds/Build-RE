"""Verify Fate's VGA, port I/O and network services against the Capstone releases.

The build audit checks the linked ranges and pre-reviewed instruction sites.
Only the separate reproduction path needs donor files, WASM and rekit.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import compare_capstone_build as donors
from historical_crt import RAW_BIAS
from le_fixups import pointer_range
import restoration_build as build

WASM = '06c5bb2488d3b5f936d01c1006712ba618c8c802e1cecb8372db16d5e75adad8'
VIDEO = 0x40b82
VIDEO_SHA = '2bcaae3155486b697bd06b5f922641addc7118b3a143900cd234fbc3f46cb383'
MULTI_SOURCE = '1dae938eb772e05e424c0185ef6ea83745ea62ba8bb7528846f3a82a77bf467f'
MULTI, SIZE = 0x4152a, 8928
MULTI_SHA = 'c90be2b43ffdc9ba7f2131613b66194654c2e6ce90b16d56bd06def7a7ef4853'
BINDINGS = '8fb975d08c0bcfbb57e4ebd5ff6862926c2bf4783a6b3826ff67ad47c38691fc'
POINTERS = '07d745ee0c029962dcd5379d119f62f6ec74eaa4d7d843a6b423d3314b3e83ba'

# Object, original member offset, extent, IN instruction offsets in the public.
READS = {
    'comon': ('initnet', 1324, 648, (369, 439, 462, 523, 543, 555, 564, 576)),
    'comoff': ('serstop', 1972, 123, (63,)),
    'startcom': ('startcom', 2853, 268, (13,)),
    'comhandler': ('comhandl', 3121, 446, (26, 347, 409)),
    'sendlogon': ('joinnet', 8294, 236, (40, 50, 60)),
}

# Witchaven MULTI.OBJ publics, offsets within each public and bytes still
# emitted inline. In simulateint the following MOV ES,AX is compiler output.
NETWORK = {
    'netoff': ('initnet', 337, 25, ((19, 'ipx_socket'),)),
    'neton': ('initnet', 362, 962, ((36, 'ipx_detect'), (251, 'ipx_socket'), (269, 'ipx_socket'))),
    'simulateint': ('netinitc', 6866, 208, ((189, 'forward_data_selector'),)),
    'setsocket': ('ipxsock', 8714, 214, ((46, 'ipx_socket'), (67, 'ipx_socket'), (85, 'ipx_socket'))),
}
OPERATIONS = {'ipx_socket': b'\xcd\x7a', 'ipx_detect': b'\xcd\x2f',
              'forward_data_selector': b'\xfc\x66\x8c\xd8'}


def signature(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def linked_ranges(image, pointers, history):
    video, network = VIDEO + RAW_BIAS, MULTI + RAW_BIAS
    if (image[video-1:video] != bytes(1) or sha256(image[video:video+50]).hexdigest() != VIDEO_SHA
            or pointer_range(pointers, VIDEO-4, 54)):
        raise ValueError('Fate retrace or DAC code changed')
    member, = [r for r in history['members'] if r['package'] == 'multi' and r['member'] == 'multi.obj']
    if (member['member_sha256'] != donors.WHAVEN['MULTI.OBJ'] or int(member['address'], 0) != MULTI
            or member['size'] != SIZE or member['references'] != 623
            or sha256(image[network:network+SIZE]).hexdigest() != MULTI_SHA
            or signature(sorted(pointer_range(pointers, MULTI-3, SIZE+3).items())) != POINTERS):
        raise ValueError('Fate MULTI member, code or fixups changed')


def tag(rows, image, pointers, history):
    """Never reclassify compiler output or the alignment before asmwaitvrt."""
    linked_ranges(image, pointers, history)
    video = VIDEO + RAW_BIAS
    sites = {MULTI + RAW_BIAS + start + offset: (unit + '.obj', 'kinp', b'\xec')
             for unit, start, _, offsets in READS.values() for offset in offsets}
    for unit, start, _, operations in NETWORK.values():
        for offset, helper in operations:
            sites[MULTI + RAW_BIAS + start + offset] = unit + '.obj', helper, OPERATIONS[helper]
    for row in rows:
        if row['region'] != 'CODE' or row['implementation'] != 'inline assembly':
            continue
        start = int(row['raw_offset'], 0)
        stop = start + row['bytes']
        if start < video + 50 and stop > video:
            if (row.get('object') != 'vgapal.obj' or not video <= start < stop <= video + 50
                    or start < video + 23 < stop):
                raise ValueError('Unexpected VGA helper owner or boundary')
            row.update(historical_assembly=True, historical_helper='asmwaitvrt' if start < video + 23
                       else 'asmsetpalette', evidence='Witchaven WHASM.ASM and WHASM.OBJ')
        elif start in sites:
            obj, helper, body = sites[start]
            if (row.get('object') != obj or row.get('alternatives') != ['multi/multi.obj']
                    or stop != start + len(body) or image[start:stop] != body):
                raise ValueError('Unexpected MULTI helper site')
            row.update(historical_assembly=True, historical_helper=helper)


def verify_video(witch, tek):
    from verify_c_leaf import parsed_leaf_object
    segments, labels, _, _, fixups = parsed_leaf_object(witch)
    code = segments[1]['data']
    if (labels != ((1, 0, 'asmwaitvrt_'), (1, 23, 'asmsetpalette_')) or fixups
            or sha256(code).hexdigest() != VIDEO_SHA or code[36:40] != bytes.fromhex('66 b9 00 01')):
        raise ValueError('Unexpected Witchaven retrace or DAC code')
    other, labels2, _, _, fields = parsed_leaf_object(tek)
    # TekWar initializes ECX. Fate and Witchaven rely on the retrace loop
    # having cleared its high word and initialize only CX.
    control = code[:36] + bytes.fromhex('b9 00 01 00 00') + code[40:]
    if (labels2[:3] != labels + ((1, 51, 'asmoverscan_'),) or other[1]['data'][:51] != control
            or any(f.segment == 1 and f.offset < 51 for f in fields)):
        raise ValueError('Unexpected TekWar ECX control')


def verify_video_alignment(witch, replacement):
    """The two _TEXT contributions match, but their placement constraints differ."""
    from omf_identity import records
    from verify_c_leaf import LEAVES, parsed_leaf_object

    def video_code(blob, attributes):
        # First SEGDEF is public USE32. The high three bits distinguish
        # byte alignment in WCC386 output from word alignment in WHASM.
        definition = next((r for r in records(blob) if r[0] in (0x98, 0x99)), None)
        if not definition or definition[0] != 0x99 or definition[3] != attributes:
            raise ValueError('Unexpected VGA segment alignment')
        segments, _, _, _, fields = parsed_leaf_object(blob)
        text = segments[1]
        if (text['name'] != '_TEXT' or text['cls'] != 'CODE' or fields
                or len(text['data']) != 50):
            raise ValueError('Unexpected VGA segment layout')
        return text['data']

    code = video_code(witch, 0x49)
    if code != video_code(replacement, 0x29) or sha256(code).hexdigest() != VIDEO_SHA:
        raise ValueError('VGA replacement differs from Witchaven')
    start, size = LEAVES['apply_crush_view_kick_']
    end = start + size - RAW_BIAS
    aligned = (end + 1) & ~1
    if aligned != VIDEO or aligned - end != 1:
        raise ValueError('Unexpected boundary before VGA retrace')


def assemble(tekwar, whaven, wasm):
    dosbox = build.TOOLS / 'inputs/dosbox/DOSBox.exe'
    runner = build.TOOLS / 'inputs/watcom/binw/w32run.exe'
    with TemporaryDirectory(prefix='display-', dir=build.ROOT / 'work') as tmp:
        stage = Path(tmp)
        donors.checked(dosbox, build.DOSBOX_HASH)
        (stage / 'wasm.exe').write_bytes(donors.checked(wasm, WASM))
        (stage / 'w32run.exe').write_bytes(donors.checked(runner, build.RUNNER_HASH))
        # WASM records the source path in THEADR.
        folder = stage / 'WHAVEN/SRC'
        folder.mkdir(parents=True)
        shutil.copyfile(whaven / 'SRC/WHASM.ASM', folder / 'whasm.asm')
        shutil.copyfile(tekwar / 'SRC/TEKASM.ASM', stage / 'tekasm.asm')
        units = [SimpleNamespace(name='whasm', command='mount d . > map.log\r\n'
                                 r'wasm -zq -3 -mf -fo=whasm.obj D:\WHAVEN\SRC\whasm.asm > whasm.log'),
                 SimpleNamespace(name='tekasm', command='wasm -zq -3 -mf -fo=tekasm.obj tekasm.asm > tekasm.log')]
        build.run_compiler_batch(stage, units, dosbox)
        witch = donors.checked(stage / 'whasm.obj', donors.WHAVEN['WHASM.OBJ'])
        verify_video(witch, (stage / 'tekasm.obj').read_bytes())
        return witch


def verify_reads(blob, source, match):
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    from build_inline_evidence import calls
    from match_objects import read_object
    placement, = match['placements']
    fields = placement['bindings']
    if (match['segment']['size'] != SIZE or placement['address'] != MULTI
            or len(fields) != 623 or signature(fields) != BINDINGS):
        raise ValueError('Unexpected MULTI placement or ordered fixups')
    inputs = [f['site'] for f in fields if f['target'].get('external') == 'inp_']
    if inputs != [1324 + 198]:
        raise ValueError('Expected the separate external inp call in comon')
    segments, labels = read_object(blob, code_locals={br'C:\KENSTUFF\MULTI\multi.c': {'comhandler_'}})
    code = segments[1]['data']
    names = sorted((off, name) for seg, off, name in labels if seg == 1)
    ranges = {name: (start, end-start) for (start, name), (end, _) in zip(names, names[1:] + [(SIZE, '')])}
    # Normalize the historical interrupt qualifier for the source parser.
    source = source.replace('void interrupt far', 'void __interrupt far')
    cs = Cs(CS_ARCH_X86, CS_MODE_32)
    for name, (_, start, size, offsets) in READS.items():
        body = calls(source, name)
        if (ranges.get(name+'_') != (start, size) or body['kinp'] != len(offsets)
                or body['inp'] != int(name == 'comon')):
            raise ValueError('Unexpected MULTI routine or source calls in ' + name)
        insns = tuple(cs.disasm(bytes(code[start:start+size]), 0))
        reads = tuple(i.address for i in insns if i.mnemonic == 'in' and i.bytes == b'\xec')
        if (sum(i.size for i in insns) != size or reads != offsets
                or any(f['site'] <= start + o < f['site']+4 for f in fields for o in offsets)):
            raise ValueError('Unexpected MULTI instructions in ' + name)
    # The later MULTI.C routes even discovery and socket services through
    # DPMI. Use the earlier object to decide which calls were direct.
    for name, (_, start, size, operations) in NETWORK.items():
        data = bytes(code[start:start+size])
        insns = tuple(cs.disasm(data, 0))
        controls = tuple(i.address for i in insns if i.mnemonic in ('int', 'cld'))
        if (ranges.get(name+'_') != (start, size) or sum(i.size for i in insns) != size
                or controls != tuple(offset for offset, _ in operations)):
            raise ValueError('Unexpected MULTI service boundaries in ' + name)
        for offset, helper in operations:
            body = OPERATIONS[helper]
            if helper == 'forward_data_selector':
                body += b'\x8e\xc0'
            end = offset + len(body)
            if (data[offset:end] != body or not any(i.address == end for i in insns)
                    or any(f['site'] < start+end and start+offset < f['site']+4 for f in fields)):
                raise ValueError('Changed or relocated MULTI operation in ' + name)


def compile_reads(directory, pragma):
    """Use the original pragma in all five real compilation units."""
    from verify_c_leaf import parsed_leaf_object
    compiler = build.TOOLS / 'inputs/watcom/binw'
    dosbox = build.TOOLS / 'inputs/dosbox/DOSBox.exe'
    build.tool_identity(compiler, dosbox, '105')
    names = [unit for unit, *_ in READS.values()]
    build.assert_fresh(directory, names)
    units = build.select_units(build.load_units(), names)
    with TemporaryDirectory(prefix='kinp-', dir=build.ROOT / 'work') as tmp:
        stage = Path(tmp)
        for exe in ('wcc386.exe', 'w32run.exe'):
            shutil.copyfile(compiler / exe, stage / exe)
        for name, path in build.staged_sources(units).items():
            if name not in ('serstop.c', 'joinnet.c', 'serialin.c', 'startcom.c', 'comhandl.c'):
                shutil.copyfile(path, stage / name)
                continue
            text = path.read_text('cp437').replace('port_in(', 'kinp(')
            text, count = re.subn(r'^#pragma aux (?:kinp|port_in) =.*$',
                                  lambda _: pragma.rstrip('\n\\') + ';', text, flags=re.M)
            if count != 1:
                raise ValueError('Expected a single port read pragma in ' + name)
            (stage / name).write_text(text, 'cp437')
        build.run_compiler_batch(stage, units, dosbox)
        for name in names:
            obj = name + '.obj'
            if parsed_leaf_object((directory / obj).read_bytes()) != parsed_leaf_object((stage / obj).read_bytes()):
                raise ValueError('Original kinp pragma changed ' + obj)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('build', 'tekwar', 'whaven', 'multi_source', 'wasm'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--rekit', required=True, type=Path)
    args = parser.parse_args()
    from le_fixups import read_le_fixups
    history = json.loads((build.TOOLS / 'data/historical-members.json').read_bytes())
    image = args.build / 'FATE.EXE'
    code = donors.checked(image, history['target_sha256'])
    linked_ranges(code, read_le_fixups(code)['pointers'], history)
    files = donors.sources(args.tekwar, args.whaven)
    pragma = donors.pragmas((args.tekwar / 'SRC/TEKGAME.C').read_text('cp437'))['kinp']
    source = donors.checked(args.multi_source, MULTI_SOURCE).decode('cp437').replace('\r', '')
    if source.count(pragma) != 1:
        raise ValueError('Expected the shared kinp definition in MULTI.C')
    obj = files['whaven/MULTI.OBJ']
    match, = donors.candidates(args.rekit, image, {'multi': obj}, per_public=False)['multi']
    verify_reads(obj.read_bytes(), source, match)
    compile_reads(args.build, pragma)
    print('PASS: 8928 MULTI bytes, 623 fields, 16 IN instructions, seven direct interrupts, DF/ES repair')
    witch = assemble(args.tekwar, args.whaven, args.wasm)
    verify_video_alignment(witch, (args.build / 'vgapal.obj').read_bytes())
    print('PASS: entire WHASM.OBJ, two functions, 50 linked bytes, TekWar ECX control')
    print('PASS: word-aligned WHASM, byte-aligned vgapal, one separate zero before retrace')


if __name__ == '__main__':
    main()
