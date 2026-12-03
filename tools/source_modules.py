"""Check symbolic module operands and their pinned LE relocation descriptors."""
from hashlib import sha256
from struct import pack

from le import target_operand
from text2_data import restored_text2
from plain_text_data import restored_block
from fixed_tables import packed_fixed_sine, packed_crc16
from midi_pitch import packed_table
from map_menu_data import packed_records
from emu387_data import layout_bytes
from runtime_initializers import records as runtime_records
from audio_random_data import packed_data as audio_random_bytes
from keyboard_data import packed_part as keyboard_bytes
from keyboard_names import restored_names, selected_text
from keyboard_record_retention import verify_span as verify_keyboard_retention_span
from keyboard_header_retention import verify_span as verify_keyboard_header_span
from sdk_record_retention import verify_span as verify_sdk_retention_span
from script_record_retention import verify_span as verify_script_retention_span
from wad_record_retention import verify_span as verify_wad_retention_span
from xmidi_record_retention import verify_span as verify_xmidi_retention_span
from xmidi_tag_retention import verify_span as verify_xmidi_tag_span
from utility_segment_metadata import verify_span as verify_utility_metadata_span
from serial_bimodal_data import verify_span as verify_serial_bimodal_span
from file_record_retention import verify_span as verify_file_retention_span
from ctype_data import packed_table as ctype_bytes
from player_gun_data import selected_group as player_gun_group
from stdio_data import verify_stdio_fields
from pointer_bank_data import verify_pointer_bank
from pointer_bank_text import verify_pointer_text
from small_table_data import verify_small_table
from sound_file_data import verify_sound_files
from runlist_data import verify_runlist_data
from item_data import verify_item_fields
from sound_file_text import verify_sound_text
from pcx_capture_data import verify_capture_data
from setup_errno_data import verify_runtime_data
from aila_data import verify_aila_fields
from file_cinema_data import verify_storage
from timezone_scene_data import verify_fields as verify_timezone_scene_fields
from diagnostics_state_data import verify_fields as verify_diagnostics_state_fields
from remaining_literal_data import verify_fields as verify_remaining_literal_fields
from variant_state_data import verify_fields as verify_variant_state_fields
from crossversion_debug_data import verify_fields as verify_crossversion_debug_fields
from retained_network_text_data import verify_fields as verify_retained_network_text_fields
from retained_game_globals import verify_fields as verify_retained_game_global_fields
from september_net_diagnostics import verify_fields as verify_september_net_diagnostic_fields
from mact_random_tail_data import verify_fields as verify_mact_random_tail_fields
from compiler_buffer_residue import verify_fields as verify_compiler_buffer_residue_fields
from actor_action_data import verify_fields as verify_actor_action_fields
from actor_action_next_data import verify_fields as verify_actor_action_next_fields
from calendar_status_data import verify_fields as verify_calendar_status_fields
from xmidi_actor_data import verify_fields as verify_xmidi_actor_fields
from float_runtime_data import verify_fields as verify_float_runtime_fields
from lava_action_data import verify_fields as verify_lava_action_fields
from watcom_data_alignment import verify_alignment as verify_watcom_data_alignment
from dos_runtime_state_data import verify_fields as verify_dos_runtime_fields
from ega_palette_data import verify_fields as verify_ega_palette_fields
from watcom_library_data import verify_fields as verify_watcom_library_fields
from light_palette_data import verify_fields as verify_light_palette_fields
from math_runtime_data import verify_fields as verify_math_runtime_fields
from object_initial_data import verify_fields as verify_object_initial_fields
from scan_stack_data import verify_fields as verify_scan_stack_fields
from final_scalar_data import verify_fields as verify_final_scalar_fields
from hmi_hex_data import verify_fields as verify_hmi_hex_fields
from slot_control_data import SOURCE_KINDS as SLOT_CONTROL_KINDS, verify_fields as verify_slot_control_fields
from command_literal_data import SOURCE_KINDS as COMMAND_LITERAL_KINDS, verify_fields as verify_command_literal_fields
from miles_debug_data import SOURCE_KINDS as MILES_DEBUG_KINDS, verify_fields as verify_miles_debug_fields
from session_text_data import SOURCE_KINDS as SESSION_TEXT_KINDS, verify_fields as verify_session_text_fields
from remaining_state_data import SOURCE_KINDS as REMAINING_STATE_KINDS, verify_fields as verify_remaining_state_fields
from engine_network_data import verify_fields as verify_engine_network_fields
from file_input_data import verify_fields as verify_file_input_fields
from miles_protocol_data import verify_fields as verify_miles_protocol_fields
from object_private_state import verify_fields as verify_object_private_fields
from retained_key_state_data import verify_fields as verify_retained_key_state_fields
from retained_typed_data import verify_fields as verify_retained_typed_fields

