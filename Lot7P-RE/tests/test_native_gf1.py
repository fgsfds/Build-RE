"""Native GF1 data, public boundaries and relocated assembly."""

from copy import deepcopy
from dataclasses import replace
import os
from pathlib import Path
import shutil
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import native_gf1 as gf1
import omf_leaf as omf
import verify_native as native
from restoration_coverage import KEEP
from test_c_note_field import module


NASM = os.environ.get("LOT7P_TEST_NASM") or shutil.which("nasm")


def gf_map():
    exports = {**gf1.C_MODULES, "outbyte": {"lot7p_write_port_byte_": 0},
               "inbyte": {"lot7p_read_port_byte_": 0, "lot7p_port_read_end_": 8},
               "outword": {"lot7p_write_port_word_": 0},
               "inword": {"lot7p_read_port_word_": 0, "lot7p_word_read_end_": 12},
               "callback": {"lot7p_set_voice_callback_": 0, "lot7p_callback_store_end_": 40},
               "altcb": {"lot7p_set_voice_callback_alternate_": 0, "lot7p_callback_other_end_": 40},
               "half": {"lot7p_voice_support_35a80_": 0, "lot7p_voice_address_half_end_": 28},
               "rtfill": native.ASSEMBLY_SPANS["rtfill"][2],
               "gfports": native.ASSEMBLY_SPANS["gfports"][2],
               "gfdram": native.ASSEMBLY_SPANS["gfdram"][2],
               "gfenter": native.ASSEMBLY_SPANS["gfenter"][2],
               "gfleave": native.ASSEMBLY_SPANS["gfleave"][2]}
    return {owner: {name: 0x400 * n + offset for name, offset in members.items()}
            for n, (owner, members) in enumerate(exports.items(), 1)}


