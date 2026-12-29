"""Bind the native-link report to the current EPB sources and build rules."""
from hashlib import sha256
import json
import re

import build_audio
import build_crt
import gravis_entries
from c_restoration import instruction_count, select_omf_section
from restoration_build import ROOT, DEFAULT_FLAGS, dependencies


CORE = ROOT / 'experiments/conventional/core'
REPORT = CORE / 'verified.json'
IMAGES = {'retail-1.0': 'retail', 'update': 'update'}
BUILD_MEMBERS = ('engine', 'cache1d', 'mmulti')
MACT_MEMBERS = ('debug', 'tlibdos', 'zone', 'vidmsdos', 'tokenlib', 'scriplib', 'rgb',
                'file_lib', 'control')
CRT_STATE = ('crwd386', '_8087386', 'fpucw')
GF_ASSEMBLY = set(build_audio.GRAVIS) | set(gravis_entries.MEMBERS)


def link_inputs(text):
    """Map staged basenames to providers in explicit response file order."""
    providers = {}
    for line in text.splitlines():
        if not re.match(r'^\s*file\b', line, re.I):
            continue
        match = re.fullmatch(
            r'file (?:([a-z0-9_]{1,8})\.obj|((?:audio|mact)\.lib)\(([a-z0-9_]{1,8})\))', line)
        if not match:
            raise ValueError('Unsupported WLINK input ' + line)
        direct, archive, member = match.groups()
        name = direct or member
        if name in providers:
            raise ValueError('Duplicate WLINK input ' + name)
        providers[name] = archive or name + '.obj'
    if not providers:
        raise ValueError('Empty WLINK inputs')
    return providers


def providers(image):
    return link_inputs((CORE / (image + '.lnk')).read_text())


def object_names(image):
    return list(providers(image))


def unit_name(name):
    # WLIB records the C basename from THEADR, not the production /fo name.
    return 'llman' if name == 'll_man' else name


def inputs(rows, staged):
    """Only changes to inputs used by the trial invalidate its measurements."""
    names = providers('retail')
    update = providers('update')
    if names != update:
        raise ValueError('Native trial requires the same inputs and providers in both orders')
    for archive in ('audio.lib', 'mact.lib'):
        members = [n for n in names if names[n] == archive]
        if not members or members != [n for n in update if update[n] == archive]:
            raise ValueError('Inconsistent WLIB member order for ' + archive)
        if archive == 'mact.lib' and members != [n for n in MACT_MEMBERS if n in names]:
            raise ValueError('Wrong MACT provider or order')
    for target in IMAGES:
        order = [rows[n]['targets'][target]['address'] for n in MACT_MEMBERS]
        if order != sorted(set(order)):
            raise ValueError('MACT order differs from ' + target)
    paths = {CORE / name for name in ('build.bat', 'build.ps1', 'tools.json', 'makefile',
                                      'retail.lnk', 'update.lnk', 'mact.lbc')}
    flags = {}
    # Fingerprint unselected library sources without awarding link coverage.
    for name in dict.fromkeys((*names, *MACT_MEMBERS)):
        if name in CRT_STATE:
            paths.add(CORE / (name + ('.c' if name == 'fpucw' else '.asm')))
            if name == '_8087386':
                paths.add(CORE / 'rtseg.inc')
        elif name in GF_ASSEMBLY:
            audio = ROOT / 'src/audio'
            paths.add(audio / (name + '.asm'))
            if name in gravis_entries.MEMBERS:
                paths.add(audio / 'gfentry.inc')
            else:
                paths.update((audio / 'gf1omf.inc', audio.parent / 'regreg.inc'))
                if name != 'gf1ainit':
                    paths.add(audio / 'gfports.inc')
        elif name in build_crt.SOURCES:
            wrapper = CORE / (name + '.asm')
            paths.add(wrapper)
            for inc in re.findall(r'^[ \t]*include (\w+\.inc)$', wrapper.read_text(), re.M | re.I):
                paths.add(CORE / inc if (CORE / inc).is_file() else ROOT / 'src/runtime' / inc)
        else:
            unit = rows[unit_name(name)]
            flags[name] = unit.get('flags', DEFAULT_FLAGS)
            source = ROOT / 'src' / (unit['source'] + '.c')
            paths.update(ROOT / path for path in dependencies(source, staged))
    # These independently built members share the WMAKE stage but have
    # no WLINK provider or instruction credit in either executable.
    for name in BUILD_MEMBERS:
        if name == 'engine':
            source = CORE.parent / 'engine' / 'engine.c'
        else:
            source = ROOT / 'src' / (rows[name]['source'] + '.c')
        paths.update(ROOT / path for path in dependencies(source, staged))
    return paths, flags


