"""Named complete ASCIIZ operands and exactly four-character comparison fields."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / 'inputs' / 'remaining-literals.json'
INVENTORY = {
    'asciiz': (66, 673, 'remaining_literals.s', 'LITERAL_FIELD', 'remaining_literal_fields',
               '2e762f263e9ddae8d7bb4675a31286c827e5c0fb91a4dbcbd603c3f22796f3b1',
               ('e679619c74420588abaefeea427a4227aaa8ccaed6291db5f1530427f9e7b294',
                '947ece2b94fc722e4491ad5adcae6bd9d80bd5182a33b3ea14f272ab31c17247',
                '13e1ca26658721e62892646df4d8f70d7a32b9e31d959ccfe2787b460b11c8b7')),
    'fixed': (6, 27, 'fixed_text_signatures.s', 'SIGNATURE_FIELD', 'fixed_text_signature_fields',
              '59c471039376252d22d3dc117f0f3f2fc9dda6e87eec8a1e1af521a30bfb0173',
              ('a5cad5a1b623784769ea381bb9a73c656fa993fa8e9ad299e2259f9751d19052',
               'a84b732f2825d6105c09f9c2946c350d9cb5fc63119bc6875512c0c2eec560a4',
               'a08fabd37607e5684faa246498e0eecaa13b76b8be8e4bd6ad78c66850d6b99a')),
}
SEMANTIC_SHA256 = {'asciiz': '8d471d2a5ae9a9464c9fbe0b44c123325a4b1aaedbf5dba71d20e58b8b17e508',
                   'fixed': 'a25a36d47d0170d0554c56d2722a3c2b6b8c4d0b97441f3432b7d601e29e05d1'}


@dataclass(frozen=True)
class Literal:
    source: str
    origin: int
    selector: int
    selector_name: str
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin, **{self.selector_name: self.selector})


@lru_cache(maxsize=6)
def default_literals(release, bank):
    return literals(release, bank, json.loads(CATALOG.read_text(encoding='ascii')))


def literals(release, bank, catalog=None):
    require(release in RELEASES and bank in INVENTORY, 'Unknown literal release/bank')
    if catalog is None:
        return default_literals(release, bank)
    keys(catalog, ('format_version', 'asciiz', 'fixed'))
    require(catalog['format_version'] == 1, 'Invalid literal catalog version')
    count, size, source, selector_name, _, text_pin, origin_pins = INVENTORY[bank]
    records = catalog[bank]
    require(isinstance(records, list) and len(records) == count, 'Literal inventory differs')
    result, labels, semantic = [], set(), []
    for index, field in enumerate(records):
        keys(field, ('field', 'label', 'owner', 'text', 'consumers', 'releases'))
        label, owner, text, consumers = (field[name] for name in ('label', 'owner', 'text', 'consumers'))
        require(type(field['field']) is int and field['field'] == index and isinstance(label, str) and
                re.fullmatch(r'[a-z][a-z0-9_]*', label) and label not in labels and isinstance(owner, str) and
                re.fullmatch(r'[A-Za-z0-9_.]+', owner), 'Literal identity/owner differs')
        require(isinstance(text, str) and text and all(32 <= ord(c) < 127 or c in '\t\n\r' for c in text) and
                (bank != 'fixed' or len(text) == 4 and all(32 <= ord(c) < 127 for c in text)),
                'Literal must be complete ASCII text with the proved termination/width')
        require(isinstance(consumers, list) and consumers and all(isinstance(c, str) and
                re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', c) for c in consumers) and consumers == sorted(set(consumers)),
                'Invalid literal consumer inventory')
        if bank == 'fixed':
            require(consumers == (['strnicmp_'] if index in (1, 2, 3) else ['strncmp_']),
                    'Fixed-width fields need the proved four-byte comparison')
        labels.add(label)
        semantic.append((index, label, owner, text, consumers))
        keys(field['releases'], RELEASES)
        placement = field['releases'][release]
        keys(placement, ('offset', 'size', 'sha256', 'consumers'))
        actual_consumers = ['_strnicmp_'] if bank == 'fixed' and index in (1, 2, 3) and release == 'exhumed-eu-retail' else consumers
        require(placement['consumers'] == actual_consumers, 'Literal release-specific consumer differs')
        origin = placement['offset']
        body = text.encode('ascii') + (b'\0' if bank == 'asciiz' or index in (1, 2, 3) else b'')
        require(type(origin) is int and 0 < origin < 65536 and
                (len(body), sha256(body).hexdigest()) == (placement['size'], placement['sha256']),
                'Literal field failed its original placement/hash pin')
        result.append(Literal(source, origin, index, selector_name, body))
    require(sum(len(field.body) for field in result) == size and
            sha256(b''.join(field.body for field in result)).hexdigest() == text_pin and
            sha256(pack(f'<{count}I', *(field.origin for field in result))).hexdigest() == origin_pins[RELEASES.index(release)],
            'Literal text/order/placement differs from independent original inventory')
    require(sha256(json.dumps(semantic, separators=(',', ':'), ensure_ascii=True).encode('ascii')).hexdigest() ==
            SEMANTIC_SHA256[bank], 'Literal semantic declarations differ from reviewed evidence')
    end = 0
    for field in sorted(result, key=lambda field: field.origin):
        require(field.origin >= end, 'Literal fields overlap')
        end = field.origin + len(field.body)
    return tuple(result)


def verify_fields(span, row, code=None):
    bank = next((bank for bank, spec in INVENTORY.items() if spec[4] == row['kind']), None)
    require(bank is not None, 'Unknown literal field kind')
    selector = row.get('field')
    require(type(selector) is int and 0 <= selector < INVENTORY[bank][0], 'Unknown literal field selector')
    model = literals(row.get('release'), bank)[selector]
    expected = dict(offset=0, size=len(model.body), kind=row['kind'], release=row['release'], field=selector)
    require(span.get('object') == 3 and span['source'] == model.source and
            span.get('object_relative_offset', span['offset']) == model.origin and span['size'] == len(model.body) and
            span.get('bindings') == model.bindings and row == expected and span.get('data_ranges') == [expected] and
            not span['relocations'] and (code is None or code == model.body),
            'Literal contents, placement, fixups or full-span classification differ')
