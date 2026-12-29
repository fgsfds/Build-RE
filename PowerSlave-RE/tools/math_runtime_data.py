"""Typed initial values for the DOS Watcom floating-point runtime."""

from struct import pack
from dataclasses import dataclass
from hashlib import sha256

from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,((25408,25416),
    (24932,24940,24916,24924,24948,52932,25056,25704,53024,25194),(25964,25972))))
BYTE_PINS = dict(zip(RELEASES,('c4495ed2432c78a5acbf29b2774e35666e21556b7a39bc36899dc60febb0c09c',
    '4c24cc24a710eaa95ff94b7ce19ee71a3d2aaa79ad6616bf444690c8d10cd87f',
    'c4495ed2432c78a5acbf29b2774e35666e21556b7a39bc36899dc60febb0c09c')))
ORIGIN_PINS = dict(zip(RELEASES,('8c370b2e024cc75eb0e6cce3e8f1479ab4d368632169d9981ad5bfa36859b5b8',
    'cb2e2c0c6b60b548dcb0131755a489b858c2141cf7d70092a6a9e4494e7dfc62',
    '0688ba490e99342150821e2aaeddf018199f40ff3240c0f1bbf160cd55bc0ed4')))

NAN_INF_TEXT = (("infinity_text", "inf"), ("nan_text", "nan"))
FLOOR_CORRECTION = "-1.0"
FDIV_TOLERANCE = "1.0e-8"
LEADING_ZERO_LOWER = "-1.0"

FUNCTION_NAMES = (
    "acos", "asin", "sqrt", "exp", "cosh", "sinh", "pow", "acosh", "log2",
    "log", "log10", "atanh", "atan2", "ipow", "dpowi", "cos", "sin", "tan",
    "y0", "y1", "yn", "mod", "cotan",
)
ERROR_MESSAGES = (
    ("domain", "Domain error"), ("singularity", "Argument singularity"),
    ("overflow", "Overflow range error"), ("underflow", "Underflow range error"),
    ("total_loss", "Total loss of significance"),
    ("partial_loss", "Partial loss of significance"),
)
MATH_ERROR_SEPARATOR = " in "

GROUPS = (
    ("nan_inf", "CONST", "nan_inf_text", 8),
    ("floor", "CONST", "floor_negative_fraction_adjustment", 8),
    ("chipbug", "CONST", "fdiv_tolerance", 8),
    ("leadzero", "CONST", "leading_zero_lower_bound", 8),
    ("math2err", "CONST", "math_function_text", 108),
    ("math2err", "_DATA", "_MathFuncNames", 92),
    ("_matherr", "CONST", "math_error_message_text", 133),
    ("_matherr", "CONST2", "_Msgs", 28),
    ("_matherr", "_DATA", "__RWD_matherr", 4),
    ("_matherr", "ALIGNMENT", "math_error_text_alignment", 2),
)

def as_c_strings(strings):
    return b"".join(item.encode("ascii") + b"\0" for item in strings)


def string_offsets(strings):
    offset = 0
    for item in strings:
        yield offset
        offset += len(item.encode("ascii")) + 1


def pack_pointers(values):
    return b"".join(pack("<I", value) for value in values)


def initialized_group(group, bindings):
    if group == 0:
        return as_c_strings(value for _, value in NAN_INF_TEXT)
    if group == 1:
        return pack("<d", float(FLOOR_CORRECTION))
    if group == 2:
        return pack("<d", float(FDIV_TOLERANCE))
    if group == 3:
        return pack("<d", float(LEADING_ZERO_LOWER))
    if group == 4:
        return as_c_strings(FUNCTION_NAMES)
    if group == 5:
        return pack_pointers(bindings["MATH_FUNC_TEXT"] + offset
                                 for offset in string_offsets(FUNCTION_NAMES))
    if group == 6:
        return as_c_strings(text for _, text in ERROR_MESSAGES)
    if group == 7:
        return pack_pointers([0, *(bindings["MATH_ERROR_TEXT"] + offset for offset in
                                       string_offsets(text for _, text in ERROR_MESSAGES))])
    if group == 8:
        return pack("<I", bindings["__matherr"])
    if group == 9:
        return bytes((-bindings["CODE_ORG"]) & 3)
    raise ValueError("Unknown Watcom math runtime group")


@dataclass(frozen=True)
class MathFields:
    origin: int
    selector: int
    body: bytes
    targets: dict

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,WATCOM_MATH_GROUP=self.selector,**self.targets)

    @property
    def relocations(self):
        if self.selector == 5:
            operands = [(i*4,0,3,self.targets['MATH_FUNC_TEXT']+offset)
                        for i,offset in enumerate(string_offsets(FUNCTION_NAMES))]
        elif self.selector == 7:
            operands = [((i+1)*4,0,3,self.targets['MATH_ERROR_TEXT']+offset)
                        for i,offset in enumerate(string_offsets(text for _,text in ERROR_MESSAGES))]
        elif self.selector == 8:
            operands = [(0,16,1,self.targets['__matherr'])]
        else:
            operands = []
        return [[site,7,flags,obj,target,(self.origin+site)//4096] for site,flags,obj,target in operands]


def math_groups(release):
    require(release in RELEASES,'Unknown math-runtime release')
    result = []
    for selector,origin in enumerate(ORIGINS[release]):
        targets = ({'MATH_FUNC_TEXT':ORIGINS[release][4]} if selector == 5 else
                   {'MATH_ERROR_TEXT':ORIGINS[release][6]} if selector == 7 else
                   {'__matherr':445690} if selector == 8 else {})
        bindings = dict(CODE_ORG=origin,WATCOM_MATH_GROUP=selector,**targets)
        result.append(MathFields(origin,selector,initialized_group(selector,bindings),targets))
    require([len(g.body) for g in result] == ([8,8,8,8,108,92,133,28,4,2] if len(result) == 10 else [8,8]) and
            sha256(b''.join(g.body for g in result)).hexdigest() == BYTE_PINS[release] and
            sha256(pack(f'<{len(result)}I',*(g.origin for g in result))).hexdigest() == ORIGIN_PINS[release],
            'Math-runtime fields/order/placement differ from independent original inventory')
    return tuple(result)


def verify_fields(span,row=None,code=None):
    ranges = span.get('data_ranges',[])
    require(len(ranges) == 1,'Math source requires exactly one full-span data or alignment range')
    actual = ranges[0]
    models = math_groups(actual.get('release'))
    selector = actual.get('group')
    require(type(selector) is int and 0 <= selector < len(models),'Unknown math-runtime selector')
    model = models[selector]
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=len(model.body),kind='watcom_math_runtime_fields',release=actual['release'],group=selector)
    if selector == 9:
        expected.update(kind='zero_alignment',boundary=4)
    require(span.get('object') == 3 and span['source'] == 'watcom_math_runtime_data.s' and
            origin == model.origin and span['size'] == len(model.body) and span.get('bindings') == model.bindings and
            actual == expected and (row is None or row == expected) and (code is None or code == model.body),
            'Math-runtime fields, placement, bindings or full-span classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [record[:5]+[record[5]+delta//4096] for record in model.relocations]
    require(span['relocations'] == expected_relocations,'Math runtime needs exact six-field descriptors')