def input_digest(paths, flags):
    files = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
             for p in paths}
    return sha256(json.dumps([files, flags], sort_keys=True).encode()).hexdigest()


def source_measure(placement, target, manifest, listings):
    """Count the original instructions, including any audited inline sites once."""
    if 'omf' in placement:
        row = select_omf_section(placement, manifest['targets'][target])
        return row['address'], row['size'], instruction_count(placement, row['size'])
    # Game and split runtime units have NASM controls instead of an original
    # OMF. Some share a source name. Only a whole, qualified replacement
    # at this exact address contributes its listing's instruction bytes.
    address = placement['address']
    key = (target, placement['source'], address)
    if key not in listings:
        raise ValueError('Missing qualified native link control for ' + repr(key))
    size, count = listings[key]
    if not 0 < count <= size or ('instruction_ranges' in placement and
                                 instruction_count(placement, size) != count):
        raise ValueError('Invalid native link instruction count for ' + repr(key))
    return address, size, count


def coverage(rows, staged, manifest, runtime_counts, listings, audio_counts):
    report = json.loads(REPORT.read_bytes())
    units = {row['name']: row for row in rows}
    if input_digest(*inputs(units, staged)) != report['inputs_sha256']:
        raise ValueError('Native core inputs changed. Repeat both clean WMAKE links and verify them.')
    result = {}
    for target, image in IMAGES.items():
        addresses, data_addresses, initializers = [], [], []
        state = []
        instructions = size = 0
        for name in object_names(image):
            if name in CRT_STATE:
                state.append(name)
                # CRWD's default FPE handler is one RET inside a larger
                # production control. Leave it out of instruction credit.
                size += int(name == 'crwd386')
                continue
            if name in gravis_entries.MEMBERS:
                initializers.append(name)
                continue
            if name in build_audio.GRAVIS:
                row, = [r for r in manifest['targets'][target] if r['sha256'] == build_audio.GRAVIS[name]]
                address, extent, count = row['address'], row['size'], audio_counts[name]['assembly']
            elif name in build_crt.SOURCES:
                row = build_crt.placement(manifest, target, name)
                address, extent, count = row['address'], row['size'], runtime_counts[name]['assembly']
            else:
                placement = units[unit_name(name)]['targets'][target]
                if placement.get('data_only'):
                    data_addresses.append(select_omf_section(placement, manifest['targets'][target])['address'])
                    continue
                address, extent, count = source_measure(placement, target, manifest, listings)
            addresses.append(address)
            size += extent
            instructions += count
        trial = report['images'][image]
        if (addresses != sorted(set(addresses)) or data_addresses != sorted(set(data_addresses))
                or initializers != [n for n in gravis_entries.MEMBERS if n in initializers]
                or tuple(state) != CRT_STATE
                or trial['modules'] != len(addresses) + len(data_addresses) + len(initializers) + len(state)
                or size != trial['code_bytes'] or not trial['le_records']
                or not re.fullmatch('[0-9a-f]{64}', trial['sha256'])):
            raise ValueError('Invalid native link evidence for ' + target)
        result[target] = instructions
    return result
