"""Shared NASM assembly and OMF inspection for complete library members."""
from pathlib import Path
import subprocess

from omf_fixups import read_externals, read_fixups
from omf_sections import read_object


def assemble(nasm, scratch, sources):
    scratch = Path(scratch).resolve()
    modules = {}
    for name, relative in sources.items():
        source = Path(__file__).resolve().parents[1] / relative
        obj, listing = scratch / (name + '.obj'), scratch / (name + '.lst')
        subprocess.run([nasm, '-Werror', '-f', 'obj', '-o', obj, '-l', listing, source.name],
                       cwd=source.parent, check=True)
        modules[name] = obj.read_bytes(), listing
    return modules


def inspect_module(blob):
    sections, entries, layout = read_object(blob, include_locals=True, with_layout=True)
    # Keep both symbol sets. Changing a public to a local can break native links
    # even when every instruction and resolved operand is identical.
    publics = read_object(blob)[1]
    return (sections, entries, read_externals(blob), read_fixups(blob)), publics, layout
