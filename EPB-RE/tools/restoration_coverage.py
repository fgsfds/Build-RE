"""Audit linked EPB source instructions, C/inline risk, tables and opaque CODE spans."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

import build_audio
import build_crt
import build_epb
import build_raster
import core_link
from c_restoration import registrations, select_section, select_omf_section, instruction_count
from link_omf import omf_key
from omf_sections import read_object
from restoration_build import ROOT, TOOLS, digest, dependencies, staged_sources, load_units
from inline_audit import has_inline, validate_inline_audit

DATA = {'db','dw','dd','dq','dt','do','dy','dz','incbin','resb','resw','resd','resq'}


# Hand-written helpers matched to the Build and AudioLib sources.
# Count only sites that passed the complete source, code and operand audit.
RETAINED_INLINE = {
    'src/audio/awe32.c:SetES', 'src/audio/awe32.c:RestoreES',
    'src/audio/irq.c:fixebp',
    'src/audio/sndscape.c:GetStack', 'src/audio/sndscape.c:SetStack',
    'src/audio/al_intr.h:DisableInterrupts', 'src/audio/al_intr.h:RestoreInterrupts',
    'src/build/mmulti.c:longcall', 'src/build/mmulti.c:copybuf',
    'src/build/cache1d.c:copybuf', 'src/build/cache1d.c:copybufbyte',
    'src/build/cache1d.c:clearbuf', 'src/build/cache1d.c:mulscale32',
    'src/build/cache1d.c:setvmode',
    'src/game/actabs.h:klabs', 'src/game/actsign.h:ksgn',
    'src/game/actmath.h:mulscale10',
    'src/game/mul9.h:mulscale9', 'src/game/printchr.h:printchrasm',
    'src/game/actmath.h:mulscale14', 'src/game/actmul.h:mulscale16',
    'src/game/actmath.h:divscale17', 'src/game/actmath.h:dmulscale8',
    'src/game/actshift.h:mulscale', 'src/game/mapmath.h:dmulscale16',
    'src/game/mapmath.h:limitrate', 'src/game/mapclear.h:clearbufbyte',
    'src/game/conload.h:clearbuf', 'src/game/mapcopy.h:clearbuf', 'src/game/copybyte.h:copybufbyte',
    'src/game/actscale.h:scale', 'src/game/viewmath.h:mulscale28',
    'src/game/viewmath.h:divscale16', 'src/game/roomdiv.h:divscale22',
    'src/game/gameloop.c:sgn',
    'src/game/session.c:setvmode', 'src/game/snddiv.h:divscale14',
    'src/runtime/chk8087.c:save_state', 'src/runtime/chk8087.c:restore_state',
    'src/runtime/chk8087.c:probe_control',
}


def listing_counts(text, size, *, tasm=False, fill_alignment=False, emulator=False):
    rows = []
    for line in text.splitlines():
        match = re.match(r'^\s*\d+ ([0-9A-F]{8}) ', line)
        if match:
            address = int(match[1], 16)
            source = line[40:].strip()
            if source:
                rows.append((address, source))
    counts = Counter()
    for index, (address, source) in enumerate(rows):
        end = rows[index+1][0] if index+1 < len(rows) else size
        if not 0 <= address <= end <= size:
            raise ValueError('Nonmonotonic NASM listing')
        code, _, comment = source.partition(';')
        tokens = code.lower().split()
        opcode = tokens[0] if tokens else ''
        if opcode == 'times':
            # The repeat count may be an expression such as 0x40 - ($ - $$).
            opcode = next((word for word in tokens[2:] if word in DATA), opcode)
        # Existing db annotations explicitly identify instruction encodings.
        instruction_db = opcode == 'db' and re.match(
            r'^(?:mov|lea|cmp|test|add|sub|sbb|xor|and|or|jmp|call|push|pop|nop|f[a-z]+)\b', comment.strip(), re.I)
        category = 'assembly' if opcode not in DATA or instruction_db else 'data_or_padding'
        if emulator and code.strip() in {'db op_%1', 'db op_%1 + 1', 'db 0x66',
                                         'db 0xc0 | (id_%2 << 3) | id_%3'}:
            # The rr macro emits the prefix, opcode and register ModR/M.
            category = 'assembly'
        if fill_alignment and opcode in ('nop', 'xchg') and comment.strip() == 'alignment':
            category = 'data_or_padding'
        if tasm:
            # NASM lists the expanded rr macro as one register instruction.
            # These TIMES forms in the rasterizer and audio modules are padding.
            if opcode == 'db' and code.startswith('db (op_%1)') and end-address == 2:
                category = 'assembly'
            elif opcode == 'times' and code.endswith((' nop', ' xchg ebx, ebx')):
                category = 'data_or_padding'
        counts[category] += end-address
    if sum(counts.values()) != size:
        raise ValueError('NASM listing does not account for complete section')
    return counts


def assemble_audit(nasm, scratch, source, bindings):
    output, listing = scratch/(source+'.bin'), scratch/(source+'.lst')
    subprocess.run([nasm, '-f','bin','-I',build_epb.SRC,*(f'-D{k}={v}' for k,v in bindings.items()),
                    '-l',listing,ROOT/'src'/(source+'.asm'),'-o',output],check=True)
    return listing_counts(listing.read_text(), output.stat().st_size)


def omf_counts(placement, size, inline=False, audited_inline_bytes=None):
    instructions = instruction_count(placement, size)
    result = Counter(data_or_padding=size-instructions)
    if audited_inline_bytes is not None:
        if not inline or type(audited_inline_bytes) is not int or not 0 < audited_inline_bytes <= instructions:
            raise ValueError('Invalid validated inline assembly count')
        result['authored_inline_assembly'] = audited_inline_bytes
        result['c'] = instructions-audited_inline_bytes
    elif inline:
        result['inline_or_mixed_upper_bound'] = instructions
    else:
        result['c'] = instructions
    return result


def retained_counts(placement, attributed):
    """Split out retained helpers only after a complete inline audit."""
    kept = Counter()
    audited = attributed.get('authored_inline_assembly', 0)
    if not audited:
        return kept
    total = 0
    for span in placement['inline_assembly']['ranges']:
        size = len(bytes.fromhex(span['bytes']))
        total += size
        if span['declaration'] in RETAINED_INLINE:
            kept[span['declaration']] += size
    if total != audited:
        raise ValueError('Retained helper audit differs from inline attribution')
    return kept


def runtime_c_counts(row, placement, parts, build, inline):
    """Audit complete runtime CODE; preserve the NASM instruction/data totals."""
    if 'inline_assembly' in placement:
        from omf_fixups import read_externals, read_fixups
        blob = (Path(build)/(row['name']+'.obj')).read_bytes()
        compiled = (*read_object(blob, include_locals=True), read_externals(blob), read_fixups(blob))
        size = sum(parts.values())
        authored = validate_inline_audit(row, placement, compiled, size)
        result = omf_counts(placement, size, inline, authored)
        if result['data_or_padding'] != parts.get('data_or_padding', 0):
            raise ValueError('Runtime instruction/data ranges differ from the NASM baseline')
        return result
    result = Counter(data_or_padding=parts.get('data_or_padding', 0))
    result['inline_or_mixed_upper_bound' if inline else 'c'] = parts.get('assembly', 0)
    return result


def raster_audit(nasm, scratch, manifest, versions):
    module, listing = build_raster.assemble(nasm, scratch)
    parts = listing_counts(listing.read_text(), len(module[0][1]['data']), tasm=True)
    keys = {}
    for target, version in versions.items():
        replacements = {}
        build_raster.bind(module, manifest, target, version['objects'], replacements)
        keys[target], = replacements
    return keys, parts


def audio_counts(name, listing, size):
    if name in build_audio.GRAVIS:
        # Exclude initialized storage and the empty initializer boundaries.
        listing = listing[listing.rindex('segment _TEXT'):]
    return listing_counts(listing, size, tasm=True)


def audio_audit(nasm, scratch, manifest, versions):
    modules = build_audio.assemble(nasm, scratch)
    keys = {target: build_audio.bind(modules, manifest, target, version['objects'], {})[0]
            for target, version in versions.items()}
    counts = {}
    for name, (blob, listing) in modules.items():
        code = read_object(blob)[0][1]['data']
        counts[name] = audio_counts(name, listing.read_text(), len(code))
    return keys, counts


def runtime_audit(nasm, scratch, manifest, versions):
    modules = build_crt.assemble(nasm, scratch)
    keys = {}
    for target, version in versions.items():
        keys[target], _ = build_crt.bind(modules, manifest, target, version['objects'], {})
    counts = {}
    for name, (blob, listing) in modules.items():
        code = read_object(blob)[0][build_crt.code_section(name)]['data']
        text = listing.read_text()
        if name in ('dosinite', 'emu387', 'chipd32'):
            # Initialized DATA precedes the last switch to the CODE segment.
            text = text[text.rindex('segment _TEXT'):]
        counts[name] = listing_counts(text, len(code), fill_alignment=name in ('__stos', 'emu387'),
                                      emulator=name == 'emu387')
    return keys, counts


def audit(build=None):
    build = Path(build) if build is not None else ROOT/'work/restoration-build'
    runtime=json.loads((TOOLS/'inputs/runtime-layout.json').read_text())
    versions=json.loads((TOOLS/'inputs/versions.json').read_text())
    manifest=json.loads((TOOLS/'inputs/omf/layout.json').read_text())
    nasm=build_epb.bundled_nasm() if sys.platform=='win32' else 'nasm'
    rows=registrations(); modules={}; results={}; breakdown={}
    staged=staged_sources(load_units())
    with TemporaryDirectory(prefix='epb-attribution-') as directory:
        scratch=Path(directory)
        raster_keys, raster = raster_audit(nasm, scratch, manifest, versions)
        audio_keys, audio_counts = audio_audit(nasm, scratch, manifest, versions)
        runtime_keys, runtime_counts = runtime_audit(nasm, scratch, manifest, versions)
        listings = {}
        for target,version in versions.items():
            counts=Counter(); replacements={}; omf_replacements={}; omf_c_bytes=0
            precompiled=Counter()
            retained_inline = Counter()
            for row in rows:
                placement=row['targets'].get(target)
                if placement:
                    if 'omf' in placement:
                        section=select_omf_section(placement,manifest['targets'][target])
                        omf_replacements[omf_key(section)]=(row,placement)
                    else:
                        section=select_section(placement,runtime[target])
                        replacements[(section['source'],section['address'])]=(row,placement)
            code_sections = (s for s in runtime[target] if s.get('object',1) in (1,2))
            for section, parts in build_epb.assemble_sections(nasm, scratch, code_sections, assemble_audit):
                if sum(parts.values()) != section['size']:
                    raise ValueError('Runtime listing size differs: '+section['source'])
                replacement=replacements.get((section['source'],section['address']))
                if replacement:
                    row,placement=replacement
                    sources=dependencies(ROOT/'src'/(row['source']+'.c'), staged)
                    inline=any(has_inline((ROOT/path).read_text()) for path in sources)
                    attributed=runtime_c_counts(row,placement,parts,build,inline)
                    retained_inline.update(retained_counts(placement, attributed))
                    counts.update(attributed)
                    key = (target, section['source'], section['address'])
                    listings[key] = (section['size'], parts.get('assembly', 0))
                else:
                    counts.update(parts)
            hardware=assemble_audit(nasm,scratch,'hardware',
                {'DATA_BASE':version['hardwareBase'],'FPU_OFFSET':version['fpuOffset']})
            counts.update(hardware)
            for row in manifest['targets'][target]:
                if row['object'] not in (1,2):
                    continue
                if omf_key(row) == raster_keys[target]:
                    if omf_key(row) in omf_replacements:
                        raise ValueError('Duplicate rasterizer replacement')
                    counts.update(raster)
                    continue
                member = audio_keys[target].get(omf_key(row))
                if member:
                    if omf_key(row) in omf_replacements:
                        raise ValueError('Duplicate audio replacement for ' + member)
                    counts.update(audio_counts[member])
                    continue
                member = runtime_keys[target].get(omf_key(row))
                if member:
                    if omf_key(row) in omf_replacements:
                        raise ValueError('Duplicate runtime replacement for ' + member)
                    counts.update(runtime_counts[member])
                    continue
                entry=manifest['inputs'][row['sha256']]
                path=TOOLS/'inputs/omf'/entry['file']
                if path not in modules:
                    modules[path]=read_object(path.read_bytes())[0]
                if modules[path][row['section']]['cls']=='CODE':
                    replacement=omf_replacements.get(omf_key(row))
                    if replacement:
                        unit,placement=replacement
                        sources=dependencies(ROOT/'src'/(unit['source']+'.c'),staged)
                        inline=any(has_inline((ROOT/path).read_text()) for path in sources)
                        audited = None
                        if 'inline_assembly' in placement:
                            from omf_fixups import read_externals, read_fixups
                            blob=(build/(unit['name']+'.obj')).read_bytes()
                            compiled=(*read_object(blob,include_locals=True), read_externals(blob), read_fixups(blob))
                            audited=validate_inline_audit(unit,placement,compiled,row['size'],staged=staged)
                        attributed=omf_counts(placement,row['size'],inline,audited)
                        retained_inline.update(retained_counts(placement, attributed))
                        counts.update(attributed)
                        omf_c_bytes+=attributed['c']
                    else:
                        precompiled[entry['source']]+=row['size']
                else:
                    counts['data_or_padding']+=row['size']
            # The startup is an opaque historical object, not restored source C.
            precompiled['watcom-startup.obj']=sum(len(s.payload) for s in build_epb.link_startup(version))
            counts['opaque_code']=sum(precompiled.values())
            breakdown[target] = {'hardware': dict(hardware), 'raster': dict(raster),
                                 'audio_assembly': {name: parts['assembly']
                                                    for name, parts in audio_counts.items()},
                                 'runtime_assembly': {name: parts['assembly']
                                                      for name, parts in runtime_counts.items()},
                                 'retained_inline': dict(sorted(retained_inline.items())),
                                 'precompiled': dict(sorted(precompiled.items()))}
            assembly=counts['assembly']+counts['inline_or_mixed_upper_bound']+counts['authored_inline_assembly']
            source_code=assembly+counts['c']
            total=source_code+counts['opaque_code']
            results[target]=dict(counts, c_from_omf=omf_c_bytes, source_owned_instruction_bytes=source_code,
                code_and_opaque_bytes=total,
                assembly_percent_of_source_owned=round(100*assembly/source_code,6),
                assembly_percent_of_code_and_opaque=round(100*assembly/total,6),
                opaque_percent=round(100*counts['opaque_code']/total,6))
        linked = core_link.coverage(rows, staged, manifest, runtime_counts, listings, audio_counts)
        for target in breakdown:
            breakdown[target]['native_link'] = linked[target]
    return {'method':'NASM emitted instruction bytes; explicit db instruction annotations included; '
            'table/padding excluded; authored inline spans counted from pinned manual audits; '
            'unaudited mixed inline C conservatively charged in full; '
            'unreplaced historical CODE/startup objects remain opaque; restored OMF CODE uses explicit audited instruction ranges',
            'targets':results, 'breakdown':breakdown}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='inventory JSON (default: work/code-inventory.json unless checking)')
    parser.add_argument('--build',type=Path,default=ROOT/'work/restoration-build')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true',help='refresh README and current coverage snapshots')
    mode.add_argument('--check',action='store_true',help='fail on stale coverage snapshots without editing them')
    args=parser.parse_args()
    from restore import doctor
    build=args.build.resolve()
    try:
        doctor(build)
        result=audit(build)
        if args.write or args.check:
            from restoration_progress import sync_progress
            sync_progress(ROOT, build, result, write=args.write)
        if args.output or not args.check:
            output=args.output or ROOT/'work/code-inventory.json'
            output.parent.mkdir(parents=True,exist_ok=True)
            output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        if not (args.write or args.check):
            print(json.dumps(result,indent=2))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f'{error}\n')


if __name__=='__main__':
    main()
