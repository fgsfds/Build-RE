"""Typed initial values for selected 32-bit Watcom DOS runtime fields."""
from dataclasses import dataclass
from struct import calcsize, pack
from hashlib import sha256

from pointer_bank_data import RELEASES,require

ORIGINS = dict(zip(RELEASES,((53036,52128,0,52120,52136,53208,53212,52104,52828),
    (52596,51688,0,51680,51696,52772,52776,51664,52388),
    (53528,52620,0,52612,52628,53700,53704,52596,53320))))
EXIT_TARGETS = dict(zip(RELEASES,(400363,400635,395776)))
BYTE_PINS = dict(zip(RELEASES,('b8e54180aff182e4026d173438dea551f0aeb65edfbf142e1f43ad2aec83a762',
    '976954faa71f5c1ab6d8684cee33a2eb76c044f6fd133e45e585e7a91357d720',
    '92b8a6c888bf82ea9405e82deb5950cce3510b96a5e3292ea6911fe9c5a480dd')))
ORIGIN_PINS = dict(zip(RELEASES,('71dd3645d2230723bc1b54068b4f8a70ebbc96c31c4fe0cf9dd04a28c336af2a',
    'f01fd0c88b794ac5e76c5cbf7d689433c4dcc88990a0a0e16d15c10104a291ac',
    '6ef47d241587512088b5e65e97d280f692a7d709ef20b7e9a8f50512dcc1a332')))

ERRNO = {
    "SUCCESS": 0, "UNKNOWN": -1, "ENOENT": 1, "E2BIG": 2, "ENOEXEC": 3,
    "EBADF": 4, "ENOMEM": 5, "EACCES": 6, "EEXIST": 7, "EXDEV": 8,
    "EINVAL": 9, "EMFILE": 11,
}

# DOS error indices 0..18, followed by the index-19 fallback.
# The old table maps invalid drive to the historical EXDEV value.
DOS_ERROR_ROWS = (
    ("no error", "SUCCESS"), ("invalid function", "EINVAL"),
    ("file not found", "ENOENT"), ("path not found", "ENOENT"),
    ("no handles left", "EMFILE"), ("access denied", "EACCES"),
    ("invalid handle", "EBADF"), ("memory control blocks destroyed", "ENOMEM"),
    ("insufficient memory", "ENOMEM"), ("invalid memory block", "ENOMEM"),
    ("invalid environment", "E2BIG"), ("invalid format", "ENOEXEC"),
    ("invalid access code", "UNKNOWN"), ("invalid data", "UNKNOWN"),
    ("file exists", "EEXIST"), ("invalid drive", "EXDEV"),
    ("remove current directory", "EACCES"), ("different device", "EXDEV"),
    ("no more files", "ENOENT"), ("unknown error", "UNKNOWN"),
)


@dataclass(frozen=True)
class Field:
    symbol: str
    type: str
    role: str
    value: int | str | tuple[int, ...] = 0


@dataclass(frozen=True)
class DataGroup:
    owner: str
    segment: str
    fields: tuple[Field, ...]


GROUPS = (
    DataGroup("environ", "_DATA", (
        Field("_environ", "ptr32", "environment vector pointer"),
        Field("___env_mask", "ptr32", "per-variable environment flags pointer"),
    )),
    DataGroup("argcv386", "_DATA", (
        Field("__argc", "i32", "argument count"),
        Field("__argv", "ptr32", "argument vector pointer"),
    )),
    DataGroup("cstrt386", "_NULL", (
        Field("__nullarea", "u8", "three sentinel bytes followed by a zero", (1, 1, 1, 0)),
    )),
    DataGroup("cstrt386", "_DATA", (
        Field("__GDAptr", "ptr32", "Intel DOS extender GDA pointer"),
        Field("__D16Infoseg", "u16", "DOS/4G information segment", 0x20),
        Field("__x386_zero_base_selector", "u16", "X-32VM zero-based selector"),
    )),
    DataGroup("nmalloc", "_DATA", (
        Field("___nheapbeg", "ptr32", "first near mini-heap"),
        Field("___MiniHeapRover", "ptr32", "next mini-heap to search"),
        Field("___LargestSizeB4MiniHeapRover", "u32", "cached maximum before the rover"),
    )),
    DataGroup("heapen", "_DATA", (
        Field("___heap_enabled", "i32", "heap growth enabled", 1),
    )),
    DataGroup("amblksiz", "_DATA", (
        Field("__amblksiz", "u32", "initial heap allocation block size", 16),
    )),
    DataGroup("exit", "_DATA", (
        Field("___atexit", "code_ptr32", "atexit dispatcher", "_null_exit_rtn_"),
        Field("___int23_exit", "code_ptr32", "INT 23 shutdown handler", "__null_int23_exit_"),
        Field("___FPE_handler_exit", "code_ptr32", "FPE shutdown handler", "_null_exit_rtn_"),
    )),
    DataGroup("dosret", "_DATA", (
        Field("_xlat", "i8", "DOS error to Watcom errno translation",
              tuple(ERRNO[name] for _, name in DOS_ERROR_ROWS)),
    )),
)

