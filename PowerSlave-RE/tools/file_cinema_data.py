"""Consumer-bounded filename storage and named cinema palette pointers."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from struct import pack

from pointer_bank_data import RELEASES, keys, require

INPUTS = Path(__file__).resolve().parent / "inputs"
PALETTES = ('3454', '3452', '3449', '3445', 'set', '3448', '3446', 'hsc1',
            '2972', '2973', '2974', '2975', '2976', 'heli', '2978', 'terror')
SOURCES = dict(gtl_prefix_buffer='gtl_prefix_data.s', file_name_slots='file_names_data.s',
               cinema_palette_pointers='cinema_palette_pointers.s')
ORIGINS = dict(zip(RELEASES, ((48876, 48112, 44319), (48436, 47672, 43887), (49368, 48604, 44831))))


@dataclass(frozen=True)
class Storage:
    source: str
    offset: int
    body: bytes
    bindings: dict
    relocations: list


@lru_cache(maxsize=9)
def storage(kind, release):
    require(kind in SOURCES and release in RELEASES, 'Unknown file/cinema storage')
    bindings, relocations = {}, []
    if kind == 'gtl_prefix_buffer':
        catalog = json.loads((INPUTS / 'gtl-prefix.json').read_text(encoding='ascii'))
        keys(catalog, ('format_version', 'owner', 'symbol', 'element_type', 'count', 'initial_text', 'releases'))
        require({key: value for key, value in catalog.items() if key != 'releases'} ==
                dict(format_version=1, owner='ailxmidi.c', symbol='_GTL_prefix', element_type='char', count=128,
                     initial_text='SAMPLE'), 'GTL prefix declaration differs')
        placement = catalog['releases'][release]
        keys(placement, ('offset', 'size', 'sha256'))
        body, index = b'SAMPLE\0' + bytes(121), 0
    else:
        catalog = json.loads((INPUTS / 'file-cinema.json').read_text(encoding='ascii'))
        keys(catalog, ('format_version', 'files', 'cinema', 'releases'))
        require(catalog['format_version'] == 1 and catalog['files'] ==
                dict(owner='file_lib.c', symbol='_FileNames', count=20, element_size=4,
                     pointer_target='ASCIIZ file name', initializer='null'), 'File slot declaration differs')
        names = tuple('cinema_palette_' + name for name in PALETTES)
        require(catalog['cinema'] == dict(owner='paul.c', symbol='_cinpalfname', count=16, element_size=4,
                pointer_target='Object 3 ASCIIZ palette name',
                slots=[dict(slot=i, symbol=name, text=palette + '.pal') for i, (name, palette) in enumerate(zip(names, PALETTES))]),
                'Cinema palette declaration differs')
        keys(catalog['releases'][release], ('files', 'cinema'))
        if kind == 'file_name_slots':
            placement = catalog['releases'][release]['files']
            keys(placement, ('offset', 'size', 'sha256'))
            body, index = pack('<20I', *([0] * 20)), 1
        else:
            placement = catalog['releases'][release]['cinema']
            keys(placement, ('offset', 'size', 'sha256', 'relocations', 'aliases', 'targets'))
            keys(placement['targets'], names)
            targets = [placement['targets'][name] for name in names]
            require(all(type(value) is int and 0 < value < 65536 for value in targets) and len(set(targets)) == 16
                    and placement['aliases'] == [], 'Cinema target addresses differ')
            body, index = pack('<16I', *targets), 2
            bindings = dict(zip(names, targets))
            relocations = [[4 * i, 7, 0, 3, target, (placement['offset'] + 4 * i) // 4096]
                           for i, target in enumerate(targets)]
            require(placement['relocations'] == relocations, 'Cinema relocation descriptors differ')
    keys(catalog['releases'], RELEASES)
    require(placement['offset'] == ORIGINS[release][index] and
            (len(body), sha256(body).hexdigest()) == (placement['size'], placement['sha256']),
            'File/cinema storage failed original placement/pin')
    return Storage(SOURCES[kind], placement['offset'], body, dict(CODE_ORG=placement['offset'], **bindings), relocations)


def verify_storage(span, row, code=None):
    model = storage(row['kind'], row.get('release'))
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset', span['offset']) == model.offset and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == dict(offset=0, size=len(model.body), kind=row['kind'], release=row['release'])
            and span.get('data_ranges') == [row] and (code is None or code == model.body),
            'File/cinema storage placement or fields differ')
    require([reloc[:5] for reloc in span['relocations']] == [reloc[:5] for reloc in model.relocations],
            'File/cinema relocation operands differ')
