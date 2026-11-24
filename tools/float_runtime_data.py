"""Typed x87 state, IEEE binary64 limits and named Watcom callback defaults."""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

from pointer_bank_data import RELEASES,require

MY87_FIELDS = (('control','u16',2),('status','u16',2),('tags','u16',2),
               ('iptr','u32',2),('dataptr','u32',2),('fpstack','extended80',8),
               ('fptemp','extended80',1),('precrtn','code_ptr32',1))
ORIGINS = dict(zip(RELEASES,((53216,53340,53344,25760,25768,53200,53348,53360),
                            (52784,52908,52912,25532,25540,52764,52916,52928,52780),
                            (53708,53832,53836,26316,26324,53692,53840,53852))))
TARGETS = dict(zip(RELEASES,((424568,439533),(426149,442915),(419432,434397))))
BYTE_PINS = dict(zip(RELEASES,('1d2b3680fa914752cb17dc39d77754dd0431ee096879b68149426459a87e6c43',
    '004240f15707dc0a378869563c2bff6992b21095782768db0603bb08cc13cbb5',
    'e0951a6f40d2feff3fb8a1d81c4cd9dbde254379de0cd5983bc93f1b9973417c')))
ORIGIN_PINS = dict(zip(RELEASES,('0b62b2c36f9aecc7544103f419bd973a9cdd82e758e9923e29b6d8ce9ba99fca',
    'ffdf30e5b9967d7f02cd11cc5e100885a82042f6ab0ca9ffa9d8fad9bfa0acaa',
    'fe1f409007db55c6510e3bac62545cddc4308f5cc60dfa4de93d499d2c59091a')))


@dataclass(frozen=True)
class FloatGroup:
    origin: int
    selector: int
    body: bytes
    targets: dict

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,WATCOM_FLOAT_GROUP=self.selector,**self.targets)

    @property
    def relocations(self):
        if not self.targets:
            return []
        target = next(iter(self.targets.values()))
        return [[site,7,16,1,target,(self.origin+site)//4096] for site in (0,4)]


def binary64_limits():
    fraction_bits,exponent_bits = 52,11
    infinity = ((1 << exponent_bits)-1) << fraction_bits
    sign = 1 << (fraction_bits+exponent_bits)
    largest_finite = infinity-1
    return infinity,sign|infinity,largest_finite,sign|largest_finite


def saved_x87_area():
    zero = {'u16':pack('<H',0),'u32':pack('<I',0),'code_ptr32':pack('<I',0),
            'extended80':pack('<QH',0,0)}
    return b''.join(zero[kind]*count for _,kind,count in MY87_FIELDS)


def float_groups(release):
    require(release in RELEASES,'Unknown floating-runtime release')
    infinity,negative_infinity,largest_finite,negative_largest = binary64_limits()
    control_word = (1 << 12) | (2 << 8) | ((1 << 7)-1)  # Affine, nearest, 53-bit, masks/fixed bit.
    no_support,do_nothing = TARGETS[release]
    bodies = [saved_x87_area(),pack('<BB',0,0),pack('<H',control_word),pack('<Q',infinity),
              pack('<4Q',infinity,negative_infinity,largest_finite,negative_largest),
              pack('<2I',no_support,no_support),pack('<2I',do_nothing,do_nothing),pack('<i',17)]
    if release == 'exhumed-eu-retail':
        bodies.append(pack('<I',0))
    result = tuple(FloatGroup(origin,i,body,{'_no_support_loaded_':no_support} if i == 5 else
                              {'_do_nothing_':do_nothing} if i == 6 else {})
                   for i,(origin,body) in enumerate(zip(ORIGINS[release],bodies)))
    require(len(result) == (9 if release == 'exhumed-eu-retail' else 8) and
            [len(g.body) for g in result] == ([122,2,2,8,32,8,8,4]+([4] if len(result) == 9 else [])) and
            sha256(b''.join(g.body for g in result)).hexdigest() == BYTE_PINS[release] and
            sha256(pack(f'<{len(result)}I',*(g.origin for g in result))).hexdigest() == ORIGIN_PINS[release],
            'Floating-runtime fields/order/placement differ from independent original inventory')
    return result


def verify_fields(span,row,code=None):
    selector = row.get('group')
    models = float_groups(row.get('release'))
    require(type(selector) is int and 0 <= selector < len(models),'Unknown floating-runtime selector')
    model = models[selector]
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=len(model.body),kind='watcom_float_runtime_fields',release=row['release'],group=selector)
    require(span.get('object') == 3 and span['source'] == 'watcom_float_runtime_data.s' and origin == model.origin and
            span['size'] == len(model.body) and span.get('bindings') == model.bindings and row == expected and
            span.get('data_ranges') == [expected] and (code is None or code == model.body),
            'Floating-runtime values, placement, bindings or data classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [record[:5]+[record[5]+delta//4096] for record in model.relocations]
    require(span['relocations'] == expected_relocations,'Floating-runtime needs its exact original six-field descriptors')