PACK_FORMAT = {
    "u8": "<B", "i8": "<b", "u16": "<H", "i32": "<i", "u32": "<I",
    "ptr32": "<I", "code_ptr32": "<I",
}


def callback_sites(group):
    """Derive symbol names and offsets from the same declarations as the bytes."""
    require(type(group) is int and 0 <= group < len(GROUPS), "Unknown library field selector")
    sites = {}
    offset = 0
    for field in GROUPS[group].fields:
        if field.type == "code_ptr32":
            require(isinstance(field.value, str), "Expected a callback symbol")
            sites[offset] = field.value
        count = len(field.value) if isinstance(field.value, tuple) else 1
        offset += count * calcsize(PACK_FORMAT[field.type])
    return sites


def initial_bytes(group, bindings):
    """Pack a declaration group with its release-specific callback addresses."""
    data = bytearray()
    for field in GROUPS[group].fields:
        value = field.value
        if isinstance(value, str):
            value = bindings[value]
        values = value if isinstance(value, tuple) else (value,)
        for element in values:
            data.extend(pack(PACK_FORMAT[field.type], element))
    return bytes(data)


@dataclass(frozen=True)
class LibraryFields:
    origin: int
    selector: int
    body: bytes
    targets: dict

    @property
    def bindings(self):
        return dict(CODE_ORG=self.origin,WATCOM_LIBRARY_FIELD_GROUP=self.selector,**self.targets)

    @property
    def relocations(self):
        return [[site, 7, 16, 1, self.targets[name], (self.origin + site) // 4096]
                for site, name in callback_sites(self.selector).items()]


def library_groups(release):
    require(release in RELEASES, 'Unknown library field release')
    result = []
    for i, origin in enumerate(ORIGINS[release]):
        # The empty public and private exit hooks share one instruction.
        callbacks = {name: EXIT_TARGETS[release] for name in callback_sites(i).values()}
        result.append(LibraryFields(origin, i, initial_bytes(i, callbacks), callbacks))
    result = tuple(result)
    require([len(g.body) for g in result] == [8,8,4,8,12,4,4,12,20] and
            sha256(b''.join(g.body for g in result)).hexdigest() == BYTE_PINS[release] and
            sha256(pack('<9I',*(g.origin for g in result))).hexdigest() == ORIGIN_PINS[release],
            'Watcom library fields/order/placement differ from independent original inventory')
    return result


def verify_fields(span,row,code=None):
    selector = row.get('group')
    models = library_groups(row.get('release'))
    require(type(selector) is int and 0 <= selector < len(models),'Unknown library field selector')
    model = models[selector]
    origin = span.get('object_relative_offset',span['offset'])
    expected = dict(offset=0,size=len(model.body),kind='watcom_library_fields',release=row['release'],group=selector)
    require(span.get('object') == 3 and span['source'] == 'watcom_library_fields.s' and origin == model.origin and
            span['size'] == len(model.body) and span.get('bindings') == model.bindings and row == expected and
            span.get('data_ranges') == [expected] and (code is None or code == model.body),
            'Watcom library fields, placement, bindings or whole-span classification differ')
    delta = span['offset']-origin
    require(delta >= 0 and delta%4096 == 0,'Invalid physical-object page context')
    expected_relocations = [record[:5]+[record[5]+delta//4096] for record in model.relocations]
    require(span['relocations'] == expected_relocations,'Watcom library needs exact six-field descriptors')
