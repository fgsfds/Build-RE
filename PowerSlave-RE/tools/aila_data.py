"""Consumer and OMF-proved AILA fields with explicit linker-filled allocations."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from struct import calcsize, pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / "inputs" / "aila-data.json"
ANCHORS = dict(zip(RELEASES, (0xbf84, 0xbdcc, 0xc170)))
FORMATS = {"null_code_pointer32": "<I", "uint32": "<I", "interrupt_offset32": "<I",
           "selector16": "<H", "far16_16": "<HH", "int32": "<i", "selector_in_uint32": "<I",
           "stack_byte": "<B", "stack_offset32": "<I",
           "linker_reserved_byte": "<B", "linker_alignment_byte": "<B"}
LAYOUT = (
    (36, 60, (("aila_timer_callbacks", "null_code_pointer32", 36, 15),)),
    (100, 316, (("aila_timer_status", "uint32", 100, 16),
                ("aila_timer_elapsed", "uint32", 164, 16),
                ("aila_timer_period", "uint32", 228, 16),
                ("aila_timer_pending", "uint32", 292, 16),
                ("aila_timer_user_values", "uint32", 356, 15))),
    (420, 40, (("aila_saved_irq8_offset", "interrupt_offset32", 420, 1),
              ("aila_saved_irq8_selector", "selector16", 424, 1),
              ("aila_saved_real_irq8_vector", "far16_16", 426, 1),
              ("aila_pit_divisor", "uint32", 430, 1),
              ("aila_pit_period", "uint32", 434, 1),
              ("aila_timer_active_depth", "uint32", 438, 1),
              ("aila_api_lock_depth", "uint32", 442, 1),
              ("aila_data_selector", "selector16", 446, 1),
              ("aila_thunk_irq_number", "int32", 448, 1),
              ("aila_thunk_saved_vector_selector", "selector_in_uint32", 452, 1),
              ("aila_thunk_saved_vector_offset", "interrupt_offset32", 456, 1))),
    (460, 512, (("aila_use16_thunk_stack", "stack_byte", 460, 512),)),
    (3020, 2, (("aila_saved_timer_stack_selector", "selector16", 3020, 1),)),
    (3024, 4, (("aila_saved_timer_stack_pointer", "stack_offset32", 3024, 1),)),
    (96, 4, (('aila_reserved_callback_slot', 'null_code_pointer32', 96, 1),)),
    (416, 4, (('aila_reserved_callback_user_value', 'uint32', 416, 1),)),
    (972, 2048, (('aila_private_uninitialized_timer_reserve', 'linker_reserved_byte', 972, 2048),)),
    (3022, 2, (('aila_saved_timer_stack_alignment', 'linker_alignment_byte', 3022, 2),)),
)
EXCLUDED = ()


@dataclass(frozen=True)
class AilaGroup:
    offset: int
    selector: int
    body: bytes

    @property
    def bindings(self):
        return dict(CODE_ORG=self.offset, AILA_DATA_GROUP=self.selector)


@lru_cache(maxsize=3)
def default_groups(release):
    return aila_groups(release, json.loads(CATALOG.read_text(encoding="ascii")))


def aila_groups(release, catalog=None):
    require(release in RELEASES, "Unknown AILA release")
    if catalog is None:
        return default_groups(release)
    keys(catalog, ("format_version", "reference_anchor", "owner", "groups", "releases"))
    require((catalog["format_version"], catalog["reference_anchor"], catalog["owner"]) == (1, "_locked", "aila.asm"),
            "AILA data declaration differs")
    keys(catalog["releases"], RELEASES)
    placement = catalog["releases"][release]
    keys(placement, ("locked_anchor", "groups"))
    require(placement["locked_anchor"] == ANCHORS[release] and len(placement["groups"]) == len(catalog["groups"]) == 10,
            "AILA anchor or group count differs")
    result = []
    for selector, (relative, size, fields) in enumerate(LAYOUT):
        group = catalog["groups"][selector]
        expected_fields = [dict(name=name, type=kind, width=calcsize(FORMATS[kind]), count=count,
                                initializer=0, relative=at, size=calcsize(FORMATS[kind]) * count)
                           for name, kind, at, count in fields]
        require(group == dict(selector=selector, relative=relative, size=size, fields=expected_fields),
                "AILA named field layout differs")
        body, cursor = bytearray(), relative
        for name, kind, at, count in fields:
            require(at == cursor, "AILA field has an unproved gap")
            value = pack(FORMATS[kind], 0, 0) if kind == "far16_16" else pack(FORMATS[kind], 0)
            body.extend(value * count)
            cursor += len(value) * count
        require(len(body) == size and cursor == relative + size, "AILA field extent differs")
        original = placement["groups"][selector]
        require(original == dict(selector=selector, offset=ANCHORS[release] + relative,
                                 size=size, sha256=sha256(body).hexdigest()), "AILA group failed independent placement/pin")
        result.append(AilaGroup(original["offset"], selector, bytes(body)))
    require(sum(len(group.body) for group in result) == 2992, "AILA inventory differs")
    return tuple(result)


def verify_aila_fields(span, row, code=None):
    selector = row.get("group")
    group = next((group for group in aila_groups(row.get("release")) if group.selector == selector), None)
    require(group is not None, "Unknown AILA group selector")
    origin = span.get("object_relative_offset", span["offset"])
    require(span.get("object") == 3 and span["source"] == "aila_runtime_data.s" and origin == group.offset and
            span["size"] == len(group.body) and span.get("bindings") == group.bindings and
            row == dict(offset=0, size=len(group.body), kind="aila_runtime_fields", release=row["release"], group=selector) and
            span.get("data_ranges") == [row] and not span["relocations"] and
            (code is None or code == group.body), "AILA fields or placement differ from proved layout")