BASE_INSTRUCTION_SOURCES = ("random.asm", "angle.asm", "engine_math.asm")


def terminal_high_zero(span):
    """Require source-derived stored extent before allowing one missing high byte."""
    if "terminal_implicit_high_zero" not in span:
        return False
    stored = span.get("object_stored_size")
    origin = span.get("object_relative_offset", span["offset"])
    if (span["terminal_implicit_high_zero"] is not True or span.get("object") != 3 or
            type(stored) is not int or stored <= 0 or origin + span["size"] != stored):
        raise ValueError("Implicit high zero requires validated object-3 EOF context")
    return True


def covered_source_spans(registration):
    """Validate whole-module replacements and their unique production layout."""
    result = {}
    for source, target in registration.get("covered_sources", {}).items():
        if source not in BASE_INSTRUCTION_SOURCES:
            raise ValueError("Only legacy instruction spans can be covered by a module")
        matches = [span for span in registration.get("extra_sources", []) if span["source"] == target]
        if len(matches) != 1:
            raise ValueError("Covered source needs exactly one production module")
        span = matches[0]
        offset, size, _ = registration[source]
        relative = offset - span["offset"]
        if size <= 0 or relative < 0 or relative + size > span["size"]:
            raise ValueError("Covered source is not contained in its production module")
        for row in module_data_ranges(span):
            if row["offset"] < relative + size and row["offset"] + row["size"] > relative:
                raise ValueError("Covered instruction source overlaps module data or alignment")
        result[source] = span
    extents = [registration[source][:2] for source in BASE_INSTRUCTION_SOURCES if source not in result]
    extents += [[span["offset"], span["size"]] for span in registration.get("extra_sources", [])]
    end = 0
    for offset, size in sorted(extents):
        if offset < end or size <= 0 or offset + size > registration["code_object_size"]:
            raise ValueError("Overlapping or out-of-bounds production instruction spans")
        end = offset + size
    return result


def verify_covered_subspans(registration, span, code):
    for source, target in registration.get("covered_sources", {}).items():
        if target == span["source"]:
            offset, size, digest = registration[source]
            relative = offset - span["offset"]
            if relative < 0 or relative + size > len(code) or sha256(code[relative:relative + size]).hexdigest() != digest:
                raise ValueError(f"{span['source']}: covered {source} failed pinned subspan verification")


