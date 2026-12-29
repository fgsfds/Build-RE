"""Original MemCheck entry points and DPMI/stack operand checks."""
from struct import unpack_from

from rdh import OBJECTS


# Offsets are relative to the entries' own CODE segments.
EXCEPTIONS = (
    (0, "MC_SET_EXCEPTION_HANDLER"), (82, "mc_get_exception_handler_"),
    (88, "mc_begin_exception_"), (123, "mc_end_exception_"), (137, "mc_vector_table_"),
    (143, "mc_in_exception_"), (158, "mc_report_reset_error_"),
    (172, "mc_report_set_error_"), (179, "mc_report_get_error_"),
)
HANDLERS = (
    (1, "_mc_selector_limit"), (21, "mc_restore_vectors_"),
    (120, "mc_resume_exception_"), (285, "mc_dpmi_exception_"),
    (352, "mc_install_vectors_"), (435, "mc_save_segments_"),
    (450, "mc_current_stack_"), (469, "MC_STACK_BOUNDARY"),
    (509, "MC_STACK_OVERLAP"), (559, "mc_fill_stack_"), (610, "mc_scan_stack_"),
    (657, "mc_post_start_"), (659, "mc_call_opcode_"), (914, "mc_walk_frames_"),
)
ASM_FLAGS = ("-f", "obj", "-Ox", "-Werror")
EXCEPTION_BASE = 0x61ee1
HANDLER_BASE = 0x8c1b1
PATTERN_BASE = 0x629b5
GUARD_PATTERN = bytes.fromhex("eadfafae") * 4


def exports(base, entries):
    return {name: (1, base + offset - OBJECTS[0].base) for offset, name in entries}


def imports(base, entries, *names):
    public = exports(base, entries)
    return {name: public[name] for name in names}


C_IMPORTS = {
    **imports(HANDLER_BASE, HANDLERS, "mc_install_vectors_", "mc_restore_vectors_"),
    "_mc_exception_handler": (3, 0xd2bc), "_mc_exception_vectors": (3, 0xd314),
    "_mc_flags2": (3, 0xb808), "_mc_extra_flags": (3, 0xb889),
    "_mc_stack_state": (3, 0x22ee80), "_mc_callback_depth": (3, 0xb887),
    "_mc_reset_error": (3, 0x68c4), "_mc_set_error": (3, 0x68f3),
    "_mc_get_error": (3, 0x6920), "_mc_report": (1, 0x634d7),
}
ASM_IMPORTS = {
    **imports(EXCEPTION_BASE, EXCEPTIONS, "mc_vector_table_", "mc_begin_exception_",
              "mc_end_exception_", "mc_report_reset_error_", "mc_report_get_error_",
              "mc_report_set_error_"),
    "mc_get_last_operation_": (1, 0x4ab50), "MC_ENTER": (1, 0x52160),
    "mc_leave_": (1, 0x521c6), "_mc_exception_handler": C_IMPORTS["_mc_exception_handler"],
    "_mc_exception_frame": (3, 0xd2c0), "_mc_registers": (3, 0xd2e0),
    "_mc_fault_cs": (3, 0xb234), "_mc_fault_ip": (3, 0x22ee64),
    "_mc_align_frames": (3, 0xd35a), "_mc_saved_ds": (3, 0xd35b),
    "_mc_saved_ss": (3, 0xd35d), "_mc_initial_sp": (3, 0xd361),
    "_mc_stack_danger": (3, 0x22ee74), "_mc_danger_bytes": (3, 0x22ee7c),
    "_mc_walk_es": (3, 0x14d50), "_mc_walk_callback": (3, 0x14df8),
}


def check_object(name, compiled):
    """Check entry ABI and symbolic operands before the normal LE comparison."""
    code, fields, external, sections, publics = compiled
    entries, bindings, size, count = {
        "mc_exceptions": (EXCEPTIONS, C_IMPORTS, 186, 22),
        "mc_handlers": (HANDLERS, ASM_IMPORTS, 1149, 64),
    }[name]
    if (publics != [(1, pos, sym) for pos, sym in entries] or len(code) != size
            or len(sections) < 2 or sections[1]["name"] != "_TEXT"
            or sections[1]["cls"] != "CODE" or sections[1]["attributes"] != 41
            or any(row["data"] for row in sections[2:])):
        raise ValueError(f"Unexpected MemCheck entries or storage in {name}")
    if (len(fields) != count or len({f.offset for f in fields}) != count
            or len(external) != len(bindings) + 1 or set(external[1:]) != bindings.keys()):
        raise ValueError(f"Unexpected MemCheck references in {name}")
    local = {}
    used = set()
    frame = (0, 1) if name == "mc_handlers" else (1, 2)
    for f in fields:
        expected = (5, None) if f.target == (0, 1) else frame
        if ((f.segment, f.width, f.location, f.frame) != (1, 4, 9, expected)
                or not 0 <= f.offset <= size - 4):
            raise ValueError(f"Unexpected MemCheck relocation class in {name}")
        value = unpack_from("<i", code, f.offset)[0] + f.displacement
        if f.target == (0, 1) and not f.relative:
            local[f.offset] = value
            continue
        if f.target[0] != 2 or not 0 < f.target[1] < len(external):
            raise ValueError(f"Unexpected MemCheck operand in {name}")
        symbol = external[f.target[1]]
        used.add(symbol)
        if (bindings[symbol][0] == 1) != f.relative or (f.relative and value):
            raise ValueError(f"Invalid MemCheck call operand for {symbol}")
    # The exception prologue replaces the resume EIP. Vector installation
    # supplies the prologue itself to the DPMI host.
    if local != ({340: 120, 411: 285} if name == "mc_handlers" else {}) or used != bindings.keys():
        raise ValueError(f"Wrong MemCheck continuations or missing imports in {name}")


def handler_padding(code):
    """Check the two adjacent entries and all seven calls into the ModR/M test."""
    if (len(code) != 1149 or code[0] or code[656:659] != b"\x00\xc3\x00"
            or code[659:671] != bytes.fromhex("80e43880fc18740380fc10c3")):
        raise ValueError("Unexpected MemCheck stack entry boundaries")
    for site in (0x8c4b0, 0x8c4c0, 0x8c4d0, 0x8c4e0, 0x8c515, 0x8c525, 0x8c535):
        at = site - HANDLER_BASE
        if code[at] != 0xe8 or at + 5 + unpack_from("<i", code, at + 1)[0] != 659:
            raise ValueError("Changed MemCheck stack classifier call")
    return 3


def guard_data(payload, image):
    """The two guard operations reference four identical sentinels as data."""
    sites = {place for place, field in image.fixups.items()
             if field.target_object == 1 and field.target_offset + OBJECTS[0].base == PATTERN_BASE}
    if payload != GUARD_PATTERN or sites != {0x63acb, 0x63b0f, 0x63b2b}:
        raise ValueError("Unexpected MemCheck guard pattern or consumers")
    return len(payload)