class NativeGF1(unittest.TestCase):
    def test_data_precedes_all_zero_fill_segments(self):
        state = native.GF_STATE
        self.assertEqual(state["_lot7p_voice_ports"], 68)
        self.assertEqual(state["_lot7p_voice_status_port"], 68 + 2)
        self.assertEqual(state["_lot7p_midi_status_port"], 68 + 12)
        self.assertEqual(state["_lot7p_midi_data_port"], 68 + 14)
        self.assertEqual(state["_lot7p_voice_page_port"], 68 + 16)
        self.assertEqual(state["_lot7p_voice_select_port"], 68 + 18)
        self.assertEqual(state["_lot7p_voice_data_port"], 68 + 22)
        self.assertEqual(state["_lot7p_mixer_port"], state["_lot7p_voice_ports"])
        self.assertEqual(state["_lot7p_irq_dma_port"], 76)
        self.assertEqual(state["_lot7p_control_port"], 78)
        self.assertEqual(state["_lot7p_voice_index_bytes"], 94)
        self.assertEqual(state["_lot7p_voice_interrupt_depth"], 104)
        self.assertEqual(state["_lot7p_voice_callback_words"], 108)
        self.assertEqual(state["_lot7p_gf1_rates"], 152)
        self.assertEqual(state["_lot7p_voice_busy"], 220)
        self.assertEqual(state["_lot7p_voice_memory_initialized"], 68 + 1980)
        self.assertEqual(state["_lot7p_voice_banks"], state["_lot7p_voice_critical_depth"] + 2)
        self.assertEqual(state["_lot7p_voice_transfer"], state["_lot7p_voice_banks"] + 2)
        self.assertNotIn("src/game/voice_support_36544.asm", KEEP)
        self.assertEqual(state["_lot7p_voice_startup_state"], state["_lot7p_voice_busy"])
        self.assertEqual(state["_lot7p_irq_latch"], 224)
        self.assertEqual(state["_lot7p_dma_page_bytes"], 240)
        self.assertEqual(state["_lot7p_voice_startup_active"], 1028)
        self.assertEqual(state["_lot7p_gf1_log_table"], 1032)
        self.assertEqual(state["_lot7p_gf1_volume_table"], state["_lot7p_dma_page_bytes"] + 152)
        self.assertEqual(state["_lot7p_gf1_linear_volumes"], 1080)
        self.assertEqual(state["_lot7p_pbs_msb"], 1084)
        self.assertEqual(state["_lot7p_gf1_scale_table"], state["_lot7p_gf1_log_table"] + 500)
        self.assertEqual(state["_lot7p_midi_service_depth"], state["_lot7p_gf1_scale_table"] + 128 * 4)
        self.assertEqual(gf1.GF_STORED, gf1.GF_DATA["_lot7p_voice_memory_initialized"] + 4)
        self.assertEqual(native.HEAP_STATE["_lot7p_heap_clean"], 3040)
        self.assertEqual(native.HEAP_STATE["_lot7p_errno_value"], 3044)
        self.assertEqual(state["_lot7p_voice_records"], 3048)
        self.assertEqual(state["_lot7p_timer_control"], state["_lot7p_voice_ports"] + 4)
        self.assertEqual(state["_lot7p_timer_data"], state["_lot7p_voice_ports"] + 6)
        self.assertEqual(state["_lot7p_voice_state"], state["_lot7p_gf1_rates"] + 4)
        self.assertEqual(state["_lot7p_dma_voice"], state["_lot7p_voice_records"] + 32 * 221)
        self.assertEqual(state["_lot7p_voice_runtime_flag_0"], state["_lot7p_dma_voice"] + 2)
        self.assertEqual(state["_lot7p_voice_runtime_flag_1"], state["_lot7p_voice_runtime_flag_0"] + 1)
        self.assertLess(state["_lot7p_voice_runtime_flag_1"], state["_lot7p_voice_pending_flags"])
        self.assertEqual(state["_lot7p_voice_value_port"], 68 + 24)
        self.assertEqual(state["_lot7p_voice_pending_flags"], state["_lot7p_voice_count"] + 2)
        self.assertEqual(state["_lot7p_voice_count"], state["_lot7p_voice_runtime_flag_1"] + 1)
        self.assertEqual(state["_lot7p_voice_critical_depth"], state["_lot7p_voice_count"] + 4)
        self.assertEqual(state["_lot7p_active_voices"], state["_lot7p_voice_slots"] + 32 * 12)
        self.assertEqual(state["_lot7p_voice_dma_state"], state["_lot7p_voice_transfer"] + 16)
        self.assertEqual(state["_lot7p_mixer_mask"], state["_lot7p_voice_dma"] + 34)
        self.assertEqual(state["_lot7p_voice_selector_first"], state["_lot7p_mixer_mask"] + 1)
        self.assertEqual(state["_lot7p_voice_selector_second"], state["_lot7p_mixer_mask"] + 2)
        self.assertEqual(state["_lot7p_midi_irq"], state["_lot7p_voice_selector_second"] + 1)
        self.assertEqual(state["_lot7p_gf1_irq"], state["_lot7p_midi_irq"] + 1)
        self.assertEqual(state["_lot7p_adlib_control"], state["_lot7p_voice_io_state"])
        self.assertEqual(state["_lot7p_timer_mask"], state["_lot7p_voice_io_state"] + 4)
        self.assertEqual(state["_lot7p_note_voices"], state["_lot7p_timer_mask"] + 4)
        self.assertEqual(state["_lot7p_layer_voices"], state["_lot7p_note_voices"] + 32 * 33)
        self.assertEqual(state["_lot7p_note_status"], state["_lot7p_layer_voices"] + 32 * 4 * 2)
        self.assertEqual(state["_lot7p_note_channels"], state["_lot7p_note_status"] + 32 * 4)
        self.assertEqual(state["_lot7p_gf1_synth_volume"], state["_lot7p_note_channels"] + 32 * 18)
        self.assertEqual(state["_lot7p_vibrato_voice_count"], state["_lot7p_gf1_synth_volume"] + 4)
        self.assertEqual(native.RT_ZERO, state["_lot7p_vibrato_voice_count"] + 4)
        self.assertEqual(native.IO_ZERO, native.RT_ZERO + 12)
        self.assertEqual(native.ENGINE_BASE, native.IO_ZERO + 4)
        bad = native.data_state_records("gfstate", gf1.GF_DATA, gf1.GF_BSS, bytes(1984), 9564)
        with self.assertRaises(ValueError):
            gf1.initial_state(module(bad))

    def test_pitch_tables_and_wasm_split(self):
        asm = Path(__file__).resolve().parents[1] / "src/conventional/gfstate.asm"
        section = asm.read_text().split("_lot7p_gf1_log_table label dword")[1].split(".data?")[0]
        words = [int(v) for line in section.splitlines() if line.strip().startswith("dd ")
                 for v in line.split("dd ")[1].split(";")[0].split(",")]
        self.assertEqual(words[12], 1)
        self.assertEqual(words[13:29], [2] * 16)
        self.assertEqual(words[29:125], [0] * 48 + [100] * 16 + [127] * 16 + [16] * 16)
        self.assertEqual(words[125 + 69], 440000)
        self.assertEqual(words[-3:], [11839821, 0, 0])
        data = bytearray(pack("<254I", *words))
        gf1.check_pitch_tables(data)
        for offset in range(0, len(data), 4):
            data[offset] ^= 1
            with self.assertRaises(ValueError, msg=offset):
                gf1.check_pitch_tables(data)
            data[offset] ^= 1
        body = bytes(964) + data + bytes(4)
        records = native.data_state_records("gfstate", gf1.GF_DATA, gf1.GF_BSS, body, 9564)
        self.assertEqual(records[9:11], [(0xa0, b"\2\0\0" + body[:1012]), (0xa0, b"\2\xf4\3" + body[1012:])])
        for index in (9, 10):
            for position in range(3):
                bad = records.copy()
                tag, raw = bad[index]
                bad[index] = (tag, raw[:position] + bytes([raw[position] ^ 1]) + raw[position+1:])
                with self.assertRaisesRegex(ValueError, "Displaced or truncated"):
                    gf1.initial_state(module(bad))

    def test_level_calls_and_signed_synth_reads(self):
        from test_c_gf1 import level_fixture

        targets = gf1.code_symbols(gf_map())
        state = native.GF_STATE
        for public, size, absolute, calls in (
                (omf.GF1_CHANGE_VOLUME, 1080, 25, 23), (omf.GF1_CHANNEL_VOLUME, 128, 3, 3),
                (omf.GF1_SYNTH_VOLUME, 168, 6, 3), (omf.GF1_CALC_TREMOLO, 296, 3, 0)):
            start = targets[public]
            _, bindings, tail = omf.GF1_MODULES[public]
            self.assertEqual(targets[tail], start + size)
            fragment = omf.Mixed32Fragment(level_fixture(public), bindings)
            fields, writes = gf1.operands(fragment, start, state, targets)
            self.assertEqual((len(fields), len(writes)), (absolute + calls, absolute))
            for offset, name, value in fields:
                damaged = bytearray(fragment.data)
                if name in targets:
                    self.assertEqual(value, targets[name] - (start + offset + 4))
                    damaged[offset - 1] = 0xe9
                else:
                    shift = {(omf.GF1_CHANGE_VOLUME, 102): -2, (omf.GF1_CHANGE_VOLUME, 138): -2,
                             (omf.GF1_CHANNEL_VOLUME, 66): 1}.get((public, offset), 0)
                    self.assertEqual(value, state[name] + shift)
                    self.assertIn((start + offset, value), writes)
                    damaged[offset] ^= 1
                with self.assertRaises(ValueError):
                    gf1.operands(replace(fragment, data=bytes(damaged)), start, state, targets)

    def test_vibrato_installer_passes_entry_after_phase_table(self):
        targets = gf1.code_symbols(gf_map())
        stage = targets[omf.MUSIC_REGISTER_PUBLIC]
        entry = targets[omf.GF1_VIBRATO_TICK]
        install = omf.Mixed32Fragment(omf.MUSIC_REGISTER_TEMPLATE, omf.MUSIC_REGISTER_BINDINGS)
        sites = []
        fields, data = gf1.operands(install, stage, native.GF_STATE, targets, sites)
        self.assertEqual(data, [])
        self.assertEqual(sites, [(stage + 10, entry)])
        self.assertEqual(fields, ((10, omf.GF1_VIBRATO_TICK, entry),
                                  (15, omf.GF1_TIMER_ON2, targets[omf.GF1_TIMER_ON2] - (stage + 19))))
        for site in (9, 10, 14, 15):
            bad = bytearray(install.data)
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.operands(replace(install, data=bytes(bad)), stage, native.GF_STATE, targets, [])
        with self.assertRaises(ValueError):
            gf1.operands(install, stage, native.GF_STATE, targets)
        with self.assertRaises(ValueError):
            gf1.operands(install, stage, {**native.GF_STATE, omf.GF1_VIBRATO_TICK: entry}, targets, [])

    def test_volume_callback_reads_channel_tremolo_and_latches_port_writes(self):
        from test_c_gf1 import level_fixture

        public = omf.GF1_VOLUME_HANDLER
        targets = gf1.code_symbols(gf_map())
        start = targets[public]
        fragment = omf.Mixed32Fragment(level_fixture(public), omf.GF1_MODULES[public][1])
        fields, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
        self.assertEqual((len(fields), len(writes)), (66, 33))
        self.assertEqual(dict(writes)[start + 556], native.GF_STATE["_lot7p_note_channels"] + 14)
        self.assertEqual([i for i, symbol, _ in fields if symbol == "lot7p_voice_io_delay_"], [92, 448, 959])
        for site, symbol, value in fields:
            if symbol in targets:
                self.assertEqual(start + site + 4 + value, targets[symbol])
            bad = bytearray(fragment.data)
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=bytes(bad)), start, native.GF_STATE, targets)

    def test_patch_silence_rereads_both_globals_before_waiting(self):
        from test_c_gf1 import level_fixture

        public = omf.GF1_SILENCE_PATCH
        targets = gf1.code_symbols(gf_map())
        start = targets[public]
        fragment = omf.Mixed32Fragment(level_fixture(public), omf.GF1_MODULES[public][1])
        fields, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
        voices = native.GF_STATE["_lot7p_note_voices"]
        count = native.GF_STATE["_lot7p_voice_count"]
        self.assertEqual([(at - start, dst) for at, dst in writes],
                         [(17, voices), (122, count), (131, voices), (223, count)])
        for site, symbol, value in fields:
            if symbol in targets:
                self.assertEqual(start + site + 4 + value, targets[symbol])
            bad = bytearray(fragment.data)
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=bytes(bad)), start, native.GF_STATE, targets)

    def test_vibrato_counter_uses_one_word_for_both_transitions(self):
        from test_c_gf1 import level_fixture

        public = omf.GF1_SET_VIBRATO
        targets = gf1.code_symbols(gf_map())
        start = targets[public]
        fragment = omf.Mixed32Fragment(level_fixture(public), omf.GF1_MODULES[public][1])
        fields, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
        count = native.GF_STATE["_lot7p_vibrato_voice_count"]
        self.assertEqual([at - start for at, dst in writes if dst == count], [226, 234, 257, 265])
        self.assertEqual([site for site, _, _ in fields], [61, 78, 107, 226, 234, 245, 257, 265, 272, 312, 324, 337])
        for site, _, _ in fields:
            bad = bytearray(fragment.data)
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=bytes(bad)), start, native.GF_STATE, targets)

    def test_pitch_range_and_both_interpolation_reads(self):
        from test_c_gf1 import level_fixture

        public = omf.GF1_MIDI_BEND
        targets = gf1.code_symbols(gf_map())
        start, state = targets[public], native.GF_STATE
        fragment = omf.Mixed32Fragment(level_fixture(public), omf.GF1_MODULES[public][1])
        fields, writes = gf1.operands(fragment, start, state, targets)
        table = state["_lot7p_gf1_log_table"]
        self.assertEqual(writes, [(start + 25, table + 52), (start + 154, table), (start + 168, table)])
        self.assertEqual(fields[-1], (220, omf.GF1_BEND, targets[omf.GF1_BEND] - (start + 224)))
        for site in (25, 154, 168, 219):
            bad = bytearray(fragment.data)
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=bytes(bad)), start, state, targets)

    def test_both_balance_paths_relocate_to_the_same_channel_byte(self):
        symbols = gf_map()
        targets = gf1.code_symbols(symbols)
        start = symbols["gfbal"]["lot7p_set_channel_balance_"]
        self.assertEqual(symbols["gfbal"]["lot7p_balance_end_"], start + 164)
        _, bindings, _ = omf.GF1_MODULES[omf.GF1_CHANNEL_BALANCE]
        code = bytearray(164)
        for site in (61, 92, 110, 125, 146):
            code[site] = 0xe8
        for site in (32, 54):
            code[site] = 10
        fragment = omf.Mixed32Fragment(bytes(code), bindings)
        fields, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
        self.assertEqual((len(fields), len(writes)), (12, 7))
        dest = native.GF_STATE["_lot7p_note_channels"] + 10
        for site in (32, 54):
            self.assertIn((start + site, dest), writes)
            self.assertIn((site, "_lot7p_note_channels", dest), fields)
            for wrong in (0, 1, 6, 11):
                bad = code.copy()
                bad[site] = wrong
                with self.assertRaises(ValueError):
                    gf1.operands(replace(fragment, data=bytes(bad)), start, native.GF_STATE, targets)
        for site in (93, 111, 126):
            name = "lot7p_write_port_byte_"
            self.assertIn((site, name, targets[name] - start - site - 4), fields)
            bad = code.copy()
            bad[site - 1] = 0xe9
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=bytes(bad)), start, native.GF_STATE, targets)

    def test_phase_switch_rebases_all_five_code_operands(self):
        body, bindings, _ = omf.GF1_MODULES[omf.GF1_VIBRATO_TICK]
        fragment = omf.VibratoFragment(body, bindings)
        symbols = gf_map()
        start = symbols["gfvib"]["lot7p_do_note_vibrato_"] - 16
        self.assertEqual(symbols["gfvib"]["lot7p_do_note_vibrato_end_"], start + 336)
        fields, _ = gf1.operands(fragment, start, native.GF_STATE, gf1.code_symbols(symbols))
        code = bytearray(body)
        for offset, _, value in fields:
            code[offset:offset+4] = pack("<i", value)
        targets = ((0, 154), (4, 127), (8, 139), (12, 143), (123, 0))
        for site, target in targets:
            code[site:site+4] = pack("<I", start + target)
        span = native.LinkedSpan(start, bytes(code), fields)
        self.assertTrue(span.agrees(fragment))
        self.assertFalse(replace(span, offset=start + 16).agrees(fragment))
        for site, _ in targets:
            code[site] ^= 1
            self.assertFalse(replace(span, code=bytes(code)).agrees(fragment))
            code[site] ^= 1
            bad = body[:site] + bytes([body[site] ^ 1]) + body[site+1:]
            self.assertFalse(span.agrees(replace(fragment, data=bad)))

    def test_voice_count_table_and_alignment(self):
        rates = (44100, 41160, 38587, 36317, 34300, 32494, 30870, 29400, 28063, 26843,
                 25725, 24696, 23746, 22866, 22050, 21289, 20580, 19916, 19293)
        table = bytearray(28) + pack("<19H", *rates) + bytes(2)
        gf1.check_rates(table)
        for i in range(len(table)):
            table[i] ^= 1
            with self.assertRaises(ValueError, msg=i):
                gf1.check_rates(table)
            table[i] ^= 1
        with self.assertRaises(ValueError):
            gf1.check_rates(table[:-2])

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
        code = bytearray(max(targets.values()) + 9)
        code[filler] = 0x90
        word = targets["lot7p_word_read_end_"]
        code[word-3:word+3] = bytes.fromhex("8d400031c0c3")
        dma = targets["lot7p_voice_startup_end_"]
        code[dma-4:dma] = bytes.fromhex("8d442000")
        sites = [filler, word - 3, word, dma - 4, dma - 1]
        for public in ("music_register_end", "voice_configure_first_end", "voice_configure_second_end",
                       "voice_startup_end", "set_voice_interface_end", "callback_store_end", "callback_other_end", "voice_flag_end", "callback_slots_end",
                       "calculate_vibrato_end", "do_note_vibrato_end", "set_vibrato_end", "channel_pitch_bend_end", "balance_end",
                       "tremolo_end", "voice_volume_end", "channel_volume_end", "synth_volume_end",
                       "scaled_frequency_end", "unload_patch_end", "gf1_note_init_end",
                       "calculate_frequency_end", "note_voice_handler_end", "note_volume_handler_end", "note_active_end",
                       "silence_patch_notes_end", "wait_note_voice_end", "stop_note_end", "forget_patch_end",
                       "update_frequency_end", "set_voice_frequency_end", "stop_voice_end", "split_stereo_end",
                       "reset_voice_buffers_end", "gf1_voice_init_end", "voice_dma_remaining_end", "start_dram_transfer_end",
                       "clear_voice_interrupts_end", "update_voice_control_end", "poll_voice_irq_end",
                       "voice_idle_end", "voice_init_end", "pan_end", "apply_volume_end", "set_voice_volume_end",
                       "read_voice_tail", "write_voice_tail", "voice_write_tail", "release_voice_tail",
                       "transfer_voice_data_end", "ramp_down_voices_end", "wait_voice_dma_end"):
            start = targets["lot7p_" + public + "_"]
            zero = public in ("music_register_end", "voice_init_end", "voice_flag_end", "callback_store_end", "callback_other_end",
                              "voice_configure_first_end", "voice_configure_second_end", "voice_startup_end")
            body = bytes.fromhex("5589e531c089ec5dc3" if zero else "5589e589ec5dc3")
            code[start:start+len(body)] = body
            sites.extend((start, start + len(body) - 1))
        gf1.check_companions(code, targets)
        for site in sites:
            code[site] ^= 1
            with self.assertRaises(ValueError):
                gf1.check_companions(code, targets)
            code[site] ^= 1

    @unittest.skipUnless(NASM, "set LOT7P_TEST_NASM to assemble the shared DRAM probe")
    def test_dram_probe_reaches_both_byte_transfers(self):
        src = Path(__file__).resolve().parents[1] / "src/game"
        with TemporaryDirectory() as temp:
            out = Path(temp) / "probe.bin"
            subprocess.run([NASM, "-f", "bin", "-I", src.as_posix() + "/",
                            "-DFUNCTION_36370=-468", "-DFUNCTION_363EC=-344",
                            str(src / "voice_support_36544.asm"), "-o", str(out)], check=True)
            game = out.read_bytes()
        # Check each branch destination before normalizing the relative fields.
        body = bytearray(game)
        self.assertEqual(len(body), 426)
        self.assertEqual(len(gf1.DRAM_SITES), 25)
        for site in gf1.DRAM_SITES:
            target = -468 if site in gf1.DRAM_READ else -344
            self.assertEqual(body[site-1:site+4], b"\xe8" + pack("<i", target - site - 4))
            body[site:site+4] = bytes(4)
        rows = gf1.assembly_records("gfdram", omf.Mixed32Fragment(bytes(body), ()))
        piece = gf1.dram_fragment(module(rows))
        self.assertEqual(piece.bind({"FUNCTION_36370": -468, "FUNCTION_363EC": -344}), game)
        targets = gf1.code_symbols(gf_map())
        fields, writes = gf1.operands(piece, 0x1000, native.GF_STATE, targets)
        self.assertEqual(writes, [])
        self.assertEqual([i for i, _, _ in fields], list(gf1.DRAM_SITES))
        for i, (site, name, value) in enumerate(fields):
            self.assertEqual(0x1000 + site + 4 + value, targets[name])
            self.assertEqual(name, "lot7p_voice_read_" if site in gf1.DRAM_READ else "lot7p_voice_write_")
            changed = rows.copy()
            tag, data = changed[9]
            broken = bytearray(data)
            broken[4*i+3] ^= 3  # swap the read and write import ordinals
            changed[9] = tag, bytes(broken)
            with self.assertRaises(ValueError):
                omf.check_legacy_flat_records(module(changed), rows, ())
        changed = rows.copy()
        tag, data = changed[8]
        changed[8] = tag, data[:-1] + b"\x90"
        with self.assertRaises(ValueError):
            gf1.dram_fragment(module(changed))

    def test_memory_manager_requires_real_bank_and_probe_providers(self):
        targets = gf1.code_symbols(gf_map())
        self.assertEqual(gf1.C_MODULES["gfmem"], {
            omf.GF1_MEM_INIT: 0, omf.GF1_MEM_ALLOC: 172, omf.GF1_MEM_FREE: 480,
            omf.GF1_MEM_AVAIL: 708, omf.GF1_MEM_LARGEST: 808})
        for key, sites in ((omf.GF1_MEM_INIT, [13, 25, 67, 82, 121]), (omf.GF1_MEM_ALLOC, [51]),
                           (omf.GF1_MEM_FREE, []), (omf.GF1_MEM_AVAIL, [34]),
                           (omf.GF1_MEM_LARGEST, [34]), (omf.GF1_UNLOAD_PATCH, [])):
            code, bindings, _ = omf.GF1_MODULES[key]
            part = omf.Mixed32Fragment(code, bindings)
            fields, writes = gf1.operands(part, 0x800, native.GF_STATE, targets)
            self.assertEqual([site - 0x800 for site, _ in writes], sites)
            for site, name, target in fields:
                if site in sites:
                    expected = "_lot7p_voice_memory_initialized" if site == 13 else "_lot7p_voice_banks"
                    self.assertEqual((name, target), (expected, native.GF_STATE[expected]))
            if key == omf.GF1_MEM_INIT:
                self.assertIn((37, "lot7p_test_voice_memory_",
                               targets["lot7p_test_voice_memory_"] - 0x800 - 41), fields)
            for name in {b.symbol for b in bindings}:
                with self.assertRaises(ValueError):
                    gf1.operands(part, 0x800, {k: v for k, v in native.GF_STATE.items() if k != name},
                                 {k: v for k, v in targets.items() if k != name})

    def test_exact_wasm_code_and_fixup_records(self):
        for name in ("gfports", "gfenter", "gfleave"):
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
            span = native.AssembledSpan(start, bytes(code), fields, fragment)
            defines = {"VOICE_CRITICAL_DEPTH": 0xf5da4, "VOICE_DELAY_PORT": 0x32d4, "FUNCTION_35BFB": -8,
                       "VOICE_PENDING_FLAGS": 0xf5da2, "FUNCTION_357E0": -1090}
            original = fragment.bind(defines)
            self.assertNotEqual(original, code)
            self.assertTrue(span.covers(None, defines, original))
            self.assertFalse(span.covers(fragment, defines, original))
            altered = {k: v + 1 for k, v in defines.items()}
            self.assertFalse(span.covers(None, altered, original))
            code[fields[0][0]] ^= 1
            self.assertFalse(replace(span, code=bytes(code)).covers(None, defines, original))

    def test_callback_group_addresses_each_slot_exactly_once(self):
        targets = gf1.code_symbols(gf_map())
        slots = []
        for role, bindings in omf.VOICE_CALLBACK_SLOTS.items():
            start = targets[f"lot7p_voice_support_{role}_"]
            code = omf.VOICE_INSTALLER_TEMPLATES.get(role, omf.VOICE_CALLBACK_WRAPPER_TEMPLATE)
            fragment = omf.Mixed32Fragment(code, bindings)
            operands, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
            for b, (site, symbol, value) in zip(bindings, operands, strict=True):
                self.assertEqual((b.offset, b.symbol), (site, symbol))
                if b.kind == "abs32":
                    self.assertIn((start + site, value), writes)
                    slots.append(value - native.GF_STATE["_lot7p_voice_callback_words"])
                    bad = bytearray(code)
                    bad[site] = 4
                    with self.assertRaises(ValueError):
                        gf1.operands(replace(fragment, data=bytes(bad)), start, native.GF_STATE, targets)
                else:
                    self.assertEqual(start + site + 4 + value, targets[symbol])
        self.assertEqual(slots, [4, 8, 12, 16, 20, 24, 28, 32, 40, 36, 0])

    def test_normalized_initializer_writes_each_callback_slot_once(self):
        targets = gf1.code_symbols(gf_map())
        fragment = omf.Mixed32Fragment(omf.VOICE_INIT_TEMPLATE, omf.VOICE_INIT_BINDINGS)
        state = native.GF_STATE
        _, writes = gf1.operands(fragment, 0x800, state, targets)
        self.assertEqual(writes[:11], [(0x808 + i*6, state["_lot7p_voice_callback_words"] + i*4)
                                      for i in range(11)])
        for i in range(11):
            code = bytearray(fragment.data)
            code[8+i*6] = 4
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=bytes(code)), 0x800, state, targets)

    def test_startup_tail_records_and_loader_targets(self):
        self.assertEqual(native.GF_BOOT_BASE, 3016)
        records = gf1.initializer_records()
        self.assertEqual(records[15], (0x99, bytes.fromhex("a9120000000a0301")))
        self.assertEqual(records[20], (0x8c, b"\x1alot7p_voice_support_35cbc_\0"
                                        b"\x15lot7p_gf1_voice_init_\0\x15lot7p_gf1_timer_init_\0"))
        self.assertEqual(records[21], (0xa1, b"\4" + bytes(22)))
        self.assertEqual(records[22], (0x9d, bytes.fromhex("e402160201 e408160202 e40e160203")))
        self.assertEqual(records[23], (0x91, b"\1\4\x17_lot7p_gf1_startup_tail" + bytes(5)))
        omf.check_legacy_flat_records(module(records), records)
        for index in (15, 20, 21, 22, 23):
            tag, payload = records[index]
            bad = list(records)
            bad[index] = tag, payload[:-1] + bytes([payload[-1] ^ 1])
            with self.assertRaises(ValueError):
                omf.check_legacy_flat_records(module(bad), records)
        targets = {"lot7p_voice_support_35cbc_": 32, "lot7p_gf1_voice_init_": 64,
                   "lot7p_gf1_timer_init_": 16}
        data, links = gf1.startup_table(2988, targets)
        self.assertEqual(data, pack("<HIHIHI", 0, 32, 0, 64, 0, 16))
        self.assertEqual(links, ((2990, 32), (2996, 64), (3002, 16)))
        args = ([], 128, 3008, 3006)
        expected = native.loader_records(*args, data_code_fixups=links)
        self.assertEqual(expected, pack("<3I", 0, 0, 21) + b"".join(
            pack("<BBhBH", 7, 0, site, 1, target) for site, target in links))
        swapped = ((2990, 64), (2996, 32), (3002, 16))
        for bad in (native.loader_records(*args, data_fixups=links),
                    native.loader_records(*args, data_code_fixups=swapped)):
            with self.assertRaises(ValueError):
                native.check_loader_records(bad, expected, 2)
        for bad in ([(3002, 128)], [(3003, 32)], [(2996, 64), (2995, 32)]):
            with self.assertRaises(ValueError):
                native.loader_records(*args, data_code_fixups=bad)

    def test_note_initializer_passes_both_code_pointers_in_order(self):
        template, bindings, _ = omf.GF1_MODULES[omf.GF1_NOTE_INIT]
        init = omf.Mixed32Fragment(template, bindings)
        targets = gf1.code_symbols(gf_map())
        self.assertEqual(targets["lot7p_fill_pattern_"], targets["fill_pattern"])
        self.assertEqual(native.GF_STATE["_lot7p_gf1_note_init_data"], 68 + 963)
        code = []
        start = 0x800
        fields, data = gf1.operands(init, start, native.GF_STATE, targets, code)
        self.assertEqual([at - start for at, _ in data], [12, 18, 23, 69, 151, 158])
        self.assertEqual(code, [(start + 173, targets[omf.GF1_VOLUME_HANDLER]),
                                (start + 187, targets[omf.GF1_NOTE_HANDLER])])
        calls = [(site, name, start + site + 4 + value) for site, name, value in fields if site in (168, 178, 192)]
        self.assertEqual(calls, [(site, name, targets[name]) for site, name in (
            (168, "lot7p_fill_pattern_"), (178, "lot7p_voice_support_3564c_"), (192, "lot7p_voice_support_35614_"))])
        with self.assertRaises(ValueError):
            gf1.operands(init, start, native.GF_STATE, targets)
        for site, callback in ((173, omf.GF1_VOLUME_HANDLER), (187, omf.GF1_NOTE_HANDLER)):
            other = tuple(replace(b, offset=360 - site) if b.offset == site else b for b in bindings)
            for incorrect in (replace(init, data=template[:site] + b"\1" + template[site + 1:]),
                              replace(init, bindings=other)):
                with self.assertRaises(ValueError):
                    gf1.operands(incorrect, start, native.GF_STATE, targets, [])
            with self.assertRaises(ValueError):
                gf1.operands(init, start, {**native.GF_STATE, callback: 1}, targets, [])
            with self.assertRaises(ValueError):
                gf1.operands(init, start, native.GF_STATE, {k: v for k, v in targets.items() if k != callback}, [])

    def test_startup_callback_is_a_code_pointer_among_data_and_calls(self):
        targets = gf1.code_symbols(gf_map())
        startup = omf.Mixed32Fragment(omf.VOICE_STARTUP_TEMPLATE, omf.VOICE_STARTUP_BINDINGS)
        code = []
        fields, data = gf1.operands(startup, 0x800, native.GF_STATE, targets, code)
        self.assertEqual([site - 0x800 for site, _ in data], [5, 13, 38, 84])
        self.assertEqual(data[-1][1], native.GF_STATE["_lot7p_voice_busy"])
        callback = "lot7p_voice_startup_callback_"
        self.assertEqual(code, [(0x800 + 61, targets[callback])])
        self.assertEqual(fields[5], (61, callback, targets[callback]))
        for wrong, fixups in ((startup, None), (replace(startup, data=bytes(92)), [])):
            with self.assertRaises(ValueError):
                gf1.operands(wrong, 0x800, native.GF_STATE, targets, fixups)
        with self.assertRaises(ValueError):
            gf1.operands(startup, 0x800, {**native.GF_STATE, callback: 1}, targets, [])

    def test_stereo_split_uses_the_first_packed_voice(self):
        data, bindings, _ = omf.GF1_MODULES[omf.GF1_SPLIT]
        fragment = omf.Mixed32Fragment(data, bindings)
        targets = gf1.code_symbols(gf_map())
        operands, writes = gf1.operands(fragment, 0x800, native.GF_STATE, targets)
        self.assertEqual(operands, ((21, "_lot7p_voice_records", 3048),))
        self.assertEqual(writes, [(0x815, 3048)])
        shifted = data[:21] + pack("<I", 221) + data[25:]
        with self.assertRaises(ValueError):
            gf1.operands(replace(fragment, data=shifted), 0x800, native.GF_STATE, targets)

    def test_block_transfer_calls_have_no_data_writes(self):
        targets = gf1.code_symbols(gf_map())
        for public in (omf.VOICE_READ_PUBLIC, omf.VOICE_WRITE_PUBLIC):
            code, bindings, _ = omf.VOICE_MEMORY_MODULES[public]
            fragment = omf.Rel32Fragment(code, bindings)
            start = 0xf000
            calls, writes = gf1.operands(fragment, start, native.GF_STATE, targets)
            self.assertEqual(writes, [])
            self.assertEqual(len(calls), 3)
            for site, name, value in calls:
                self.assertEqual(start + site + 4 + value, targets[name])
                wrong = code[:site] + b"\1" + code[site+1:]
                with self.assertRaises(ValueError):
                    gf1.operands(replace(fragment, data=wrong), start, native.GF_STATE, targets)

    def test_patch_field_is_applied_once_after_normalization(self):
        targets = gf1.code_symbols(gf_map())
        name = "_lot7p_note_channels"
        patch = omf.Mixed32Binding("abs32", 18, name, "STATE_F5B42", "src/game/music_operation_316d0.asm", 6)
        fragment = omf.Mixed32Fragment(omf.NOTE_FIELD_TEMPLATE, (patch,))
        address = native.GF_STATE[name] + 6
        fields, writes = gf1.operands(fragment, 0x800, native.GF_STATE, targets)
        self.assertEqual(fields, ((18, name, address),))
        self.assertEqual(writes, [(0x812, address)])
        bad = fragment.data[:18] + pack("<I", 6) + fragment.data[22:]
        with self.assertRaises(ValueError):
            gf1.operands(replace(fragment, data=bad), 0x800, native.GF_STATE, targets)

    def test_member_offsets_applied_once(self):
        targets = gf1.code_symbols(gf_map())
        for sym, site, name, field in ((omf.GF1_DMA_STOP, 32, "_lot7p_voice_dma_state", 1),
                                       (omf.GF1_VOICE_INIT, 52, "_lot7p_voice_slots", 4),
                                       (omf.GF1_XFER_SETUP, 15, "_lot7p_voice_transfer", 2),
                                       (omf.GF1_XFER_NEXT, 32, "_lot7p_voice_transfer", 12),
                                       (omf.GF1_DISPATCH, 140, "_lot7p_voice_callback_words", 4),
                                       (omf.GF1_DISPATCH, 525, "_lot7p_voice_callback_words", 12),
                                       (omf.GF1_DISPATCH, 584, "_lot7p_voice_callback_words", 20),
                                       (omf.GF1_DISPATCH, 430, "_lot7p_voice_callback_words", 32),
                                       (omf.GF1_MIDI, 67, "_lot7p_voice_callback_words", 36),
                                       (omf.GF1_MIDI, 104, "_lot7p_voice_callback_words", 40),
                                       (omf.GF1_SCALE_NOTE, 53, "_lot7p_gf1_scale_table", 508),
                                       (omf.GF1_SCALE_NOTE, 69, "_lot7p_gf1_scale_table", 4),
                                       (omf.GF1_BEND, 189, "_lot7p_note_channels", 2),
                                       (omf.GF1_NOTE_STATUS, 27, "_lot7p_layer_voices", -2),
                                       (omf.GF1_STOP_NOTE, 64, "_lot7p_layer_voices", -2),
                                       (omf.GF1_STOP_NOTE, 86, "_lot7p_note_voices", 19),
                                       (omf.GF1_WAIT_NOTE_VOICE, 174, "_lot7p_note_status", 1),
                                       (omf.GF1_WAIT_NOTE_VOICE, 207, "_lot7p_note_channels", 11)):
            code, bindings, _ = omf.GF1_MODULES[sym]
            fragment = omf.Mixed32Fragment(code, bindings)
            operands, writes = gf1.operands(fragment, 0x800, native.GF_STATE, targets)
            address = native.GF_STATE[name] + field
            self.assertIn((site, name, address), operands)
            self.assertIn((0x800 + site, address), writes)
            wrong = code[:site] + bytes(4) + code[site+4:]
            with self.assertRaises(ValueError):
                gf1.operands(replace(fragment, data=wrong), 0x800, native.GF_STATE, targets)