def module_data_ranges(span, code=None):
    """Validate separately attributed embedded data and alignment bytes."""
    if span.get("source") == "serial_bimodal_defaults.asm":
        return verify_serial_bimodal_span(span, code)
    if span.get("source") == "utility_segment_metadata.asm":
        return verify_utility_metadata_span(span, code)
    if span.get("source") == "file_record_retention.asm":
        return verify_file_retention_span(span, code)
    if span.get("source") == "xmidi_tag_retention.asm":
        return verify_xmidi_tag_span(span, code)
    if span.get("source") == "xmidi_record_retention.asm":
        return verify_xmidi_retention_span(span, code)
    if span.get("source") == "wad_record_retention.asm":
        return verify_wad_retention_span(span, code)
    if span.get("source") == "script_record_retention.asm":
        return verify_script_retention_span(span, code)
    if span.get("source") == "sdk_record_retention.asm":
        return verify_sdk_retention_span(span, code)
    if span.get("source") == "keyboard_header_retention.asm":
        return verify_keyboard_header_span(span, code)
    if span.get("source") == "keyboard_record_retention.asm":
        return verify_keyboard_retention_span(span, code)
    if span.get("source") in ("watcom_data_alignment.s", "keyboard_const_alignment.s", "archived_const_alignment.s", "keyboard_record_alignment.s", "zone_record_alignment.s", "module_contribution_alignment.s"):
        verify_watcom_data_alignment(span, code)
    if span.get("source") == "watcom_math_runtime_data.s":
        verify_math_runtime_fields(span, code=code)
    ranges = span.get("data_ranges", [])
    required_kind = {"config_defaults.s": "config_pointer_bank",
                     "sequence_names.s": "sequence_name_pointers",
                     "pointer_bank_text.s": "pointer_bank_text_literals",
                     "watcom_stdio.s": "watcom_stdio_fields",
                     "ail_pan_graph.s": "ail_pan_graph",
                     "watcom_iomode.s": "watcom_iomode_fields",
                     "watcom_pow10.s": "watcom_pow10_table",
                     "sound_file_pointers.s": "sound_file_pointers",
                     "runlist_function_pointers.s": "runlist_function_pointers",
                     "runlist_radial_counter.s": "runlist_radial_counter",
                     "item_data.s": "item_animation_info",
                     "sound_file_text.s": "sound_file_text_literals",
                     "pcx_capture_data.s": "pcx_capture_header",
                     "setup_filename_data.s": "setup_filename_buffer",
                     "watcom_errno_data.s": "watcom_errno_data",
                     "aila_runtime_data.s": "aila_runtime_fields",
                     "gtl_prefix_data.s": "gtl_prefix_buffer",
                     "file_names_data.s": "file_name_slots",
                     "cinema_palette_pointers.s": "cinema_palette_pointers",
                     "timezone_runtime_data.s": "timezone_runtime_fields",
                     "cinema_scene_data.s": "cinema_scene_fields",
                     "status_item_offsets.s": "status_item_sequence_offsets",
                     "formatted_diagnostics.s": "formatted_diagnostic_fields",
                     "zone_script_state.s": "zone_script_state_fields",
                     "remaining_literals.s": "remaining_literal_fields",
                     "fixed_text_signatures.s": "fixed_text_signature_fields",
                     "subsystem_state.s": "subsystem_state_fields",
                     "variant_literals.s": "variant_literal_fields",
                     "crossversion_debug_text.s": "crossversion_debug_text_fields",
                     "retained_network_text.s": "retained_network_text_fields",
                     "retained_game_globals.s": "retained_game_global_fields",
                     "september_net_diagnostics.s": "september_net_diagnostic_fields",
                     "mact_random_tail.s": "mact_random_tail_fields",
                     "compiler_buffer_residue.s": "compiler_buffer_residue",
                     "actor_action_tables.s": "actor_action_table_fields",
                     "actor_action_tables_next.s": "actor_action_next_fields",
                     "watcom_calendar_data.s": "watcom_calendar_fields",
                     "status_runtime_data.s": "status_runtime_fields",
                     "xmidi_timbre_template.s": "xmidi_timbre_template_fields",
                     "actor_scalar_defaults.s": "actor_scalar_default_fields",
                     "actor_scalar_dos_defaults.s": "actor_scalar_dos_fields",
                     "watcom_float_runtime_data.s": "watcom_float_runtime_fields",
                     "lava_action_data.s": "lava_action_fields",
                     "watcom_dos_runtime_state.s": "watcom_dos_runtime_fields",
                     "ega_palette_data.s": "ega_palette_fields",
                     "watcom_library_fields.s": "watcom_library_fields",
                     "light_palette_data.s": "light_palette_fields",
                     "object_initial_data.s": "object_initial_fields",
                     "watcom_scan_stack_data.s": "watcom_scan_stack_fields",
                     "watcom_final_scalars.s": "watcom_final_scalar_fields",
                     "hmi_hex_data.s": "hmi_hex_fields",
                     "miles_protocol_text.s": "miles_protocol_text_fields",
                     "object_private_state.s": "object_private_state_fields",
                     "retained_key_state.s": "retained_key_state_fields",
                     "retained_typed_fields.s": "retained_typed_initializers",
                     "file_util_fields.s": "file_util_fields",
                     "input_state_fields.s": "input_state_fields",
                     "engine_scalar_fields.s": "engine_scalar_fields",
                     "engine_cache_lock_fields.s": "engine_cache_lock_fields",
                     "network_scalar_fields.s": "network_scalar_fields",
                     "serial_net_counters.s": "serial_net_counter_fields"}.get(span.get("source")) or REMAINING_STATE_KINDS.get(span.get("source")) or SESSION_TEXT_KINDS.get(span.get("source")) or SLOT_CONTROL_KINDS.get(span.get("source")) or MILES_DEBUG_KINDS.get(span.get("source")) or COMMAND_LITERAL_KINDS.get(span.get("source"))
    if required_kind and (not ranges or ranges[0].get("kind") != required_kind):
        raise ValueError("Named data source requires its typed data classification")
    end = 0
    terminal = terminal_high_zero(span)
    relocation_sites = {row[0] for row in span["relocations"] if row[1] == 7 and row[3] == 1}
    for row in ranges:
        start, size, kind = row["offset"], row["size"], row["kind"]
        if start < end or size <= 0 or start + size > span["size"]:
            raise ValueError("Overlapping or out-of-bounds module data ranges")
        end = start + size
        for relocation in span["relocations"]:
            site = relocation[0]
            width = 2 if relocation[1] == 2 else 4
            if site < end and site + width > start:
                if kind == "text2_pool":
                    raise ValueError("Relocation operand intersects complemented text")
                if kind == "plain_text_literals":
                    raise ValueError("Relocation operand intersects plain-text fields")
                if kind == "chipd32_constants":
                    raise ValueError("Relocation operand intersects FDIV constants")
                if kind == "apogee_random_data":
                    raise ValueError("Relocation operand intersects Apogee random fields")
                if kind == "game_prng_state":
                    raise ValueError("Relocation operand intersects game PRNG state")
                if kind == "keyboard_fields":
                    raise ValueError("Relocation operand intersects keyboard fields")
                if kind == "keyboard_name_text":
                    raise ValueError("Relocation operand intersects keyboard name text")
                if kind == "watcom_ctype_table":
                    raise ValueError("Relocation operand intersects character classification data")
                if kind == "player_gun_fields":
                    raise ValueError("Relocation operand intersects player/gun fields")
                if kind == "text2_pointers" and (site < start or site + width > end or (site - start) % 4 or relocation[1] != 7 or relocation[3] != 3):
                    raise ValueError("Text2 relocation must match a full object-3 pointer slot")
                if kind in ("fixed_sine_table", "crc16_lookup"):
                    raise ValueError("Relocation operand intersects generated lookup data")
                if kind == "realmode_serial_storage":
                    raise ValueError("Relocation operand intersects serial storage")
                if kind in ("command_line_prefixes", "dll_lx_signature_defaults", "title_skull_deadlines"):
                    raise ValueError("Relocation operand intersects named static fields")
                if kind == "debugger_signature":
                    raise ValueError("Relocation operand intersects debugger signature")
                if kind in ("watcom_startup_notice", "watcom_console_name", "watcom_saved_ds"):
                    raise ValueError("Relocation operand intersects startup data fields")
                if kind == "watcom_begtext_anchor" and (site != start or relocation[1:5] != [7, 0, 1, 3]):
                    raise ValueError("Startup anchor requires its relocated BEGTEXT pointer")
                if kind == "bigint_powers":
                    raise ValueError("Relocation operand intersects immutable BigInt powers")
                if kind == "map_menu_data":
                    raise ValueError("Relocation operand intersects immutable map records")
                if kind == "radix_digits":
                    raise ValueError("Relocation operand intersects immutable radix digits")
                if kind == "emu387_data":
                    raise ValueError("Relocation operand intersects immutable emulator data")
                if kind == "switch_values":
                    raise ValueError("Relocation operand intersects immutable switch values")
                if kind == "midi_pitch_table":
                    raise ValueError("Relocation operand intersects immutable MIDI pitch data")
                if kind in ("alignment", "zero_alignment"):
                    raise ValueError("Relocation operand intersects alignment instructions")
                if kind in ("dispatch_targets", "nullable_dispatch_targets", "terminal_dispatch_targets") and (site < start or site + 4 > end + (kind == "terminal_dispatch_targets" and terminal) or (site - start) % 4 or relocation[1] != 7 or relocation[3] != 1):
                    raise ValueError("Relocation operand must match a complete dispatch slot with a code-pointer target")
        if kind == "dispatch_targets":
            if size % 4 or any(site not in relocation_sites for site in range(start, end, 4)):
                raise ValueError("Dispatch data must contain relocated code-pointer entries")
        elif kind == "terminal_dispatch_targets":
            if not terminal or end != span["size"] or size % 4 != 3 or any(site not in relocation_sites for site in range(start, end, 4)):
                raise ValueError("Terminal dispatch requires complete slots and one EOF high zero")
        elif kind == "chipd32_constants":
            expected = bytes(i if i in range(1, 14, 3) else 0 for i in range(16)) + pack("<3f", 0.9375, 1.0625, 2**63)
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("FDIV constants differ from typed scale factors and risk indices")
        elif kind == "apogee_random_data":
            expected = audio_random_bytes()
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Random data differs from the published Apogee declaration")
        elif kind == "game_prng_state":
            expected = pack("<3I", 0, 0x11111111, 0x01010101)
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Game PRNG state differs from its three named initializers")
        elif kind == "keyboard_fields":
            expected = keyboard_bytes(row.get("part"))
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Keyboard fields differ from published declarations and key semantics")
        elif kind == "watcom_ctype_table":
            expected = ctype_bytes()
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Character table differs from default-locale ASCII rules")
        elif kind == "player_gun_fields":
            bindings = span.get("bindings", {})
            group = player_gun_group(row.get("unit"), row.get("part"))
            expected = b"".join(field.body for field in group)
            origin = span.get("object_relative_offset", span["offset"])
            if (span.get("object") != 3 or origin + start != bindings.get("MODULE_ORG", -1) + group[0].offset or
                    size != len(expected) or (code is not None and code[start:end] != expected)):
                raise ValueError("Player/gun fields differ from typed initializer layout")
        elif kind in ("keyboard_name_text", "keyboard_name_pointers"):
            model = restored_names(row.get("release"))
            if kind == "keyboard_name_text":
                group = selected_text(model, row.get("part"))
                expected, origin = b"".join(field.body for field in group), group[0].offset
            else:
                expected, origin = model.bank, model.bank_offset
                allowed = {start + site: [7, 0, 3, int.from_bytes(expected[site:site + 4], "little")]
                           for site in range(0, len(expected), 4)}
                present = set()
                for reloc in span["relocations"]:
                    if start <= reloc[0] < end:
                        if reloc[0] not in allowed or reloc[1:5] != allowed[reloc[0]]:
                            raise ValueError("Keyboard name slot needs its exact object-3 pointer")
                        present.add(reloc[0])
                if present != set(allowed):
                    raise ValueError("Keyboard name pointer slot is missing")
            if (span.get("object") != 3 or span.get("object_relative_offset", span["offset"]) + start != origin or
                    size != len(expected) or (code is not None and code[start:end] != expected)):
                raise ValueError("Keyboard name data differs from text layout and alias order")
        elif kind == "aila_runtime_fields":
            verify_aila_fields(span, row, code)
        elif kind in ("gtl_prefix_buffer", "file_name_slots", "cinema_palette_pointers"):
            verify_storage(span, row, code)
        elif kind in ("timezone_runtime_fields", "cinema_scene_fields", "status_item_sequence_offsets"):
            verify_timezone_scene_fields(span, row, code)
        elif kind in ("formatted_diagnostic_fields", "zone_script_state_fields"):
            verify_diagnostics_state_fields(span, row, code)
        elif kind in ("remaining_literal_fields", "fixed_text_signature_fields"):
            verify_remaining_literal_fields(span, row, code)
        elif kind in ("subsystem_state_fields", "variant_literal_fields"):
            verify_variant_state_fields(span, row, code)
        elif kind == "crossversion_debug_text_fields":
            verify_crossversion_debug_fields(span, row, code)
        elif kind == "retained_network_text_fields":
            verify_retained_network_text_fields(span, row, code)
        elif kind == "retained_game_global_fields":
            verify_retained_game_global_fields(span, row, code)
        elif kind == "september_net_diagnostic_fields":
            verify_september_net_diagnostic_fields(span, row, code)
        elif kind == "mact_random_tail_fields":
            verify_mact_random_tail_fields(span, row, code)
        elif kind == "compiler_buffer_residue":
            verify_compiler_buffer_residue_fields(span, row, code)
        elif kind == "actor_action_table_fields":
            verify_actor_action_fields(span, row, code)
        elif kind == "actor_action_next_fields":
            verify_actor_action_next_fields(span, row, code)
        elif kind in ("watcom_calendar_fields", "status_runtime_fields"):
            verify_calendar_status_fields(span, row, code)
        elif kind in ("xmidi_timbre_template_fields", "actor_scalar_default_fields", "actor_scalar_dos_fields"):
            verify_xmidi_actor_fields(span, row, code)
        elif kind == "watcom_float_runtime_fields":
            verify_float_runtime_fields(span, row, code)
        elif kind == "lava_action_fields":
            verify_lava_action_fields(span, row, code)
        elif kind == "watcom_dos_runtime_fields":
            verify_dos_runtime_fields(span, row, code)
        elif kind == "ega_palette_fields":
            verify_ega_palette_fields(span, row, code)
        elif kind == "watcom_library_fields":
            verify_watcom_library_fields(span, row, code)
        elif kind == "light_palette_fields":
            verify_light_palette_fields(span, row, code)
        elif kind == "watcom_math_runtime_fields":
            verify_math_runtime_fields(span, row, code)
        elif kind == "object_initial_fields":
            verify_object_initial_fields(span, row, code)
        elif kind == "watcom_scan_stack_fields":
            verify_scan_stack_fields(span, row, code)
        elif kind == "watcom_final_scalar_fields":
            verify_final_scalar_fields(span, row, code)
        elif kind == "hmi_hex_fields":
            verify_hmi_hex_fields(span, row, code)
        elif kind in SLOT_CONTROL_KINDS.values():
            verify_slot_control_fields(span, row, code)
        elif kind in COMMAND_LITERAL_KINDS.values():
            verify_command_literal_fields(span, row, code)
        elif kind in MILES_DEBUG_KINDS.values():
            verify_miles_debug_fields(span, row, code)
        elif kind in SESSION_TEXT_KINDS.values():
            verify_session_text_fields(span, row, code)
        elif kind in REMAINING_STATE_KINDS.values():
            verify_remaining_state_fields(span, row, code)
        elif kind in ('engine_scalar_fields', 'engine_cache_lock_fields', 'network_scalar_fields', 'serial_net_counter_fields'):
            verify_engine_network_fields(span, row, code)
        elif kind in ("file_util_fields", "input_state_fields"):
            verify_file_input_fields(span, row, code)
        elif kind == "miles_protocol_text_fields":
            verify_miles_protocol_fields(span, row, code)
        elif kind == "retained_typed_initializers":
            verify_retained_typed_fields(span, row, code)
        elif kind == "retained_key_state_fields":
            verify_retained_key_state_fields(span, row, code)
        elif kind == "object_private_state_fields":
            verify_object_private_fields(span, row, code)
        elif kind in ("setup_filename_buffer", "watcom_errno_data"):
            verify_runtime_data(span, row, code)
        elif kind in ("pcx_capture_header", "vga16_capture_palette"):
            verify_capture_data(span, row, code)
        elif kind == "sound_file_text_literals":
            verify_sound_text(span, row, code)
        elif kind in ("item_animation_info", "item_magic_costs"):
            verify_item_fields(span, row, code)
        elif kind in ("runlist_function_pointers", "runlist_radial_counter"):
            verify_runlist_data(span, row, code)
        elif kind == "sound_file_pointers":
            verify_sound_files(span, row, code)
        elif kind in ("ail_pan_graph", "watcom_iomode_fields", "watcom_pow10_table"):
            verify_small_table(span, row, code)
        elif kind in ("config_pointer_bank", "sequence_name_pointers"):
            verify_pointer_bank(span, row, code)
        elif kind == "pointer_bank_text_literals":
            verify_pointer_text(span, row, code)
        elif kind == "watcom_stdio_fields":
            verify_stdio_fields(span, row, code)
        elif kind == "watcom_init_records":
            expected, pointers = runtime_records(span.get("bindings", {}))
            origin = span.get("object_relative_offset", span["offset"])
            if (span.get("object") != 3 or origin + start != span["bindings"].get("CODE_ORG") or
                    size != len(expected) or bool(span["bindings"]["TERMINAL_HIGH_ZERO"]) != terminal or
                    (code is not None and code[start:end] != expected)):
                raise ValueError("Runtime initializer fields or placement differ")
            allowed = {start + site: [7, 16, 1, target] for site, target in pointers}
            actual_sites = set()
            for reloc in span["relocations"]:
                if start <= reloc[0] < end:
                    if reloc[0] not in allowed or reloc[1:5] != allowed[reloc[0]]:
                        raise ValueError("Runtime record needs its exact code-pointer relocation")
                    actual_sites.add(reloc[0])
            if actual_sites != set(allowed):
                raise ValueError("Runtime record is missing its code-pointer relocation")
        elif kind == "nullable_dispatch_targets":
            if size % 4:
                raise ValueError("Nullable dispatch must contain whole pointer slots")
            if code is not None:
                for site in range(start, end, 4):
                    value = int.from_bytes(code[site:site + 4], "little")
                    if (site in relocation_sites) != bool(value):
                        raise ValueError("Nullable dispatch needs relocated targets or null slots")
        elif kind == "plain_text_literals":
            block = restored_block(row.get("release"), row.get("block"))
            origin = span.get("object_relative_offset", span["offset"])
            if span.get("object") != 3 or origin + start != block.offset or size != len(block.body):
                raise ValueError("Plain-text block extent differs from catalog")
            if code is not None and code[start:end] != block.body:
                raise ValueError("Plain-text fields differ from decoded catalog")
        elif kind in ("text2_pool", "text2_pointers"):
            text = restored_text2(row.get("release"))
            expected = text.pool[:text.text_size] if kind == "text2_pool" else text.pointers
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Text2 field differs from decoded strings and alias order")
            if kind == "text2_pointers":
                for relative in range(0, size, 4):
                    target = int.from_bytes(expected[relative:relative + 4], "little")
                    matches = [reloc for reloc in span["relocations"] if reloc[0] == start + relative]
                    if not matches or any(reloc[1:5] != [7, 0, 3, target] for reloc in matches):
                        raise ValueError("Text2 pointer needs its exact object-3 relocation")
        elif kind in ("fixed_sine_table", "crc16_lookup"):
            expected = packed_fixed_sine() if kind == "fixed_sine_table" else packed_crc16()
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Lookup data differs from its generated formula")
        elif kind == "realmode_serial_storage":
            capacity = 1024
            receive_head = 140 + 18
            receive_buffer = receive_head + 2 + 2 + 1
            transmit_head = receive_buffer + capacity + 4
            transmit_buffer = transmit_head + 2 + 2 + 1
            exports = transmit_buffer + capacity + 4
            expected = bytes(exports - 140) + pack("<8H", receive_head,
                receive_head + 2, receive_head + 4, receive_buffer,
                transmit_head, transmit_head + 2, transmit_head + 4, transmit_buffer)
            if start != 140 or size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Serial storage differs from named ring buffers and offset exports")
        elif kind in ("command_line_prefixes", "dll_lx_signature_defaults", "title_skull_deadlines"):
            if kind == "command_line_prefixes":
                expected = "\\-/".encode("ascii")
            elif kind == "dll_lx_signature_defaults":
                expected = b"  \0\0" * 2
            else:
                expected = pack("<20h", 6, 25, 43, 50, 68, 78, 101, 111, 134, 158, 173, 230, 6000,
                                1629, 2714, 3600, 4688, 6900, 8221, 9400)
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Static data differs from its named fields")
        elif kind == "debugger_signature":
            if size != 6 or (code is not None and code[start:end] != b"WVIDEO"):
                raise ValueError("Debugger signature must be the WVIDEO identifier")
        elif kind == "watcom_begtext_anchor":
            matching = [reloc for reloc in span["relocations"] if reloc[0] == start]
            if size != 4 or len(matching) != 1 or matching[0][1:5] != [7, 0, 1, 3]:
                raise ValueError("Startup anchor requires its relocated BEGTEXT pointer")
            if code is not None and code[start:end] != pack("<I", 3):
                raise ValueError("Startup anchor differs from BEGTEXT offset")
        elif kind in ("watcom_startup_notice", "watcom_console_name", "watcom_saved_ds"):
            if kind == "watcom_startup_notice":
                year = span.get("bindings", {}).get("WATCOM_COPYRIGHT_LAST_YEAR")
                if year not in (1994, 1995):
                    raise ValueError("Unsupported Watcom startup copyright year")
                expected = ("WATCOM C/C++32 Run-Time system. (c) Copyright by "
                            f"WATCOM International Corp. 1988-{year}. All rights reserved.").encode("ascii")
            else:
                expected = b"con\0" if kind == "watcom_console_name" else pack("<H", 0)
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Startup data differs from its named fields")
        elif kind == "bigint_powers":
            values = (0, *(10 ** exponent for exponent in range(20)), (1 << 64) - 1)
            expected = b"".join(pack("<II", value >> 32, value & 0xffffffff) for value in values)
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("BigInt powers differ from high/low dword records")
        elif kind == "map_menu_data":
            expected = packed_records()
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Map records differ from the typed layout")
        elif kind == "radix_digits":
            expected = ("".join(chr(i) for i in range(48,58)) +
                        "".join(chr(i) for i in range(97,123)) + "\0").encode("ascii")
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Radix digit table differs from the lowercase base-36 alphabet")
        elif kind == "emu387_data":
            expected = layout_bytes(row.get("layout"))
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("Emulator data differs from its typed layout")
        elif kind == "switch_values":
            if size % 2:
                raise ValueError("Switch values must be complete 16-bit case IDs")
            if code is not None:
                values = [int.from_bytes(code[site:site + 2], "little") for site in range(start, end, 2)]
                if not values or values[-1] != 0 or values != sorted(set(values), reverse=True):
                    raise ValueError("Switch case IDs must be distinct, descending, and end in zero")
        elif kind == "midi_pitch_table":
            expected = packed_table()
            if size != len(expected) or (code is not None and code[start:end] != expected):
                raise ValueError("MIDI pitch data differs from the generated table")
        elif kind == "zero_alignment":
            boundary = row.get("boundary")
            absolute = span["offset"] + start
            if boundary not in (2, 4, 16) or size != (-absolute) % boundary:
                raise ValueError("Zero alignment must minimally reach its declared boundary")
            if code is not None and any(code[start:end]):
                raise ValueError("Nonzero bytes in declared zero alignment")
        elif kind == "alignment":
            if code is not None:
                cursor = start
                while cursor < end:
                    opcode = code[cursor]
                    if opcode == 0x90:
                        cursor += 1
                    elif opcode in (0x89, 0x8b, 0x87) and cursor + 2 <= end:
                        modrm = code[cursor + 1]
                        if modrm >> 6 != 3 or ((modrm >> 3) & 7) != (modrm & 7):
                            raise ValueError("Alignment MOV/XCHG changes a register")
                        cursor += 2
                    elif opcode == 0x8d and cursor + 2 <= end:
                        modrm = code[cursor + 1]
                        mode, base, register = modrm >> 6, modrm & 7, (modrm >> 3) & 7
                        length = 2
                        if base == 4:
                            if cursor + 3 > end or (code[cursor + 2] >> 3) & 7 != 4:
                                raise ValueError("Alignment LEA has a nonzero index")
                            base = code[cursor + 2] & 7
                            length += 1
                        displacement = {0: 0, 1: 1, 2: 4}.get(mode)
                        if displacement is None or (mode == 0 and base == 5) or register != base or cursor + length + displacement > end or any(code[cursor + length:cursor + length + displacement]):
                            raise ValueError("Alignment LEA changes a register")
                        cursor += length + displacement
                    else:
                        raise ValueError("Unrecognized module alignment instruction")
        else:
            raise ValueError("Unknown module data range kind")
    return ranges


