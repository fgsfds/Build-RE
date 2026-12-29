"""Bind the native-link report to the current EPB sources and build rules."""
from hashlib import sha256
import json
import re

import build_crt
from c_restoration import instruction_count, select_omf_section
from restoration_build import ROOT, DEFAULT_FLAGS, dependencies


CORE = ROOT / 'experiments/conventional/core'
REPORT = CORE / 'verified.json'
IMAGES = {'retail-1.0': 'retail', 'update': 'update'}


def object_names(image):
    text = (CORE / (image + '.lnk')).read_text()
    names = re.findall(r'^file ([a-z0-9_]{1,8})\.obj$', text, re.M)
    if not names or len(names) != len(set(names)):
        raise ValueError('Empty or duplicate WLINK inputs for ' + image)
    return names


def inputs(rows, staged):
    """Only changes to inputs used by the trial invalidate its measurements."""
    names = set(object_names('retail'))
    if names != set(object_names('update')):
        raise ValueError('Native trial requires the same members in both orders')
    paths = {CORE / name for name in ('build.bat', 'build.ps1', 'tools.json', 'makefile',
                                      'retail.lnk', 'update.lnk')}
    flags = {}
    for name in names:
        if name in build_crt.SOURCES:
            wrapper = CORE / (name + '.asm')
            paths.add(wrapper)
            for inc in re.findall(r'^include (\w+\.inc)$', wrapper.read_text(), re.M | re.I):
                paths.add(CORE / inc if (CORE / inc).is_file() else ROOT / 'src/runtime' / inc)
        else:
            unit = rows[name]
            flags[name] = unit.get('flags', DEFAULT_FLAGS)
            source = ROOT / 'src' / (unit['source'] + '.c')
            paths.update(ROOT / path for path in dependencies(source, staged))
    return paths, flags


def input_digest(paths, flags):
    files = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
             for p in paths}
    return sha256(json.dumps([files, flags], sort_keys=True).encode()).hexdigest()


def coverage(rows, staged, manifest, runtime_counts):
    report = json.loads(REPORT.read_bytes())
    units = {row['name']: row for row in rows}
    if input_digest(*inputs(units, staged)) != report['inputs_sha256']:
        raise ValueError('Native core inputs changed. Repeat both clean WMAKE links and verify them.')
    result = {}
    for target, image in IMAGES.items():
        addresses = []
        instructions = size = 0
        for name in object_names(image):
            if name in build_crt.SOURCES:
                row = build_crt.placement(manifest, target, name)
                instructions += runtime_counts[name]['assembly']
            else:
                placement = units[name]['targets'][target]
                row = select_omf_section(placement, manifest['targets'][target])
                instructions += instruction_count(placement, row['size'])
            addresses.append(row['address'])
            size += row['size']
        trial = report['images'][image]
        if (addresses != sorted(set(addresses)) or trial['modules'] != len(addresses)
                or size != trial['code_bytes'] or not trial['le_records']
                or not re.fullmatch('[0-9a-f]{64}', trial['sha256'])):
            raise ValueError('Invalid native link evidence for ' + target)
        result[target] = instructions
    return result
