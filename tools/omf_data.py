"""Proof for complete, relocation-free C data members of historical libraries."""
from dataclasses import dataclass
from hashlib import sha256

from le import PAGE
from omf_asm import inspect_module


@dataclass(frozen=True)
class DataMember:
    module: tuple
    publics: list
    layout: list
    bases: dict

    @classmethod
    def read(cls, path, original, rows):
        blob = path.read_bytes()
        if sha256(blob).hexdigest() != original['sha256']:
            raise ValueError('Unexpected data member ' + path.name)
        module, publics, layout = inspect_module(blob)
        sections, labels, imports, operands = module
        index = original['section']
        if (original['object'] != 3 or original['bindings'] or operands or imports != [None]
                or not publics or publics != labels or not 0 < index < len(sections)
                or sections[index]['cls'] != 'DATA' or not original['size']
                or len(sections[index]['data']) != original['size']):
            raise ValueError('Expected one complete, literal DATA contribution')

        # Infer each base from the original imports. A data-only object has
        # no internal fixups to pin its BSS or its unused public names.
        bases = {}
        names = set()
        for seg, offset, name in publics:
            if (name in names or not 0 < seg < len(sections)
                    or not 0 <= offset < len(sections[seg]['data'])):
                raise ValueError('Invalid data member definition')
            names.add(name)
            for row in rows:
                if name in row['bindings']:
                    owner, slot = row['bindings'][name]
                    base = (owner, slot - offset)
                    if bases.setdefault(seg, base) != base:
                        raise ValueError('Inconsistent data member bindings')
        for i, section in enumerate(sections[1:], 1):
            if not section['data']:
                continue
            if i != index and (section['cls'] != 'BSS' or any(section['data'])):
                raise ValueError('Unexpected extra data member section')
            if i not in bases or bases[i][0] != original['object']:
                raise ValueError('Unproven data member base')
        return cls(module, publics, layout, bases)

    def bind(self, blob, original, objects):
        module, publics, layout = inspect_module(blob)
        if (module, publics, layout) != (self.module, self.publics, self.layout):
            raise ValueError('Compiled DATA object differs from the complete original')
        sections = module[0]
        index = original['section']
        for i, (owner, offset) in self.bases.items():
            size, base, _, _, pages, _ = objects[owner - 1]
            end = offset + len(sections[i]['data'])
            if i == index:
                if base + offset != original['address'] or not 0 <= offset < end <= min(size, pages * PAGE):
                    raise ValueError('DATA binding differs from initialized placement')
            elif not pages * PAGE <= offset < end <= size:
                raise ValueError('Data member BSS is outside zero storage')
        return bytes(sections[index]['data']), ()
