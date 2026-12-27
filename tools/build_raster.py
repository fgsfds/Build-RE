"""Assemble Build's writable rasterizer as one relocatable OMF module."""
from pathlib import Path
import subprocess

from link_omf import INPUTS, link_section, load_module, omf_key
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object

SOURCE = 'src/build/raster.asm'
MEMBER = 'e119cf78228711ecc9b7a9480f3f2ff37f5a0a9ae13d47d588f9049db7f55090'


def placement(manifest, target):
    rows = [row for row in manifest['targets'][target] if row['sha256'] == MEMBER]
    if len(rows) != 1 or rows[0]['section'] != 1 or rows[0]['object'] not in (1, 2):
        raise ValueError('Expected one rasterizer CODE section in ' + target)
    return rows[0]


def assemble(nasm, scratch):
    source = Path(__file__).resolve().parents[1] / SOURCE
    obj, listing = scratch / 'raster.obj', scratch / 'raster.lst'
    subprocess.run([nasm, '-Werror', '-f', 'obj', '-o', obj, '-l', listing, source], check=True)
    blob = obj.read_bytes()
    module = (*read_object(blob), read_externals(blob), read_fixups(blob))
    return module, listing


def absolute_operands(module):
    """Compare symbolic operands even if two imports resolve to one address."""
    sections, _, externals, fixups = module
    operands = {}
    for fixup in fixups:
        method, index = fixup.target
        if (fixup.segment != 1 or fixup.location != 9 or fixup.width != 4
                or fixup.frame not in (fixup.target, (5, None))
                or not (method == 2 or (method, index) == (0, 1))):
            raise ValueError('Unexpected rasterizer fixup')
        if fixup.relative:
            # The period assembler leaves local near branches for the linker.
            # NASM folds them. The complete linked CODE comparison checks both.
            if method != 0:
                raise ValueError('Unexpected external rasterizer branch')
            continue
        site = fixup.offset
        data = sections[1]['data'][site:site+4]
        if len(data) != 4 or site in operands:
            raise ValueError('Invalid rasterizer operand site')
        symbol = externals[index] if method == 2 else '@segment:CODE'
        addend = int.from_bytes(data, 'little') + fixup.displacement
        operands[site] = (symbol, addend & 0xffffffff)
    return operands


def bind(module, manifest, target, objects, replacements):
    row = placement(manifest, target)
    key = omf_key(row)
    if key in replacements:
        raise ValueError('Duplicate rasterizer replacement')
    path = INPUTS / 'omf' / manifest['inputs'][MEMBER]['file']
    original = load_module(path, MEMBER)
    sections, publics, externals, _ = module
    if (len(sections) != 2 or sections[1]['name'] != 'CODE' or sections[1]['cls'] != 'CODE'
            or sorted(publics) != sorted(original[1])
            or sorted(externals[1:]) != sorted(original[2][1:])):
        raise ValueError('Rasterizer segment or symbol mismatch')
    if absolute_operands(module) != absolute_operands(original):
        raise ValueError('Rasterizer symbolic operand mismatch')
    payload, linked = link_section(row, module, objects)
    if (payload, linked) != link_section(row, original, objects):
        raise ValueError('Rasterizer CODE or LE record mismatch in ' + target)
    records = tuple((site - row['address'], *record) for site, record in linked.items())
    replacements[key] = (payload, records)
