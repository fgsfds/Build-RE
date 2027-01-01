"""Resolve OMF strings and fixed tables by content and Watcom module for verification."""
from collections import Counter, defaultdict
from functools import lru_cache

import command_literal_data
import crossversion_debug_data
import diagnostics_state_data
import file_input_data
import keyboard_names
import math_runtime_data
import miles_debug_data
import miles_protocol_data
import plain_text_data
import remaining_literal_data
import retained_network_text_data
import september_net_diagnostics
import session_text_data
import slot_control_data
import variant_state_data
from wad_record_retention import semantic_fields as wad_fields


@lru_cache(maxsize=3)
def literal_index(release):
    """Use previously verified ASCIIZ fields, excluding padding, tags and scalars."""
    addresses = defaultdict(list)
    for block in plain_text_data.restored_blocks(release):
        offset = block.offset
        for _, text in block.strings:
            value = text.encode("ascii") + b"\0"
            addresses[value].append(offset)
            offset += len(value)
    # The four-byte IWAD comparison and its separately verified terminator
    # are one C literal. Do not treat other fixed-width fields as strings.
    base, fields, terminator = wad_fields(release)
    for offset, body in fields:
        if base + offset + len(body) - 1 == terminator and body == b"IWAD\0":
            addresses[body].append(base + offset)
    for field in keyboard_names.restored_names(release).fields:
        addresses[field.body].append(field.offset)
    # The bounded ATDT and AT comparisons also have complete ASCIIZ
    # command fields. Keep the two independent source and origin checks.
    commands = command_literal_data.fields(release)
    for item in (
        commands[1], commands[2],
        *remaining_literal_data.literals(release, "asciiz"),
        *crossversion_debug_data.debug_fields(release),
        *retained_network_text_data.network_text_fields(release),
        *september_net_diagnostics.diagnostic_fields(release),
        *session_text_data.fields(release, "september_net_prompt_fields").values(),
        *diagnostics_state_data.diagnostics(release),
        *file_input_data.fields(release, "file_util_fields"),
        *miles_debug_data.fields(release).values(),
        *miles_protocol_data.protocol_fields(release),
        *session_text_data.fields(release, "torch_cd_text_fields").values(),
        *session_text_data.fields(release, "eu_cd_driver_text_fields").values(),
        *session_text_data.fields(release, "september_serial_contact_copy_fields").values(),
        *session_text_data.fields(release, "september_switch_message_fields").values(),
        *session_text_data.fields(release, "status_camera_title_fields").values(),
        *slot_control_data.fields(release, "control_diagnostic_fields").values(),
        *variant_state_data.variant_fields(release).values(),
    ):
        if item.body.endswith(b"\0") and b"\0" not in item.body[:-1]:
            addresses[item.body].append(item.origin)
    # Escape and NumLck also occur in the shared plain-text catalog.
    # Two proofs of one location still identify a single string.
    return {text: tuple(dict.fromkeys(sites)) for text, sites in addresses.items()}


def module_at(debug, selector, site, size):
    """Use the module index. Two different modules can share a source basename."""
    owners = []
    for origin, obj, _, parts in debug.segments:
        if obj != selector:
            continue
        for length, module in parts:
            if origin <= site and site + size <= origin + length:
                owners.append(module)
            origin += length
    if len(owners) != 1:
        raise ValueError(f"Expected one module for object {selector} at {site:#x}")
    return owners[0]


def ordered_literals(release, debug, code_start, code_size, data, targets, uses):
    """Prove the entire unpadded CONST emitted for selected public functions.

    The original storage can include intervening strings used by code still in
    assembly. Keep every occurrence of a selected value within this module.
    LE operands select *fields*, never their positions in the compiler output.
    """
    owner = module_at(debug, 1, code_start, code_size)
    targets = Counter(targets)
    fields = {}
    for value, origins in literal_index(release).items():
        if targets.keys().isdisjoint(origins):
            continue
        for origin in origins:
            if module_at(debug, 3, origin, len(value)) != owner:
                continue
            if origin not in targets or origin in fields:
                raise ValueError("Incomplete or ambiguous original literal sequence")
            fields[origin] = value

    ordered = {}
    cursor = 0
    for origin, value in sorted(fields.items()):
        if data[cursor:cursor + len(value)] != value:
            raise ValueError("Wrong ordered CONST contents")
        ordered[cursor] = origin
        cursor += len(value)
    if not ordered or cursor != len(data):
        raise ValueError("Wrong ordered CONST extent")
    if Counter(uses) != Counter({pos: targets[origin] for pos, origin in ordered.items()}):
        raise ValueError("Wrong ordered CONST references")
    return ordered


def resolve_literal(release, debug, code_site, segment, addend, *, verified_base=None):
    """Require a complete literal or a verified table in the calling module."""
    data = segment["data"]
    if segment["name"] == "CONST2":
        # Fixed-width character tables can have no terminators. Only allow
        # offsets inside a separately verified contribution, never its pad.
        if (verified_base is None or not 0 <= addend < len(data)
                or module_at(debug, 3, verified_base, len(data)) != module_at(debug, 1, code_site, 1)):
            raise ValueError("Unverified CONST2 reference")
        return verified_base + addend
    # Watcom also stores binary64 operands in CONST. Only admit an entire
    # typed scalar after the object's storage and owner have been proved.
    if (segment["name"] == "CONST" and verified_base is not None
            and release in math_runtime_data.RELEASES):
        for field in math_runtime_data.math_groups(release):
            if field.selector not in (1, 2, 3) or field.origin != verified_base:
                continue
            if (addend != 0 or data != field.body or len(data) != 8
                    or module_at(debug, 3, verified_base, len(data)) != module_at(debug, 1, code_site, 1)):
                raise ValueError("Invalid binary64 CONST reference")
            return verified_base
    # Watcom may leave up to three nonzero buffer bytes after a NUL when
    # aligning the next string. Never include this residue in the string.
    if (segment["name"] != "CONST" or not 0 <= addend < len(data)
            or (addend and data[addend - 1] != 0
                and (addend % 4 or 0 not in data[addend - 4:addend]))):
        raise ValueError(f"Expected start of a CONST literal at {addend:#x}")
    end = data.find(b"\0", addend)
    if end <= addend:
        raise ValueError(f"Empty or unterminated CONST literal at {addend:#x}")
    value = bytes(data[addend:end + 1])
    owner = module_at(debug, 1, code_site, 1)
    if verified_base is not None:
        # The whole ordered block, including repeated strings, has already
        # matched the module's complete set of pinned initialized fields.
        if module_at(debug, 3, verified_base, len(data)) != owner:
            raise ValueError("Verified CONST belongs to another module")
        return verified_base + addend
    choices = [offset for offset in literal_index(release).get(value, ())
               if module_at(debug, 3, offset, len(value)) == owner]
    if len(choices) > 1:
        # An early Build module emits the same diagnostic twice. Require
        # its complete ordered string block before using the OMF position.
        choices = [
            block.offset + addend
            for block in plain_text_data.restored_blocks(release)
            if block.body == data and block.offset + addend in choices
            and module_at(debug, 3, block.offset, len(data)) == owner
        ]
    if len(choices) != 1:
        raise ValueError(f"{release}: {len(choices)} matches for CONST+{addend:#x} in module {owner}")
    return choices[0]
