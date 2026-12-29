"""Recheck the historical GRAPH display helpers against a local archive and source checkout."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

from capstone import Cs, CS_ARCH_X86, CS_MODE_32

from compare_exe import TARGET_SHA256
from component_inventory import HISTORY, read, require
from graph_text_modes import DISPLAY_SERVICES, HELPERS, MODE_SHIFT, display_members, display_sites
from historical_crt import CODE_BASE, RAW_BIAS, sha
from historical_vendor import PACKAGES
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_fixups import read_fixups
from verify_c_leaf import verify_leaf_relocations

# LF text in ascending member order, at the revision recorded in RECONSTRUCTION.md.
SOURCES = 'e528dc732fd76794c6efc949cfebd70b20b636216b4d5997ac08a1d40d6a3374'


def check_code(member, segment, place, linked, references, pointers):
    """Compare literal runs unchanged, then check each OMF operand and LE target."""
    locals_ = []
    segments, publics = read_object(member, local_symbols=locals_)
    code = segments[segment]['data']
    require(segments[segment]['cls'] == 'CODE' and len(code) == len(linked), 'Wrong GRAPH segment')
    fixes = sorted((fix for fix in read_fixups(member) if fix.segment == segment), key=lambda f: f.offset)
    bindings = sorted(place['bindings'], key=lambda b: b['site'])
    require(len(fixes) == len(bindings) == references, 'Incomplete GRAPH bindings')
    fields, targets = {}, {}
    cursor = 0
    for fix, binding in zip(fixes, bindings, strict=True):
        pos = fix.offset
        require(cursor <= pos <= len(code) - 4 and pos == binding['site'] and fix.width == 4
                and fix.location == 9 and fix.relative == binding['relative']
                and binding['object'] in ((1,) if fix.relative else (1, 2)), 'Wrong GRAPH fixup')
        require(code[cursor:pos] == linked[cursor:pos], 'GRAPH literal bytes differ')
        value = binding['offset']
        if fix.relative:
            value -= place['address'] - CODE_BASE + pos + 4
        else:
            fields[pos] = value
            if binding['object'] == 1:
                targets[pos] = value
        cursor = pos + 4
        require(int.from_bytes(linked[pos:cursor], 'little') == value & 0xffffffff, 'GRAPH operand differs')
    require(code[cursor:] == linked[cursor:], 'GRAPH literal tail differs')
    verify_leaf_relocations(linked, fields, pointers, place['address'], code_bindings=targets)
    entries = [offset for index, offset, _ in publics + locals_ if index == segment]
    return entries, fixes, len(fields)


def verify(image, archive, survey, root):
    history = read(HISTORY)
    sites = display_sites(history)
    report, = survey['inputs']
    require(sha(image) == TARGET_SHA256 == survey['image_sha256'] == history['target_sha256']
            and sha(archive) == PACKAGES['graphics'][1] == report['sha256'], 'Wrong demo or GRAPH archive')
    require(not report['skipped'] and not survey['correlations']['competing_starts']
            and not survey['correlations']['conflicts'], 'Ambiguous GRAPH survey')
    require(sha((root / 'h/gbios.h').read_text(encoding='utf-8').encode()) == HELPERS['bios_header_sha256'],
            'Wrong GRAPH BIOS declarations')
    pointers = read_le_fixups(image)['pointers']
    sources, totals = sha256(), Counter()
    decoder = Cs(CS_ARCH_X86, CS_MODE_32)
    matches = sorted(report['matches'], key=lambda m: m['member']['ordinal'])
    for row, match in zip(display_members(history), matches, strict=True):
        info = match['member']
        member = archive[info['offset']:info['offset'] + info['size']]
        place, = match['placements']
        address = int(row['address'], 16)
        require(row['ordinal'] == info['ordinal'] and row['member'] == info['name']
                and sha(member) == row['member_sha256'] == match['sha256']
                and address == place['address'] and address - CODE_BASE == place['offset']
                and row['size'] == match['segment']['size'], 'Wrong GRAPH member or placement')
        start = address + RAW_BIAS
        linked = image[start:start + row['size']]
        entries, fixes, le = check_code(member, match['segment']['segment'], place, linked,
                                        row['references'], pointers)
        totals.update(members=1, code=len(linked), fixups=len(fixes), le=le)
        source = (root / 'c' / (row['member'][:-1] + '.c')).read_text(encoding='utf-8')
        sources.update(source.encode())
        if row['ordinal'] == 51:
            # _ValidMode is the first public. The instruction is a C shift
            # in the later source, so it needs a separate matching decision.
            ins = list(decoder.disasm(linked[:74], 0))
            require(start + 0x24 == 0x9775a and 0 in entries and 74 in entries
                    and sum(i.size for i in ins) == 74
                    and [(i.address, bytes(i.bytes)) for i in ins if i.mnemonic == 'shl'] == [(0x24, MODE_SHIFT)]
                    and all(f.offset >= 0x26 or f.offset + 4 <= 0x24 for f in fixes)
                    and 'mode_test = 1L << mode;' in source, 'Changed GRAPH mode shift')
            totals.update(matching_shift=len(MODE_SHIFT))
        for pos, helper, *lines in DISPLAY_SERVICES[row['ordinal']][1]:
            body = sites[start + pos][3]
            end = pos + len(body)
            require(linked[pos:end] == body and all(f.offset >= end or f.offset + 4 <= pos for f in fixes),
                    'Changed or relocated GRAPH helper')
            entry = max(offset for offset in entries if offset <= pos)
            ins = list(decoder.disasm(linked[entry:end], entry))
            require(len(ins) >= 3 and ins[-3].address == pos and ins[-1].address + ins[-1].size == end,
                    'GRAPH helper crosses an instruction boundary')
            if not lines:
                # The upstream call is commented out. Check the live code
                # in the earlier member, including both signed range tests.
                require((row['ordinal'], pos, helper) == (50, 0x304, 'VideoInt')
                        and linked[pos-14:pos] == bytes.fromhex('b8 ff120000 bb 80000000 30ed 31d2')
                        and linked[end:end+17] == bytes.fromhex('663d 0200 7c10 663d 3100 7f0a b8 0c000000'),
                        'Changed Cirrus BIOS call')
            for line in lines:
                require(helper + '(' in source.splitlines()[line - 1].split('//')[0], 'Missing GRAPH call')
            totals.update(helpers=1, assembly=len(body))
    require(sources.hexdigest() == SOURCES, 'Wrong GRAPH sources')
    return dict(totals)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('demo', 'archive', 'survey', 'open_watcom'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(verify(args.demo.read_bytes(), args.archive.read_bytes(), read(args.survey),
                 args.open_watcom / 'bld/graphlib'))