def verify_module_relocations(code, span, image=None):
    module_data_ranges(span, code)
    expected = span["relocations"]
    arity = len(expected[0]) if expected else 6
    if arity not in (5, 6) or any(len(row) != arity for row in expected):
        raise ValueError("Invalid module relocation descriptor")
    keys = [tuple(row) if arity == 6 else row[0] for row in expected]
    if expected != sorted(expected) or len(set(keys)) != len(expected):
        raise ValueError("Unsorted or duplicate module relocation sites")
    operands = {}
    terminal = terminal_high_zero(span)
    short_sites = set()
    for row in expected:
        site, kind, flags, obj, target = row[:5]
        if not ((kind == 7 and flags in (0, 16)) or (kind == 2 and flags == 0)) or obj not in (1, 2, 3):
            raise ValueError("Unsupported module relocation")
        width = 2 if kind == 2 else 4
        short = (terminal and len(code) == span["size"] and site >= 0 and site == len(code) - 3 and
                 (kind, flags, obj) == (7, 16, 1) and 0 <= target < (1 << 24))
        if not (0 <= site <= len(code) - width or short) or int.from_bytes(code[site:site + width], "little") != target:
            raise ValueError(f"{span['source']}: generated relocation operand mismatch at {site:#x}")
        if short:
            short_sites.add(site)
        if site in operands and operands[site] != row[1:5]:
            raise ValueError("Conflicting module relocation operands")
        operands[site] = row[1:5]
        if arity == 6:
            absolute = span["offset"] + site
            if row[5] not in (absolute // 4096, (absolute + width - 1) // 4096):
                raise ValueError("Module relocation record belongs to an unrelated page")
    if terminal and len(short_sites) != 1:
        raise ValueError("Implicit high zero must describe exactly one three-byte EOF operand")
    if image is not None:
        if terminal and span["offset"] + len(code) != len(image.payload):
            raise ValueError("Implicit high zero is not at physical payload EOF")
        zero_ranges = [(span["offset"] + row["offset"], span["offset"] + row["offset"] + row["size"])
                       for row in span.get("data_ranges", []) if row["kind"] == "zero_alignment"]
        actual = []
        start, end = span["offset"], span["offset"] + span["size"]
        for page, records in enumerate(image.fixup_pages):
            for kind, flags, offset, obj in records:
                site = page * 4096 + offset
                if kind == 7 and obj == span.get("object", 1):
                    target = target_operand(image.payload, site)
                    if obj != 1:
                        target += image.object_offset(obj)
                    if any(left <= target < right for left, right in zero_ranges):
                        raise ValueError("Reference code pointer targets declared zero alignment")
                if start <= site < end:
                    width = 2 if kind == 2 else 4
                    operand = int.from_bytes(image.payload[site:site + width], "little")
                    row = [site - start, kind, flags, obj, operand]
                    actual.append(row + [page] if arity == 6 else row)
        if sorted(actual) != expected:
            raise ValueError(f"{span['source']}: reference LE relocation sites/targets differ")
