"""MemCheck runtime entries, shared exits and ES preservation."""
import unittest

import code_attribution as coverage
from omf_fixups import Fixup
import verify_control as control


class MemCheckRuntimeTests(unittest.TestCase):
    def test_direct_entries(self):
        spans = {n: (a, size) for n, a, size, _ in control.CODE}
        # The entire RET 12 belongs to the Pascal startup routine.
        self.assertEqual(spans["mc_start_runtime"], (0x73a81, 563))
        self.assertEqual(spans["mc_stop_runtime"], (0x73cb4, 203))
        self.assertEqual(spans["mc_stack_trace"], (0x737de, 105))
        self.assertEqual(spans["mc_dispatch_stack_failure"], (0x73847, 39))
        for caller, target in (("code_88e92", "mc_stop_runtime"),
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
            "mc_heap_trace": {"MC_RAISE": "mc_raise", "_mc_report": "code_734d7"},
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

    def test_shared_return_and_conversion(self):
        contexts = (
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
