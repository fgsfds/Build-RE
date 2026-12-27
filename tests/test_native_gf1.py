"""Native GF1 data, public boundaries and relocated assembly."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from struct import pack
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import native_gf1 as gf1
import omf_leaf as omf
import verify_native as native
from restoration_coverage import KEEP
from test_c_note_field import module


def gf_map():
    exports = {**gf1.C_MODULES, "outbyte": {"lot7p_write_port_byte_": 0},
               "inbyte": {"lot7p_read_port_byte_": 0, "lot7p_port_read_end_": 8},
               "outword": {"lot7p_write_port_word_": 0},
               "half": {"lot7p_voice_support_35a80_": 0, "lot7p_voice_address_half_end_": 28},
               "gfports": native.ASSEMBLY_SPANS["gfports"][2],
               "gfenter": native.ASSEMBLY_SPANS["gfenter"][2]}
    return {owner: {name: 0x400 * n + offset for name, offset in members.items()}
            for n, (owner, members) in enumerate(exports.items(), 1)}


class NativeGF1(unittest.TestCase):
    def test_data_precedes_both_zero_fill_segments(self):
        state = native.GF_STATE
        self.assertEqual(state["_lot7p_voice_ports"], 68)
        self.assertEqual(state["_lot7p_voice_status_port"], 68 + 2)
        self.assertEqual(state["_lot7p_voice_page_port"], 68 + 16)
        self.assertEqual(state["_lot7p_voice_select_port"], 68 + 18)
        self.assertEqual(state["_lot7p_voice_data_port"], 68 + 22)
        self.assertEqual(state["_lot7p_dma_page_bytes"], 100)
        self.assertEqual(native.HEAP_STATE["_lot7p_heap_clean"], 892)
        self.assertEqual(native.HEAP_STATE["_lot7p_errno_value"], 896)
        self.assertEqual(state["_lot7p_voice_count"], 900)
        self.assertEqual(state["_lot7p_active_voices"], state["_lot7p_voice_slots"] + 32 * 12)
        self.assertEqual(state["_lot7p_voice_dma_state"], state["_lot7p_voice_transfer"] + 16)
        self.assertEqual(state["_lot7p_voice_selector_first"], state["_lot7p_voice_dma"] + 34)
        self.assertEqual(native.ENGINE_BASE, state["_lot7p_voice_selector_second"] + 1)
        bad = native.data_state_records("gfstate", gf1.GF_DATA, gf1.GF_BSS, bytes(824), 448)
        with self.assertRaises(ValueError):
            gf1.initial_state(module(bad))

    def test_multientry_publics_and_exclusions(self):
        symbols = gf_map()
        targets = gf1.code_symbols(symbols)
        for name, exports in symbols.items():
            for public in exports:
                other = deepcopy(symbols)
                other[name][public] += 1
                if len(exports) == 1:
                    other[name]["unexpected_"] = 7
                with self.assertRaises(ValueError):
                    gf1.code_symbols(other)
        filler = targets["lot7p_reset_voice_critical_state_"] + 19
        tail = targets["lot7p_gf1_voice_init_end_"]
        dma = targets["lot7p_voice_dma_remaining_end_"]
        setup = targets["lot7p_start_dram_transfer_end_"]
        clear = targets["lot7p_clear_voice_interrupts_end_"]
        code = bytearray(max(targets.values()) + 8)
        code[filler] = 0x90
        code[clear:clear+7] = code[setup:setup+7] = code[dma:dma+7] = code[tail:tail+7] = bytes.fromhex("5589e589ec5dc3")
        gf1.check_companions(code, targets)
        for site in (filler, tail, tail + 6, dma, dma + 6, setup, setup + 6, clear, clear + 6):
            code[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.check_companions(code, targets)
            code[site] ^= 1

    def test_exact_wasm_code_and_fixup_records(self):
        for name in ("gfports", "gfenter"):
            records = gf1.assembly_records(name)
            omf.check_legacy_flat_records(module(records), records, ())
            for i, (tag, data) in enumerate(records):
                if tag not in (0x8c, 0x90, 0xa0, 0x9d):
                    continue
                wrong = records.copy()
                wrong[i] = (tag, data[:-1] + bytes([data[-1] ^ 1]))
                with self.assertRaises(ValueError):
                    omf.check_legacy_flat_records(module(wrong), records, ())

    def test_relocated_assembly_matches_both_layouts(self):
        targets = gf1.code_symbols(gf_map())
        for path, fragment in gf1.ASSEMBLED.items():
            self.assertIn(path, KEEP)
            start = 0x900
            fields, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
            self.assertEqual(len(writes), sum(b.kind == "abs32" for b in fragment.bindings))
            code = bytearray(fragment.data)
            for offset, _, value in fields:
                code[offset:offset+4] = pack("<i", value)
            span = native.AssembledSpan(start, bytes(code), fields, path)
            defines = {"VOICE_CRITICAL_DEPTH": 0xf5da4, "VOICE_DELAY_PORT": 0x32d4, "FUNCTION_35BFB": -8}
            original = fragment.bind(defines)
            self.assertNotEqual(original, code)
            self.assertTrue(span.covers(None, defines, original))
            self.assertFalse(span.covers(fragment, defines, original))
            altered = {k: v + 1 for k, v in defines.items()}
            self.assertFalse(span.covers(None, altered, original))
            code[fields[0][0]] ^= 1
            self.assertFalse(replace(span, code=bytes(code)).covers(None, defines, original))

    def test_member_offsets_applied_once(self):
        targets = gf1.code_symbols(gf_map())
        for sym, site, name, field in ((omf.GF1_DMA_STOP, 32, "_lot7p_voice_dma_state", 1),
                                       (omf.GF1_VOICE_INIT, 52, "_lot7p_voice_slots", 4),
                                       (omf.GF1_XFER_SETUP, 15, "_lot7p_voice_transfer", 2),
                                       (omf.GF1_XFER_NEXT, 32, "_lot7p_voice_transfer", 12)):
            code, bindings, _ = omf.GF1_MODULES[sym]
            fragment = omf.Mixed32Fragment(code, bindings)
            operands, writes = gf1.operands(fragment, 0x800, native.GF_STATE, targets)
            address = native.GF_STATE[name] + field
            self.assertIn((site, name, address), operands)
            self.assertIn((0x800 + site, address), writes)
            wrong = code[:site] + bytes(4) + code[site+4:]
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=wrong), 0x800, native.GF_STATE, targets)
