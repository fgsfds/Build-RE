"""MemCheck runtime entries, shared exits and ES preservation."""
from dataclasses import replace
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest

import memcheck_layout as mc

import code_attribution as coverage
from omf_fixups import Fixup
import verify_control as control


class MemCheckRuntimeTests(unittest.TestCase):
    def test_exception_and_stack_entry_bindings(self):
        for base, entries in ((mc.EXCEPTION_BASE, mc.EXCEPTIONS),
                              (mc.HANDLER_BASE, mc.HANDLERS)):
            for name, entry in mc.exports(base, entries).items():
                for owner, imports in control.C_SYMBOL_BINDINGS.items():
                    if name in imports:
                        with self.subTest(owner=owner, symbol=name):
                            self.assertEqual(imports[name], entry)
        self.assertEqual(control.C_SYMBOL_BINDINGS["mc_exceptions"], mc.C_IMPORTS)
        self.assertNotIn("mc_exceptions", control.C_CODE_PATCHES)

    @unittest.skipUnless(os.name == "nt", "requires the pinned Windows NASM")
    def test_dpmi_fields_and_continuations(self):
        source = control.ROOT / "src/mc_handlers.asm"
        with tempfile.TemporaryDirectory() as temp:
            obj = Path(temp) / "handlers.obj"
            subprocess.run([control.INPUTS / "nasm/nasm.exe", *mc.ASM_FLAGS,
                            source, "-o", obj], check=True)
            compiled = control.parse_c_object("mc_handlers", obj.read_bytes())
        mc.check_object("mc_handlers", compiled)
        code, fields, names, sections, publics = compiled
        for candidate in ((code, fields[:-1], names, sections, publics),
                          (code, fields, names, sections, publics[1:]),
                          (code, [replace(fields[0], frame=(1, 2)), *fields[1:]],
                           names, sections, publics)):
            with self.assertRaises(ValueError):
                mc.check_object("mc_handlers", candidate)
        for site in (340, 411):
            altered = bytearray(code)
            altered[site] ^= 1
            with self.assertRaisesRegex(ValueError, "continuations"):
                mc.check_object("mc_handlers", (altered, *compiled[1:]))
        self.assertEqual(mc.handler_padding(code), 3)
        for site in (0, 656, 657, 658, 659, 0x8c4b1 - mc.HANDLER_BASE):
            altered = bytearray(code)
            altered[site] ^= 1
            with self.assertRaises(ValueError):
                mc.handler_padding(altered)

    def test_guard_pattern_and_consumers(self):
        data = bytes.fromhex("eadfafae") * 4
        image = SimpleNamespace(fixups={
            site: SimpleNamespace(target_object=1, target_offset=0x529b5)
            for site in (0x63acb, 0x63b0f, 0x63b2b)
        })
        self.assertEqual(mc.guard_data(data, image), 16)
        with self.assertRaises(ValueError):
            mc.guard_data(data[:-1] + b"\0", image)
        image.fixups[0x63b2b].target_object = 3
        with self.assertRaises(ValueError):
            mc.guard_data(data, image)

    def test_source_tracking_and_checked_format(self):
        spans = {n: (a, size) for n, a, size, _ in control.CODE}
        for caller, public, name, entry in (
                ("mc_start_runtime", "MC_SET_SOURCE", "mc_set_source", (0x5d849, 96)),
                ("mc_checked_strcpy", "MC_SET_LOCATION", "mc_set_location", (0x5d8a9, 35)),
                ("mc_log_settings", "_mc_format", "mc_format", (0x5d8cc, 167)),
                ("mc_initialize_runtime", "mc_bootstrap_reset_", "mc_bootstrap_reset", (0x629c5, 136)),
                ("main", "debug_fill_", "mc_checked_fill", (0x5bf59, 55)),
                ("animate_sprites", "debug_copy_", "mc_checked_copy", (0x5e9ab, 46)),
                ("mc_checked_fill", "mc_fill_", "mc_fill", (0x61915, 74)),
                ("mc_checked_copy", "mc_copy_", "mc_copy", (0x61e3b, 81)),
        ):
            with self.subTest(caller=caller, public=public):
                self.assertEqual(spans[name], entry)
                self.assertEqual(control.C_SYMBOL_BINDINGS[caller][public], (1, entry[0] - 0x10000))
                self.assertNotIn(name, control.C_CODE_PATCHES)
        bindings = control.C_SYMBOL_BINDINGS
        self.assertEqual(bindings["mc_set_location"]["MC_SET_SOURCE"],
                         bindings["mc_start_runtime"]["MC_SET_SOURCE"])
        self.assertEqual(bindings["mc_format"]["mc_format_arguments_"],
                         bindings["mc_checked_format"]["mc_format_arguments_"])
        self.assertEqual(bindings["mc_bootstrap_reset"]["mc_save_segments_"], (1, 0x7c364))
        self.assertEqual(bindings["mc_copy"]["mc_write_bytes_"],
                         bindings["mc_bootstrap_reset"]["mc_write_bytes_"])
        for target in ("mc_enter_preserved", "mc_leave_preserved", "mc_slow_active"):
            self.assertEqual(bindings["mc_copy"][target + "_"], (1, spans[target][0] - 0x10000))
        self.assertEqual(spans["mc_is_checking"], (0x620e8, 55))
        self.assertEqual(spans["mc_slow_active"], (0x6211f, 37))
        self.assertNotIn("mc_is_checking", control.C_CODE_PATCHES)
        self.assertNotIn("mc_slow_active", control.C_CODE_PATCHES)

    def test_final_callback_and_reporting(self):
        spans = {n: (a, size) for n, a, size, _ in control.CODE}
        bindings = control.C_SYMBOL_BINDINGS
        for name in ("mc_set_final_callback", "mc_rocket_mode", "mc_report_formatted",
                     "mc_default_final_callback"):
            self.assertNotIn(name, control.C_CODE_PATCHES)
        setter = bindings["mc_set_final_callback"]
        self.assertEqual(setter["_mc_final_callback"], bindings["mc_stop_runtime"]["_mc_final_callback"])
        self.assertEqual(spans["mc_default_final_callback"], (0x62a8e, 1))
        self.assertEqual(setter["mc_default_final_callback_"], (1, 0x52a8e))
        slot = setter["_mc_final_callback"][1] + 0xa0000
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_final_hook"], (slot, 4, 1))
        symbol, routine, initial = control.MC_DATA_CALLBACKS["mc_final_hook"]
        self.assertEqual(symbol, "mc_default_final_callback_")
        self.assertEqual(initial, bytes(4))
        self.assertEqual(spans[routine][0], control.OBJECTS[0].base + setter[symbol][1])
        for name in ("mc_start_runtime", "mc_log_settings"):
            self.assertEqual(bindings["mc_rocket_mode"]["_mc_flags1"], bindings[name]["_mc_flags1"])
        report = bindings["mc_report_formatted"]
        for symbol in ("MC_ENTER", "mc_format_arguments_", "mc_leave_"):
            self.assertEqual(report[symbol], bindings["mc_format"][symbol])
        for symbol in ("_mc_callback_depth", "_mc_enabled", "_mc_report"):
            self.assertEqual(report[symbol], bindings["mc_start_runtime"][symbol])

    def test_report_and_startup_callback_targets(self):
        entries = {n: (a, size) for n, a, size, _ in control.CODE}
        bindings = control.C_SYMBOL_BINDINGS
        pointers = {site: field for _, _, _, fields in control.remaining_data()
                    for site, field in fields.items()}
        self.assertEqual(entries["mc_auto_stop"], (0x88e92, 44))
        self.assertNotIn("mc_auto_stop", control.C_PADDING_SYMBOLS)
        self.assertEqual(entries["mc_default_initialization"], (0x88ebe, 1))
        for slot, target in ((0xb4ea6, "mc_auto_stop"), (0xb4874, "mc_default_initialization"),
                             (0xb4848, "mc_error_callback")):
            self.assertEqual(pointers[slot], (7, 16, 1, entries[target][0] - 0x10000))
        self.assertEqual(bindings["mc_start_runtime"]["_mc_initialization_callback"], (3, 0x14874))
        for name in ("mc_message", "mc_set_message_handler", "mc_get_message_handler",
                     "mc_initialize_runtime"):
            self.assertEqual(bindings[name]["_mc_message_handler"], (3, 0x14848))
        self.assertEqual(bindings["mc_start_runtime"]["MC_SET_MESSAGE_HANDLER"], (1, 0x7248c))
        self.assertEqual(bindings["mc_message_active"]["_mc_message_busy"], (3, 0xd2a4))
        self.assertEqual(bindings["mc_message"]["_mc_message_busy"], (3, 0xd2a4))
        self.assertEqual(bindings["mc_report"]["_mc_log_busy"], (3, 0xd2a5))
        self.assertEqual(bindings["mc_check_nulls"]["mc_message_active_"], (1, 0x63490))

    def test_diagnostic_and_allocator_calls(self):
        entries = {n: (1, a - 0x10000) for n, a, _, _ in control.CODE}
        calls = {
            "mc_report": {"MC_LOG_WRITE": "mc_log_write", "MC_MESSAGE": "mc_message"},
            "mc_note_source": {"MC_SET_SOURCE": "mc_set_source", "MC_ENTER": "mc_enter",
                               "mc_leave_": "mc_leave"},
            "mc_strncpy": {"MC_CHECK_BUFFERS": "mc_check_buffers", "mc_slow_active_": "mc_slow_active"},
            "mc_diagnostic": {"_mc_report": "mc_report"},
            "user_get_memory": {"debug_allocate_": "debug_allocate"},
            "user_free_memory": {"debug_free_": "debug_free"},
            "debug_allocate": {"MC_SET_SOURCE": "mc_set_source", "mc_allocate_": "mc_allocate"},
            "debug_free": {"MC_SET_SOURCE": "mc_set_source", "mc_free_": "mc_free"},
            "allocate_handle_memory": {"mc_calloc16_": "mc_calloc16"},
            "release_handle_memory": {"mc_free_forward_": "mc_free_forward"},
        }
        for caller, targets in calls.items():
            for symbol, target in targets.items():
                with self.subTest(caller=caller, target=target):
                    self.assertEqual(control.C_SYMBOL_BINDINGS[caller][symbol], entries[target])

    def test_packed_report_and_operation_pointers(self):
        for unit, start, size, count, first, end in (
                ("mc_report_strings", 0xAB234, 1436, 45, 4, 1251),
                ("mc_trace_strings", 0xAB895, 1459, 95, 195, 1072)):
            slots = [f"_word{i}" for i in range(count)]
            raw = bytearray(size)
            cursor = first
            local, fixes, expected = {}, [], {}
            for i, label in enumerate(slots):
                local[label] = cursor
                site = end + 4 * i
                length = 0 if count == 45 and i in (21, 24) else 2
                if i == count - 1:
                    length = end - cursor - 1
                raw[cursor:cursor + length] = b"x" * length
                expected[start + site] = (7, 0, 3, start - 0xA0000 + cursor)
                fixes.append(Fixup(4, site, 4, 9, False, (1, 2), (2, i + 1), 0))
                cursor += length + 1
            part = dict(data=raw, local_symbols=local)

            def relocate(fields=fixes):
                return control.mc_text_span(unit, part, fields, [None, *slots])

            _, pointer, data, refs = relocate()
            self.assertEqual((pointer, refs), (start, expected))
            self.assertEqual(data[:end], raw[:end])
            for site, (_, _, _, dest) in refs.items():
                self.assertEqual(int.from_bytes(data[site-start:site-start+4], "little"), dest)
            for change in (dict(segment=1), dict(location=1), dict(width=2), dict(displacement=1),
                           dict(offset=end + 1), dict(relative=True), dict(frame=(1, 1)),
                           dict(target=(2, 2)), dict(target=(0, 4))):
                with self.subTest(unit=unit, change=change), self.assertRaisesRegex(ValueError, "pointer"):
                    relocate([replace(fixes[0], **change), *fixes[1:]])
            local[slots[1]] += 1
            with self.assertRaisesRegex(ValueError, "pointer"):
                relocate()
            local[slots[1]] -= 1
            raw[first] = 0
            with self.assertRaisesRegex(ValueError, "empty"):
                relocate()
            raw[first] = ord("x")
            raw[end] = 1
            with self.assertRaisesRegex(ValueError, "pointer"):
                relocate()

    def test_local_omf_index_rejects_a_global_with_the_same_name(self):
        record = b"\x06\0\3key\0\0"
        self.assertEqual(control.read_externals(b"\xb4" + record, local_only=True), [None, "key"])
        self.assertEqual(control.read_externals(b"\x8c" + record), [None, "key"])
        with self.assertRaisesRegex(ValueError, "local OMF"):
            control.read_externals(b"\x8c" + record, local_only=True)

    def test_report_users_distinguish_roles_and_runtime_placements(self):
        symbols = control.C_SYMBOL_BINDINGS
        self.assertEqual(mc.ASM_IMPORTS["_mc_fault_cs"], (3, 0xB234))
        self.assertEqual(symbols["mc_report_one_allocation"]["_mc_buffer_role"], (3, 0xB73F))
        self.assertEqual(symbols["mc_check_record_range"]["_mc_msg_bounds_detail"], (3, 0xB757))
        self.assertEqual(symbols["mc_report_one_allocation"]["_mc_msg_allocation"], (3, 0xB75B))
        self.assertEqual(symbols["mc_operation_name"]["_fstrlen_"], (1, 0x52A4D))
        self.assertEqual(symbols["mc_operation_name"]["_fmemcpy_"], (1, 0x52A66))
        self.assertEqual(symbols["mc_initialize_allocation"]["_fmemset_"], (1, 0x65CC3))
        self.assertEqual(control.BSS_UNITS["mc_operation_bss"]["_mc_operation_buffer"], (0x21EABC, 20))

    def test_options_and_counter_boundaries(self):
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_report_strings"], (0xab234, 1436, 37))
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_trace_strings"], (0xab895, 1459, 7))
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_final_hook"], (0xabe48, 4, 1))
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_heap_state"], (0xabe64, 8, 2))
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_operation_hooks"], (0xad34c, 8, 2))
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_state"], (0xab7d0, 197, 43))
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_message_state"], (0xad2a4, 2, 2))
        reset = control.C_SYMBOL_BINDINGS["mc_bootstrap_reset"]
        self.assertEqual(reset["_mc_options"], (3, 0xb806))
        self.assertEqual(reset["_mc_counters"], (3, 0xb83c))
        self.assertEqual(reset["_mc_enabled"], (3, reset["_mc_counters"][1] + 84))
        labels = [(4, 0, "_mc_message_busy"), (4, 1, "_mc_log_busy")]
        part = dict(name="_DATA", cls="DATA", data=bytes(2), initialized=b"\1\1")
        obj = (b"", [], [None], [None] * 4 + [part], labels)
        self.assertEqual(control.game_state_span("mc_message_state", obj)[1], 0xad2a4)
        with self.assertRaisesRegex(ValueError, "symbols"):
            control.game_state_span("mc_message_state", (*obj[:-1], [(i, 1 - p, n) for i, p, n in labels]))
        part["initialized"] = b"\1\0"
        with self.assertRaisesRegex(ValueError, "storage"):
            control.game_state_span("mc_message_state", obj)

    def test_direct_entries(self):
        spans = {n: (a, size) for n, a, size, _ in control.CODE}
        # The entire RET 12 belongs to the Pascal startup routine.
        self.assertEqual(spans["mc_start_runtime"], (0x73a81, 563))
        self.assertEqual(spans["mc_stop_runtime"], (0x73cb4, 203))
        self.assertEqual(spans["mc_stack_trace"], (0x737de, 105))
        self.assertEqual(spans["mc_dispatch_stack_failure"], (0x73847, 39))
        for caller, target in (("mc_auto_stop", "mc_stop_runtime"),
                               ("mc_signal_stack_failure", "mc_dispatch_stack_failure"),
                               ("mc_initialize_runtime", "mc_bootstrap_noop"),
                               ("mc_log_settings", "mc_append_text")):
            with self.subTest(caller=caller):
                self.assertEqual(control.C_SYMBOL_BINDINGS[caller][target + "_"],
                                 (1, spans[target][0] - 0x10000))
                self.assertNotIn(target, control.C_CODE_PATCHES)

    def test_allocation_and_trace_calls(self):
        entries = {name: (1, address - 0x10000) for name, address, _, _ in control.CODE}
        targets = {
            "mc_calloc": {"MC_ENTER": "mc_enter", "MC_ADD_ALLOCATION": "mc_add_allocation"},
            "mc_realloc_compat": {"MC_LOOKUP_ALLOCATION": "mc_lookup_allocation",
                                  "MC_REMOVE_ALLOCATION": "mc_remove_allocation"},
            "mc_trace_event": {"_mc_log_printf": "mc_log_printf", "mc_log_flush_": "mc_log_flush"},
            "mc_heap_trace": {"MC_RAISE": "mc_raise", "_mc_report": "mc_report"},
        }
        for name, calls in targets.items():
            with self.subTest(name=name):
                self.assertNotIn(name, control.C_CODE_PATCHES)
                self.assertIn(name, control.C_NO_REORDER)
                bindings = control.C_SYMBOL_BINDINGS[name]
                self.assertEqual(bindings["mc_context_"], entries["mc_context"])
                for label, target in calls.items():
                    self.assertEqual(bindings[label], entries[target])
        for symbol in ("_mc_guard_width", "_mc_allocation_sequence", "_mc_msg_nomemory"):
            self.assertEqual(control.C_SYMBOL_BINDINGS["mc_calloc"][symbol],
                             control.C_SYMBOL_BINDINGS["mc_realloc_compat"][symbol])

    def test_stack_diagnostic_calls_and_far_base(self):
        entries = {name: (1, address - 0x10000) for name, address, _, _ in control.CODE}
        calls = {
            "mc_log_stack_base": {"main_": "main", "_mc_log_printf": "mc_log_printf"},
            "mc_trace_stack": {"MC_ENTER": "mc_enter", "mc_leave_": "mc_leave",
                               "mc_log_stack_base_": "mc_log_stack_base"},
            "mc_report_stack_margin": {"mc_context_": "mc_context", "_mc_report": "mc_report",
                                       "mc_log_flush_": "mc_log_flush"},
            "mc_trace_error": {"MC_TRACE_STACK": "mc_trace_stack", "MC_SET_SOURCE": "mc_set_source",
                               "mc_get_last_operation_": "mc_get_last_operation",
                               "_mc_print_line": "mc_print_line"},
            "mc_error_callback": {"_mc_trace_error": "mc_trace_error"},
        }
        for caller, references in calls.items():
            with self.subTest(caller=caller):
                self.assertNotIn(caller, control.C_CODE_PATCHES)
                for symbol, target in references.items():
                    self.assertEqual(control.C_SYMBOL_BINDINGS[caller][symbol], entries[target])
        # The metric dispatch table precedes the public entry by seven dwords.
        metric = entries["mc_stack_metric"][1]
        self.assertEqual(control.C_SYMBOL_BINDINGS["mc_report_stack_margin"]["MC_STACK_METRIC"],
                         (1, metric + 28))

    def test_shared_return_and_conversion(self):
        contexts = (
            ("mc_is_checking", 92, ((62, b"\x74", 52), (71, b"\x75", 52),
                                    (88, b"\x74", 52), (90, b"\xeb", 18))),
            ("mc_has_environment", 504, ((67, b"\x75", 59), (76, b"\x74", 59),
                                         (470, b"\x0f\x84", 59))),
            ("mc_stack_failed", 158, ((21, b"\x74", 13), (117, b"\x77", 13))),
            ("mc_logging_enabled", 31, ((29, b"\xeb", 7),)),
        )
        for lead, size, jumps in contexts:
            group, = [g for g in control.SHARED_C_GROUPS if g[0][0] == lead]
            labels = [(1, offset, label) for _, label, offset in group]
            symbols, fixes = [None], []
            for member, _, _ in group:
                for site, symbol, relative in control.SHARED_C_REFS[member]:
                    symbols.append(symbol)
                    fixes.append(Fixup(1, site, 4, 9, relative, (5, None),
                                       (2, len(symbols) - 1), 0))
            raw = bytearray(size)
            for site, opcode, dest in jumps:
                start = site + len(opcode)
                after = start + (4 if len(opcode) == 2 else 1)
                raw[site:start] = opcode
                raw[start:after] = (dest - after).to_bytes(after - start, "little", signed=True)
            args = (raw, fixes, symbols, [None, {"cls": "CODE"}], labels)
            for member, _, offset in group:
                code, rebased = control.split_shared_c_context(member, *args)
                self.assertEqual(code, raw[offset:offset + len(code)])
                self.assertEqual([f.offset + offset for f in rebased],
                                 [row[0] for row in control.SHARED_C_REFS[member]])
            for site, opcode, _ in jumps:
                for at in (site, site + len(opcode)):
                    raw[at] ^= 1
                    with self.subTest(lead=lead, at=at), self.assertRaisesRegex(ValueError, "transfer"):
                        control.split_shared_c_context(lead, *args)
                    raw[at] ^= 1

    def test_shared_tree_stack_and_null_state(self):
        bindings = control.C_SYMBOL_BINDINGS
        for name, offset, callers in (
            ("_mc_tree_key", 0x23CACC, "tree_open tree_insert tree_read_current tree_find tree_step"),
            ("_mc_tree_handle", 0xD3EC, "tree_open tree_close tree_insert tree_delete tree_find tree_first"),
            ("_mc_tree_count_value", 0xD3F0, "tree_open tree_insert tree_delete tree_count"),
            ("_mc_tree_status_value", 0xD3F4, "tree_open tree_insert tree_delete tree_step tree_status"),
            ("_mc_default_directory", 0x82AA, "tree_open make_tree_filename"),
            ("_mc_tree_error_strings", 0xD400, "tree_error_text"),
            ("_mc_near_null_word", 0x23CABE, "reset_near_null heap_trace"),
            ("_mc_far_null_word", 0x23CABC, "reset_far_null heap_trace"),
            ("_mc_stack_callback", 0x1484C, "set_stack_callback get_stack_callback dispatch_stack_failure"),
            ("_mc_stack_state", 0x22EE80, "signal_stack_failure mark_stack_failure clear_stack_failure stack_trace"),
            ("_mc_allocation_callback", 0xD42C, "add_allocation remove_allocation start_runtime"),
        ):
            for suffix in callers.split():
                with self.subTest(consumer=suffix, symbol=name):
                    self.assertEqual(bindings["mc_" + suffix][name], (3, offset))

    def test_insertion_preserves_es(self):
        text = coverage.attribution_source("mc_tree_insert")
        raw = bytearray(61)
        raw[19], raw[51] = 0x06, 0x07
        self.assertEqual(coverage.tree_insert_inline_bytes(text, raw), 2)
        for at in (19, 51):
            altered = raw.copy()
            altered[at] ^= 1
            with self.assertRaises(ValueError):
                coverage.tree_insert_inline_bytes(text, altered)
        for altered in (text.replace("push es", "push ds"), text.replace("pop es", "pop ds"),
                        text + "\nsave_es();", text + "\n__asm nop"):
            with self.assertRaises(ValueError):
                coverage.tree_insert_inline_bytes(altered, raw)
