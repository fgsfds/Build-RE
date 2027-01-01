"""GF1 banked addresses, packed voices and port calls from Watcom 10.5."""

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import build_native
import omf_leaf as omf
import qualify_c as qc
import verify_native as native
from test_c_note_field import module


def level_fixture(public=omf.GF1_SYNTH_VOLUME):
    """Synthetic instructions for testing the IRQ guards, addends and call sites."""
    if public == omf.GF1_PLAY:
        code = bytearray(465)
        code[18:21] = b"\x66\x9c\xfa"
        for site in (64, 133, 452):
            code[site:site+2] = b"\x66\x9d"
        for site in (37, 93):
            code[site] = 0xba
        for site in (21, 45, 59, 101, 123, 128, 202, 359, 372, 396, 425, 442, 447):
            code[site] = 0xe8
        return bytes(code)
    if public == omf.GF1_VOLUME_HANDLER:
        code = bytearray(1004)
        code[556] = 14
        for site in (51, 69, 87, 92, 110, 128, 141, 273, 298, 316, 342, 367, 385,
                     410, 425, 443, 448, 581, 594, 644, 662, 680, 698, 716, 734,
                     770, 795, 901, 918, 936, 954, 959, 977):
            code[site-1] = 0xe8
        return bytes(code)
    if public == omf.GF1_PARAMETER:
        code = bytearray(682)
        for site in (238, 460, 475, 521, 545, 590, 604, 621, 642, 654, 669):
            code[site] = 0xe8
        return bytes(code)
    if public == omf.GF1_MIDI_BEND:
        return bytes(219) + b"\xe8" + bytes(12)
    if public == omf.GF1_CALC_TREMOLO:
        return bytes(296)
    size, enter, leave, calls, fields = {
        omf.GF1_SILENCE_PATCH: (248, 13, 236, (21, 103, 210, 231), ()),
        omf.GF1_SET_VIBRATO: (352, 57, 341, (60, 244, 271, 311, 336), ()),
        omf.GF1_CHANGE_VOLUME: (
            1080, 12, 1066,
            (17, 210, 225, 252, 270, 275, 293, 311, 324, 794, 812, 830, 873, 891, 909,
             927, 962, 980, 1015, 1033, 1038, 1056, 1061), ((102, -2), (138, -2))),
        omf.GF1_SYNTH_VOLUME: (168, 69, 157, (72, 131, 152), ()),
        omf.GF1_CHANNEL_VOLUME: (128, 36, 116, (42, 90, 111), ((66, 1),)),
        omf.GF1_CHANNEL_BALANCE: (164, 58, 151, (61, 92, 110, 125, 146), ((32, 10), (54, 10))),
    }[public]
    code = bytearray(size)
    code[enter:enter+3] = b"\x66\x9c\xfa"
    code[leave:leave+2] = b"\x66\x9d"
    for site in calls:
        code[site] = 0xe8
    for site, addend in fields:
        code[site:site+4] = addend.to_bytes(4, "little", signed=True)
    return bytes(code)


class GravisModules(unittest.TestCase):
    def test_card_driver_omf_symbols_and_companions(self):
        self.assertEqual(qc.GF1_LAYOUT.keys(), omf.GF1_PUBLICS.keys())
        for stem, public in omf.GF1_PUBLICS.items():
            with self.subTest(public=public):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                code, bindings, tail = omf.GF1_MODULES[public]
                if isinstance(code, omf.CodeDigest):
                    code = level_fixture(public)
                    pin = omf.CodeDigest(len(code), sha256(code).hexdigest())
                    self.enterContext(patch.dict(omf.GF1_MODULES, {public: (pin, bindings, tail)}))
                    entry = build_c.gf1_entry(public)
                shape = omf.gf1_record_shape(public, code)
                fragment = build_c.extract_compiled(module(shape), entry)
                self.assertEqual(omf.template_bytes(fragment), code)
                self.assertEqual(getattr(fragment, "bindings", ()), bindings)
                self.assertEqual(len(fragment), qc.GF1_LAYOUT[stem][1])
                loop = (public in (*omf.GF1_MEMORY, *omf.GF1_IRQ, omf.GF1_VOICE_INIT, omf.GF1_DMA_WAIT,
                                   omf.GF1_PLAY, omf.GF1_NOTE_INIT, omf.GF1_CALC_TREMOLO, omf.GF1_BEND, omf.GF1_MIDI_BEND,
                                   omf.GF1_PARAMETER, omf.GF1_SET_VIBRATO, omf.GF1_SILENCE_PATCH, omf.GF1_SYNTH_VOLUME,
                                   omf.GF1_CHANNEL_VOLUME, omf.GF1_CHANNEL_BALANCE,
                                   omf.GF1_VIBRATO_TICK, omf.GF1_SCALE_NOTE,
                                   omf.GF1_VOICE_STATUS, omf.GF1_NOTE_STATUS, omf.GF1_WAIT_NOTE_VOICE,
                                   omf.GF1_STOP_NOTE, omf.GF1_SUSTAIN, omf.GF1_FORGET_PATCH, omf.GF1_SILENCE_CHANNEL,
                                   omf.GF1_PATCH_READ, omf.GF1_UPLOAD, omf.GF1_DOWN, omf.GF1_RESET, omf.GF1_DISPATCH,
                                   omf.GF1_SPLIT, omf.GF1_REFILL, omf.GF1_RESET_BUFFERS, omf.GF1_UNLOAD_PATCH))
                profile = "watcom-10.5-gf1-loop" if loop else "watcom-10.5-gf1"
                self.assertEqual(entry["profile"], profile)
                if tail:
                    self.assertNotIn(tail, omf.GF1_MODULES)
                    self.assertTrue(shape[-4][1].endswith(omf.named_record(tail) +
                                                         len(code).to_bytes(4, "little") + b"\0"))
                for i, (tag, body) in enumerate(shape):
                    if tag not in (0x91, 0x96, 0x99, 0x8c, 0xa1, 0x9d):
                        continue
                    changed = shape.copy()
                    changed[i] = (tag, body[:-1] + bytes([body[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(changed), entry)
                for k in ("mixed32", "rel32"):
                    for i in range(len(entry.get(k, []))):
                        for field, bad in (("symbol", "_other"), ("target_source", "other.asm"),
                                           ("define", "NOT_A_PORT"), ("offset", 0.25)):
                            changed = deepcopy(entry)
                            changed[k][i][field] = bad
                            with self.assertRaises(ValueError):
                                build_c.extract_compiled(module(shape), changed)

    def test_synth_volume_needs_both_curve_reads_and_the_startup_fill(self):
        blob = bytearray(4096)
        curve, levels = 0x3468, 0xf5d7c
        records = []
        for site, opcode, target, width in ((81, b"\x8a\x80", curve, 2), (117, b"\x8a\x92", curve, 2),
                                            (102, b"\x8b\x04\x45", levels - 2, 4),
                                            (138, b"\x8b\x04\x45", levels - 2, 4),
                                            (2151, b"\xb8", levels, 4)):
            blob[site-len(opcode):site+4] = opcode + target.to_bytes(4, "little")
            records.append((site, 2, target, width))

        def check(rows):
            qc.gf1_volume_fields(blob, [rows], 0, 0, 2000, curve, levels)

        check(records)
        for i, (site, obj, target, width) in enumerate(records):
            blob[site-1] ^= 1
            with self.assertRaises(ValueError):
                check(records)
            blob[site-1] ^= 1
            for wrong in ((site, obj, target, 6 - width), (site, obj, target + 1, width), (site, 1, target, width)):
                with self.assertRaises(ValueError):
                    check(records[:i] + [wrong] + records[i+1:])

    def test_synth_volume_rejects_substitute_code_and_displaced_tail(self):
        public = omf.GF1_SYNTH_VOLUME
        source = "src/game/music_operation_31d34.asm"
        entry = build_c.REPLACEMENTS[source]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(entry["inline_ranges"], [[69, 3], [157, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 163)
        pin, bindings, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (168, "lot7p_synth_volume_end_"))
        self.assertEqual([(b.offset, b.define) for b in bindings], [
            (28, "MUSIC_RUNTIME_FLAG"), (37, "STATE_3468"), (65, "STATE_F5D7C"),
            (73, "VOICE_ENTER_CRITICAL"), (78, "MUSIC_CHANNELS"), (110, "STATE_F5B3C"),
            (132, "MUSIC_OPERATION_317A8"), (144, "STATE_F5DA0"), (153, "VOICE_LEAVE_CRITICAL")])
        candidate = level_fixture(public)
        with self.assertRaises(ValueError):
            omf.gf1_record_shape(public, candidate)
        synthetic = omf.CodeDigest(len(candidate), sha256(candidate).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, bindings, tail)}):
            shape = omf.gf1_record_shape(public, candidate)
            self.assertEqual(omf.extract_gf1(module(shape), public, bindings).data, candidate)
            self.assertEqual([len(body) - 5 for tag, body in shape if tag == 0xa1], [148, 27])
            for i, (tag, body) in enumerate(shape):
                if tag == 0xa1:
                    for site in (5, len(body) - 1):
                        bad = shape.copy()
                        bad[i] = tag, body[:site] + bytes([body[site] ^ 1]) + body[site+1:]
                        with self.assertRaises(ValueError):
                            omf.extract_gf1(module(bad), public, bindings)
        with self.assertRaises(ValueError):
            omf.extract_gf1(module(shape), public, bindings)

    def test_tremolo_uses_three_data_fields_and_no_inline_instructions(self):
        public = omf.GF1_CALC_TREMOLO
        entry = build_c.REPLACEMENTS["src/game/music_operation_3221c.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertNotIn("inline_ranges", entry)
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 296)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_3221c"],
                         (6188, 296, ("music_operation_317a8", 3512, 1080, 210)))
        pin, bindings, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (296, "lot7p_tremolo_end_"))
        self.assertEqual([(b.kind, b.offset, b.symbol) for b in bindings], [
            ("abs32", 18, "_lot7p_note_voices"), ("abs32", 36, "_lot7p_note_channels"),
            ("abs32", 190, "_lot7p_voice_count")])
        candidate = level_fixture(public)
        with self.assertRaises(ValueError):
            omf.gf1_record_shape(public, candidate)
        synthetic = omf.CodeDigest(296, sha256(candidate).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, bindings, tail)}):
            shape = omf.gf1_record_shape(public, candidate)
            self.assertEqual([len(body) - 5 for tag, body in shape if tag == 0xa1], [174, 129])
            self.assertEqual(omf.extract_gf1(module(shape), public, bindings).data, candidate)
            with self.assertRaises(ValueError):
                omf.extract_gf1(module(shape), public, bindings[::-1])

    def test_pitch_range_writer_and_all_channel_defaults(self):
        from struct import pack
        data_at, page, flag, handler = 37, 4096, 100, 400
        image = bytearray(data_at + page + flag)
        image += pack("<113I", 1, *[v for v in (2, 0, 0, 0, 100, 127, 16) for _ in range(16)])
        site = handler + 292
        image[data_at+site-3:data_at+site+4] = b"\x89\x04\x8d" + pack("<I", flag + 4)
        pages = [[(site, 2, flag + 4, 2)], []]

        def check(blob, records=pages):
            return qc.gf1_channel_defaults(blob, records, data_at, page, flag, handler)

        self.assertEqual(check(image), flag + 4)
        for at in [data_at+site-3, data_at+site, *range(data_at+page+flag, len(image), 4)]:
            bad = image.copy()
            bad[at] ^= 1
            with self.assertRaises(ValueError, msg=at):
                check(bad)
        for bad in ([[], []], [[(site, 2, flag + 4, 4)], []], [pages[0], [(flag+448, 2, 0, 2)]]):
            with self.assertRaises(ValueError):
                check(image, bad)

    def test_volume_callback_operands_cross_six_code_records(self):
        public = omf.GF1_VOLUME_HANDLER
        entry = build_c.REPLACEMENTS["src/game/music_operation_33424.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(entry["profile"], "watcom-10.5-gf1")
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 1004)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_33424"], (10804, 1004, ()))
        pin, fields, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, len(fields), tail), (1004, 66, "lot7p_note_volume_handler_end_"))
        self.assertEqual([(f.offset, f.symbol_addend) for f in fields if f.symbol_addend], [(556, 14)])
        self.assertEqual([f.offset for f in fields if f.symbol == "lot7p_read_port_word_"], [141, 594])
        self.assertEqual([f.offset for f in fields if f.symbol == "lot7p_write_port_word_"], [298, 367, 410])
        code = level_fixture(public)
        test_pin = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (test_pin, fields, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual([len(data)-5 for t, data in shape if t == 0xa1], [172, 174, 174, 174, 174, 143])
            obj = module(shape)
            for i, field in enumerate(fields):
                wrong = list(fields)
                wrong[i] = replace(field, offset=field.offset + 1)
                with self.assertRaises(ValueError):
                    omf.extract_gf1(obj, public, tuple(wrong))

    def test_patch_silence_has_two_scans_and_one_critical_section(self):
        public = omf.GF1_SILENCE_PATCH
        entry = build_c.REPLACEMENTS["src/game/music_operation_33810.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(entry["inline_ranges"], [[13, 3], [236, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 243)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_33810"],
                         (11808, 248, ("music_operation_31654", 3172, 112, 20)))
        pin, fields, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, len(fields), tail), (248, 8, "lot7p_silence_patch_notes_end_"))
        self.assertEqual([(f.offset, f.symbol) for f in fields], [
            (17, "_lot7p_note_voices"), (22, "lot7p_increment_voice_critical_depth_"),
            (104, "lot7p_stop_note_voice_"), (122, "_lot7p_voice_count"),
            (131, "_lot7p_note_voices"), (211, "lot7p_wait_note_voice_"),
            (223, "_lot7p_voice_count"), (232, "lot7p_leave_voice_critical_")])
        code = level_fixture(public)
        pin = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (pin, fields, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual([len(data)-5 for t, data in shape if t == 0xa1], [173, 82])
            obj = module(shape)
            for i, field in enumerate(fields):
                wrong = list(fields)
                wrong[i] = replace(field, offset=field.offset + 1)
                with self.assertRaises(ValueError):
                    omf.extract_gf1(obj, public, tuple(wrong))

    def test_vibrato_controller_calls_and_counter(self):
        public = omf.GF1_SET_VIBRATO
        entry = build_c.REPLACEMENTS["src/game/music_operation_31ddc.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(entry["inline_ranges"], [[57, 3], [341, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 347)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_31ddc"],
                         (5100, 352, ("music_operation_33b68", 12664, 682, 238, 604)))
        pin, fields, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, len(fields), tail), (352, 12, "lot7p_set_vibrato_end_"))
        self.assertEqual([(f.offset, f.symbol) for f in fields if f.kind == "rel32"], [
            (61, "lot7p_increment_voice_critical_depth_"), (245, omf.MUSIC_REGISTER_PUBLIC),
            (272, "lot7p_music_operation_320a8_"), (312, omf.GF1_CALC_VIBRATO),
            (337, "lot7p_leave_voice_critical_")])
        self.assertEqual([f.offset for f in fields if f.symbol == "_lot7p_vibrato_voice_count"],
                         [226, 234, 257, 265])
        code = level_fixture(public)
        pin = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (pin, fields, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual([len(data)-5 for t, data in shape if t == 0xa1], [172, 174, 13])
            obj = module(shape)
            for i, field in enumerate(fields):
                wrong = list(fields)
                wrong[i] = replace(field, offset=field.offset + 1)
                with self.assertRaises(ValueError):
                    omf.extract_gf1(obj, public, tuple(wrong))

    def test_controller_dispatch_and_reset_operands(self):
        public = omf.GF1_PARAMETER
        entry = build_c.REPLACEMENTS["src/game/music_operation_33b68.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 682)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_33b68"],
                         (12664, 682, ("audio_backend_query_2d180", -14448, 2213, 1532)))
        pin, fields, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, len(fields), tail), (682, 31, None))
        self.assertEqual([(f.offset, f.symbol) for f in fields if f.kind == "rel32"], [
            (239, "lot7p_set_vibrato_"), (461, omf.GF1_CHANNEL_VOLUME), (476, omf.GF1_CHANNEL_BALANCE),
            (522, omf.GF1_CHANNEL_VOLUME), (546, omf.GF1_SUSTAIN), (591, omf.GF1_SUSTAIN),
            (605, "lot7p_set_vibrato_"), (622, omf.GF1_BEND), (643, omf.GF1_CHANNEL_VOLUME),
            (655, omf.GF1_CHANNEL_BALANCE), (670, omf.GF1_SILENCE_CHANNEL)])
        arrays = {}
        for f in fields:
            if f.kind == "abs32":
                self.assertEqual(f.target_source, "src/game/music_defaults.asm")
                arrays.setdefault(f.symbol, []).append(f.offset)
        self.assertEqual(arrays, {
            "_lot7p_rpn_msb": [254, 307, 349, 389, 574],
            "_lot7p_rpn_lsb": [268, 321, 362, 402, 560],
            "_lot7p_pbs_msb": [292], "_lot7p_pbs_lsb": [335, 375, 415],
            "_lot7p_channel_volume": [440, 491, 632],
            "_lot7p_channel_expression": [430, 501, 638]})
        code = level_fixture(public)
        pin = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (pin, fields, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual([len(data)-5 for t, data in shape if t == 0xa1], [176, 178, 172, 156])
            obj = module(shape)
            for i, f in enumerate(fields):
                wrong = list(fields)
                wrong[i] = replace(f, offset=f.offset + 1)
                with self.assertRaises(ValueError):
                    omf.extract_gf1(obj, public, tuple(wrong))

    def test_midi_pitch_channel_range_table_and_tail_entry(self):
        public = omf.GF1_MIDI_BEND
        entry = build_c.REPLACEMENTS["src/game/music_operation_33a80.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 232)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_33a80"],
                         (12432, 232, ("audio_backend_query_2d180", -14448, 2213, 1540)))
        pin, fields, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (232, None))
        self.assertEqual([(b.offset, b.kind, b.symbol, b.define) for b in fields], [
            (25, "abs32", "_lot7p_pbs_msb", "STATE_30E4"),
            (154, "abs32", "_lot7p_gf1_log_table", "STATE_30B0"),
            (168, "abs32", "_lot7p_gf1_log_table", "STATE_30B0"),
            (220, "rel32", omf.GF1_BEND, "FUNCTION_31C60")])
        code = level_fixture(public)
        synthetic = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, fields, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual([len(data)-5 for t, data in shape if t == 0xa1], [172, 60])
            obj = module(shape)
            for i in range(len(fields)):
                wrong = list(fields)
                wrong[i] = replace(fields[i], offset=fields[i].offset + 1)
                with self.assertRaises(ValueError):
                    omf.extract_gf1(obj, public, tuple(wrong))

    def test_voice_volume_signed_levels_calls_and_irq_exclusions(self):
        public = omf.GF1_CHANGE_VOLUME
        entry = build_c.REPLACEMENTS["src/game/music_operation_317a8.asm"]
        self.assertEqual(entry, build_c.gf1_entry(public))
        self.assertEqual(entry["inline_ranges"], [[12, 3], [1066, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 1075)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_317a8"],
                         (3512, 1080, ("music_operation_31be0", 4592, 128, 90)))
        for setter, site in ((omf.GF1_CHANNEL_VOLUME, 91), (omf.GF1_SYNTH_VOLUME, 132)):
            call, = [b for b in omf.GF1_MODULES[setter][1] if b.symbol == public]
            self.assertEqual((call.kind, call.offset, call.target_source),
                             ("rel32", site, "src/game/music_operation_317a8.asm"))
        pin, bindings, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (1080, "lot7p_voice_volume_end_"))
        self.assertEqual((len(bindings), sum(b.kind == "abs32" for b in bindings)), (48, 25))
        self.assertEqual([(b.offset, b.define, b.symbol_addend) for b in bindings if b.symbol_addend],
                         [(102, "STATE_F5D7A", -2), (138, "STATE_F5D7A", -2)])
        self.assertEqual([b.offset for b in bindings if b.define == "STATE_32EA"],
                         [266, 289, 808, 887, 923, 976, 1026, 1049])
        self.assertEqual([b.offset for b in bindings if b.define == "FUNCTION_35C58"], [325])
        self.assertEqual([b.offset for b in bindings if b.define == "FUNCTION_3221C"], [211])
        code = level_fixture(public)
        self.assertEqual([b.offset - 1 for b in bindings if b.kind == "rel32"],
                         [i for i, op in enumerate(code) if op == 0xe8])
        with self.assertRaises(ValueError):
            omf.gf1_record_shape(public, code)
        synthetic = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, bindings, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual(omf.extract_gf1(module(shape), public, bindings).data, code)
            chunks = [(i, body) for i, (tag, body) in enumerate(shape) if tag == 0xa1]
            self.assertEqual([int.from_bytes(body[1:5], "little") for i, body in chunks],
                             [0, 173, 329, 501, 673, 846, 1020])
            for i, body in chunks:
                for k in (1, 5, len(body) - 1):
                    bad = shape.copy()
                    bad[i] = (0xa1, body[:k] + bytes([body[k] ^ 1]) + body[k+1:])
                    with self.assertRaises(ValueError):
                        omf.extract_gf1(module(bad), public, bindings)
            for site in (102, 138):
                bad = shape.copy()
                i, body = chunks[0]
                bad[i] = (0xa1, body[:5+site] + bytes(4) + body[9+site:])
                with self.assertRaises(ValueError):
                    omf.extract_gf1(module(bad), public, bindings)

    def test_channel_volume_binds_the_channel_byte_and_the_per_voice_call(self):
        public = omf.GF1_CHANNEL_VOLUME
        entry = build_c.gf1_entry(public)
        self.assertEqual(entry["inline_ranges"], [[36, 3], [116, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 123)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_31be0"],
                         (4592, 128, ("music_operation_33b68", 12664, 682, 460, 521, 642)))
        pin, bindings, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (128, "lot7p_channel_volume_end_"))
        self.assertEqual([(b.offset, b.define) for b in bindings], [
            (43, "VOICE_ENTER_CRITICAL"), (57, "MUSIC_CHANNELS"), (66, "STATE_F5B3D"),
            (91, "MUSIC_OPERATION_317A8"), (103, "STATE_F5DA0"), (112, "VOICE_LEAVE_CRITICAL")])
        candidate = level_fixture(public)
        with self.assertRaises(ValueError):
            omf.gf1_record_shape(public, candidate)
        synthetic = omf.CodeDigest(len(candidate), sha256(candidate).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, bindings, tail)}):
            entry = build_c.gf1_entry(public)
            body = module(omf.gf1_record_shape(public, candidate))
            self.assertEqual(build_c.extract_compiled(body, entry).data, candidate)
            slot, = [b for b in entry["mixed32"] if b["offset"] == 66]
            self.assertEqual((slot["symbol"], slot["symbol_addend"]), ("_lot7p_note_channels", 1))
            for wrong in (0, 2, 1.0):
                slot["symbol_addend"] = wrong
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(body, entry)
        with self.assertRaises(ValueError):
            omf.extract_gf1(body, public, bindings)

    def test_channel_balance_checks_the_split_code_and_all_port_calls(self):
        public = omf.GF1_CHANNEL_BALANCE
        entry = build_c.gf1_entry(public)
        self.assertEqual(entry["inline_ranges"], [[58, 3], [151, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 159)
        self.assertEqual(qc.GF1_LAYOUT["music_operation_3395c"],
                         (12140, 164, ("music_operation_33b68", 12664, 682, 475, 654)))
        pin, bindings, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (164, "lot7p_balance_end_"))
        self.assertEqual([(b.offset, b.define) for b in bindings], [
            (32, "STATE_F5B46"), (43, "MUSIC_CHANNELS"), (54, "STATE_F5B46"),
            (62, "VOICE_ENTER_CRITICAL"), (88, "VOICE_SELECT_PORT"), (93, "WRITE_PORT_BYTE"),
            (106, "VOICE_REGISTER_PORT"), (111, "WRITE_PORT_BYTE"), (121, "VOICE_DATA_PORT"),
            (126, "WRITE_PORT_BYTE"), (138, "VOICE_COUNT"), (147, "VOICE_LEAVE_CRITICAL")])
        candidate = level_fixture(public)
        with self.assertRaises(ValueError):
            omf.gf1_record_shape(public, candidate)
        synthetic = omf.CodeDigest(len(candidate), sha256(candidate).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, bindings, tail)}):
            shape = omf.gf1_record_shape(public, candidate)
            self.assertEqual([len(body) - 5 for tag, body in shape if tag == 0xa1], [142, 29])
            body = module(shape)
            self.assertEqual(omf.extract_gf1(body, public, bindings).data, candidate)
            for site in (32, 54, 93, 111, 126):
                entry = build_c.gf1_entry(public)
                field, = [b for b in entry["mixed32"] if b["offset"] == site]
                field["symbol"] = "_lot7p_note_voices"
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(body, entry)
        with self.assertRaises(ValueError):
            omf.extract_gf1(body, public, bindings)

    def test_irq_exclusion_and_only_the_placed_bytes_count(self):
        for public, (code, _, _) in omf.GF1_MODULES.items():
            if isinstance(code, omf.CodeDigest):
                code = level_fixture(public)
            entry = build_c.gf1_entry(public)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            headers = [h for _, _, h in build_c.header_inputs(entry)]
            build_c.validate_inline_assembly(entry, source, headers)
            shared_only = (omf.GF1_TIMER_INIT, omf.GF1_DMA_CONFIG, omf.GF1_DMA_MASK, omf.GF1_MEM_INIT)
            irq = {"voiceirq.h", "gf1irq.h", "gf1os.h"}.intersection(omf.GF1_HEADERS.get(public, ()))
            inline = (irq or public in omf.GF1_DMA) and public not in shared_only
            instructions = [b"\x66\x9c\xfa", b"\x66\x9d"] if inline else []
            if public == omf.GF1_PLAY:
                instructions.extend([b"\x66\x9d"] * 2)
            if public in (omf.GF1_TIMER_ON1, omf.GF1_TIMER_ON2, omf.GF1_XFER_START, omf.GF1_QUEUE):
                instructions.append(b"\x66\x9d")
            if public == omf.GF1_SERVICE:
                self.assertEqual(entry["inline_ranges"], [[74, 2], [76, 24]])
                instructions = [b"\x1e\x07", code[76:100]]
                self.assertEqual(code[74:76], instructions[0])
                self.assertEqual(code[98:100], b"\x75\xe8")
                for inst in (b"push ds", b"pop es", b"and word", b"call lot7p", b"test word", b"jnz short"):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(inst, b"nop"), headers)
            if public in (omf.GF1_POLL, omf.GF1_MIDI_SERVICE):
                poll = public == omf.GF1_POLL
                instructions = [b"\xfa"] if poll else [b"\x1e\x07"]
                self.assertEqual([code[i:i+n] for i, n in entry["inline_ranges"]], instructions)
                for inst in ((b"cli",) if poll else (b"push ds", b"pop es")):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(inst, b"nop"), headers)
            if public == omf.GF1_INIT:
                instructions.extend([b"\x66\x9d"] * 3)
            if public in (omf.GF1_MEM_ALLOC, omf.GF1_LOAD, omf.GF1_VOICE_STATUS):
                instructions.extend([b"\x66\x9d", b"\x66\x9d"])
            if public == omf.GF1_DISPATCH:
                instructions.insert(1, b"\xfa")
                self.assertEqual(entry["inline_ranges"], [[8, 3], [443, 1], [649, 2]])
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source.replace(b"cli", b"nop"), headers)
            if public == omf.GF1_DMA_WAIT:
                instructions[1:1] = [b"\xfa", b"\xfa"]
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source.replace(b"cli", b"nop"), headers)
            if public == omf.GF1_REQUEST:
                instructions = [b"\x1e", b"\x1f"]
                self.assertEqual([code[i:i+n] for i, n in entry["inline_ranges"]], instructions)
                self.assertEqual(code[110:116], b"\xff\x96\xd9\0\0\0")
                for inst in (b"push ds", b"pop ds"):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(inst, b"nop"), headers)
            if public == omf.GF1_STOP:
                instructions[1:1] = [b"\x1e", b"\x1f"]
                self.assertEqual(code[144:150], b"\xff\x96\xd9\0\0\0")
                for inst in (b"push ds", b"pop ds"):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(inst, b"nop"), headers)
            data_size = 16 if public == omf.GF1_VIBRATO_TICK else 0
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code) - data_size - sum(map(len, instructions)))
            if inline:
                self.assertEqual([code[i:i+n] for i, n in entry["inline_ranges"]], instructions)
                for inst in (b"pushf", b"cli", b"popf"):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(inst, b"nop"),
                                                         [h.replace(inst, b"nop") for h in headers])
                bad = deepcopy(entry)
                bad["inline_ranges"][1][0] -= 1
                with self.assertRaises(ValueError):
                    build_c.c_byte_kinds(bad)

    def test_interrupt_callbacks_need_both_the_clear_and_the_installer(self):
        key = qc.DOS_ORDER[0]
        base, _, _ = qc.VOICE_INIT_DATA_ANCHORS[key]
        layout = SimpleNamespace(code_pages=8, data_pages=4, final_page_size=4096, data_size=0x20000)
        blob = bytearray(12*4096)
        pages = [[] for _ in range(12)]
        blob[32768+base+60:32768+base+64] = b"\x20\x03\x21\x03"
        installed = (0x4bf6, 0x4c04, 0x4c2e, 0x4c3c, 0x4c66, 0x4c74, 0x4c9d, 0x4cb9, 0x4cff, 0x4cdf)
        names = [f"VOICE_CALLBACK_SLOT_{i}" for i in range(4)] + [
            "STATE_3310", "STATE_3314", "STATE_3318", "STATE_331C", "STATE_3320", "STATE_3324"]
        checks = []
        for i, secondary in enumerate(installed, 1):
            word = base + 88 + 4*i
            for site, opcode in ((19264 + 8 + 6*i, b"\x89\x15"), (secondary, b"\xb8")):
                blob[site-len(opcode):site+4] = opcode + word.to_bytes(4, "little")
                pages[site//4096].append((site%4096, 2, word, 2))
                checks.append(site)

        def check():
            fields = {}
            with patch.object(qc, "voice_critical_context", return_value=({}, None)):
                qc.gf1_dispatch_fields(blob, pages, layout, 0, key, {}, lambda name, delta, size: delta,
                                       set(names), lambda name, word, width: fields.update({name: (word, width)}))
            return fields

        self.assertEqual(check(), {name: (base+92+4*i, 2) for i, name in enumerate(names)})
        for site in checks:
            blob[site] ^= 4
            with self.assertRaises(ValueError):
                check()
            blob[site] ^= 4
        page = pages[installed[-1]//4096]
        page[-1] = (*page[-1][:3], 4)
        with self.assertRaises(ValueError):
            check()

    def test_voice_record_and_port_offsets_in_every_original_layout(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for key in qc.DOS_ORDER:
            image, = [im for im in manifest["images"] if (im["version"], im["program"]) == key]
            base = qc.VOICE_BASE[key]
            data = qc.VOICE_INIT_DATA_ANCHORS[key][0]
            row = next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == "voice_support_35bfb")
            depth = next(e["values"]["VOICE_CRITICAL_DEPTH"] for e in row["editions"]
                         if (e["version"], e["name"]) == key)
            end = data + qc.VOICE_INIT_DATA_ANCHORS[key][1]
            for stem, sites in (("music_operation_316d0", {12: end - 888, 18: data - 452,
                                                           23: depth - 2056, 69: depth - 616,
                                                           151: depth - 40, 158: depth - 36,
                                                           173: base + 10804, 187: base + 10652}),
                                ("music_operation_31c60", {24: depth - 2056, 75: depth - 605,
                                                           103: data + 64, 121: data + 66, 140: data + 68,
                                                           160: depth - 4, 189: depth - 614}),
                                ("music_operation_32384", {53: end - 248, 62: end - 756, 69: end - 752}),
                                ("music_operation_323fc", {27: depth - 2056, 60: data + 64,
                                                           81: data + 66, 99: data + 70, 153: data + 68}),
                                ("music_operation_32540", {11: depth - 2056, 37: data + 64,
                                                           55: data + 66, 68: data + 70}),
                                ("music_operation_325e0", {27: depth - 1002}),
                                ("music_operation_32630", {27: depth - 2056, 47: data + 64, 65: data + 66,
                                                           78: data + 70, 97: data + 66, 115: data + 70,
                                                           138: data + 70, 167: depth - 744, 174: depth - 743,
                                                           207: depth - 605, 217: depth - 36, 226: depth - 36}),
                                ("music_operation_3272c", {29: depth - 1002, 64: depth - 1002, 86: depth - 2037}),
                                ("music_operation_33300", {34: depth - 616, 43: depth - 616, 54: depth - 616,
                                                           69: depth - 742, 77: depth - 744, 86: depth - 743,
                                                           97: depth - 743, 118: depth - 4}),
                                ("music_operation_3338c", {17: depth - 2056, 37: data + 64, 57: data + 66,
                                                           72: data + 70, 95: data + 70}),
                                ("music_operation_33908", {8: depth - 616}),
                                ("music_operation_33a00", {17: depth - 2056, 51: depth - 4,
                                                           60: depth - 2056, 94: depth - 4}),
                                ("voice_operation_30a64", {13: data + 208, 25: depth - 2072, 67: depth - 2072,
                                                            82: depth - 2072, 121: depth - 2072}),
                                ("voice_operation_30b10", {51: depth - 2072}),
                                ("voice_operation_30d28", {34: depth - 2072}),
                                ("voice_operation_30d8c", {34: depth - 2072}),
                                ("runtime_platform_36b20", {14: depth + 472, 122: end - 1036}),
                                ("runtime_platform_36bac", {22: depth + 472}),
                                ("runtime_platform_36cd0", {12: depth + 472}),
                                ("runtime_platform_36cf8", {14: depth + 472}),
                                ("patch_file_read", {34: depth + 2}),
                                ("runtime_platform_36e0c", {26: end - 1018, 41: end - 1012, 48: end - 1016}),
                                ("runtime_platform_36ea4", {97: end - 1012, 105: end - 1018, 112: end - 1016}),
                                ("voice_support_35d18", {15: depth + 42, 21: depth + 40, 27: depth + 44,
                                                         36: depth + 57, 44: depth + 48, 50: depth + 52,
                                                         74: depth + 5, 101: data + 66, 119: data + 68,
                                                         135: depth + 6, 156: depth + 56}),
                                ("voice_support_35dcc", {29: data + 200, 55: data + 200, 91: depth + 5,
                                                         134: depth - 2, 144: depth - 2}),
                                ("voice_support_35ee4", {26: depth + 48, 32: depth + 52, 38: depth + 44,
                                                         68: depth + 40, 129: depth + 56, 223: data + 66,
                                                         244: data + 70, 282: depth + 42}),
                                ("voice_support_3646c", {70: data + 66, 88: data + 70, 109: data + 66,
                                                         124: data + 68, 177: data + 72}),
                                ("voice_support_36010", {16: data + 200, 31: data + 50, 47: depth - 2,
                                                         65: depth - 2, 77: depth - 2, 95: data + 200}),
                                ("voice_support_35728", {11: data + 84, 19: data + 50, 40: data + 60,
                                                         58: data + 124, 80: data + 62, 104: data + 128}),
                                ("voice_support_357a4", {10: data + 50, 23: depth + 7, 29: depth + 8}),
                                ("runtime_platform_375fc", {18: depth + 7, 34: end - 244, 54: depth - 2,
                                                            114: end - 244}),
                                ("music_operation_33f20", {13: data + 66, 28: data + 70, 107: data + 50}),
                                ("music_operation_34020", {9: base + 27536, 25: base + 27660}),
                                ("music_operation_34050", {58: data + 8, 82: depth + 8, 117: depth + 7,
                                                           126: depth + 5, 133: depth + 6}),
                                ("music_operation_34100", {18: depth - 4, 37: data + 64, 135: data + 68}),
                                ("music_operation_3429c", {11: data + 4, 40: depth - 2, 80: depth + 4}),
                                ("music_operation_34388", {8: depth - 2, 26: data + 4, 54: depth + 7, 61: depth + 8}),
                                ("music_operation_343ec", {16: data + 8, 59: depth + 5, 65: depth + 6,
                                                           71: data + 74, 111: data + 58, 124: depth + 4,
                                                           132: data + 48, 147: data + 56}),
                                ("music_operation_34580", {39: depth - 4, 52: data + 66, 67: data + 70,
                                                           194: data + 64, 345: data + 68, 688: depth - 4}),
                                ("music_operation_33e20", {9: data, 19: depth - 32, 194: depth - 32}),
                                ("voice_support_36140", {11: end - 238, 17: depth + 456, 44: depth + 72,
                                                         52: depth + 76, 59: depth - 4}),
                                ("voice_support_360a4", {10: data + 200, 32: depth + 57, 57: depth + 56,
                                                         71: data + 66, 131: data + 70}),
                                ("voice_operation_2f990", {23: data + 64, 44: data + 66, 59: data + 70}),
                                ("voice_support_35af8", {45: data + 64, 62: data + 66, 77: data + 68,
                                                        95: data + 66, 114: data + 68}),
                                ("write_voice_addresses", {24: depth - 0x23c8}),
                                ("runtime_platform_37010", {270: depth - 4, 278: data + 132}),
                                ("runtime_platform_37160", {10: data + qc.VOICE_INIT_DATA_ANCHORS[key][1] - 12,
                                                            16: depth + 520, 26: depth + 24}),
                                ("runtime_platform_37184", {56: data + 66, 71: data + 70, 82: depth + 24,
                                                            128: depth + 520, 139: data + 52, 169: data + 54}),
                                ("runtime_platform_37248", {111: depth + 24, 163: depth + 520}),
                                ("runtime_platform_3730c", {26: depth + 24, 32: depth + 520, 63: data + 66}),
                                ("runtime_platform_37378", {50: depth + 520, 78: depth + 24, 84: data + 70}),
                                ("voice_operation_2f900", {18: depth - 0x23c8}),
                                ("voice_operation_2f9e8", {25: data + 64, 43: data + 66, 73: data + 70,
                                                         131: data + 68, 411: data + 66, 449: data + 70}),
                                ("voice_operation_2fd88", {18: depth - 0x23c8, 53: depth - 0x826, 64: depth - 0x826}),
                                ("voice_operation_2fc24", {18: depth - 0x23c8}),
                                ("voice_operation_2fd44", {18: depth - 0x23c8}),
                                ("voice_operation_2fbc4", {21: depth - 0x23c8}),
                                ("voice_operation_30038", {17: depth - 0x23c8, 108: depth - 0x826}),
                                ("voice_operation_2fc68", {16: depth - 0x23c8, 24: depth - 4, 58: depth - 4,
                                                         32: data + 132, 68: data + 132, 99: data + 64,
                                                         119: data + 66, 137: data + 68, 159: data + 64,
                                                         180: data + 66, 195: data + 68}),
                                ("update_voice_control", {19: depth - 0x23c8, 31: data + 64, 203: data + 64,
                                                          112: data + 66, 282: data + 66, 320: data + 70})):
                public = omf.GF1_PUBLICS[stem]
                fragment = omf.extract_gf1(module(omf.gf1_record_shape(public)), public, omf.GF1_MODULES[public][1])
                source = f"src/game/{stem}.asm"
                assembly, = [manifest["assemblies"][p["assembly"]] for p in image["pieces"]
                             if manifest["assemblies"][p["assembly"]]["source"] == source]
                original = fragment.bind(assembly["defines"])
                for offset, target in sites.items():
                    self.assertEqual(original[offset:offset+4], target.to_bytes(4, "little"))
                if stem == "write_voice_addresses":
                    self.assertEqual(original[16:22], bytes.fromhex("69f0dd000000"))
                    caller = base + qc.GF1_LAYOUT[stem][0]
                    for site in (29, 73):
                        delta = int.from_bytes(original[site:site+4], "little", signed=True)
                        self.assertEqual(caller + site + 4 + delta, base + qc.GF1_LAYOUT["voice_support_35af8"][0])
                qc.require_voice_editions(next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == stem))

    def test_ultrasnd_uses_the_signed_entry_for_all_five_values(self):
        owner = "src/game/runtime_platform_3751e.asm"
        entry = build_c.REPLACEMENTS[owner]
        blob = bytes(64) + omf.INTEGER_WRAPPER_TEMPLATE
        fields = [b for b in omf.GF1_MODULES[omf.GF1_CONFIG][1] if b.target_source == owner]
        self.assertEqual([b.offset for b in fields], [42, 82, 121, 160, 199])
        for b in fields:
            self.assertEqual(qc.gf1_signed_target(b, entry, blob, [[]], 0, 64), 74)
        for wrong in (None, dict(entry, symbol=b.symbol), dict(entry, le_object=2)):
            with self.assertRaises(ValueError):
                qc.gf1_signed_target(b, wrong, blob, [[]], 0, 64)
        with self.assertRaises(ValueError):
            qc.gf1_signed_target(b, entry, blob[:-1] + b"\0", [[]], 0, 64)
        with self.assertRaises(ValueError):
            qc.gf1_signed_target(b, entry, blob, [[(72, 1, 64, 2)]], 0, 64)

    def test_ultrasnd_requires_a_short_data_link_to_the_complete_name(self):
        key = qc.DOS_ORDER[0]
        data = qc.VOICE_INIT_DATA_ANCHORS[key][0]
        layout = SimpleNamespace(code_pages=1, data_pages=4, final_page_size=3100, data_size=0xa000)
        image = {"pieces": [dict(assembly=0, start=0, size=4008, offset=4096)]}
        manifest = {"assemblies": [dict(source="src/game/shared_data.asm", size=4008)]}
        blob = bytearray(5 * 4096)
        blob[4096+3416:4096+3425] = b"ULTRASND\0"
        blob[4096+data:4100+data] = (3416).to_bytes(4, "little")
        fields = []

        def check(records):
            qc.gf1_config_fields(blob, [[], [], [], [], records], layout, 0, key, manifest, image,
                                 lambda *args: fields.append(args))

        with patch.object(qc, "voice_critical_context", return_value=({"VOICE_CRITICAL_DEPTH": 0x9000}, {})):
            site = data % 4096
            correct = [(site, 2, 3416, 2)]
            check(correct)
            self.assertEqual(fields, [("STATE_32A4", data, 2), ("STATE_F5D84", 0x8fe0, 4)])
            for bad in ([], [(site, 1, 3416, 2)], [(site, 2, 3416, 4)], [(site, 2, 3417, 2)]):
                with self.assertRaises(ValueError):
                    check(bad)
            blob[4096+3424] = 1
            with self.assertRaises(ValueError):
                check(correct)

    def test_dma_setup_writes_the_control_and_unaligned_flags(self):
        key = qc.DOS_ORDER[0]
        data = qc.VOICE_INIT_DATA_ANCHORS[key][0]
        depth = 0x9000
        layout = SimpleNamespace(code_pages=1, data_pages=4, final_page_size=3100, data_size=0xa000)
        blob = bytearray(4096)
        pages = [[]]
        setup, idle = 0x100, 0x200

        def placed(stem, delta, size):
            return {"voice_support_35d18": setup, "voice_support_3608c": idle}[stem]

        def write(site, opcode, target, width):
            blob[site-len(opcode):site+4] = opcode + target.to_bytes(4, "little")
            pages[0].append((site, 2, target, width))

        write(setup + 36, b"\x66\xa3", depth + 57, 4)
        write(setup + 156, b"\x88\x0d", depth + 56, 4)
        write(idle + 5, b"\x83\x3d", data + 200, 2)
        fields = []
        with patch.object(qc, "voice_critical_context", return_value=({"VOICE_CRITICAL_DEPTH": depth}, {})):
            def check():
                qc.gf1_dma_fields(blob, pages, layout, 0, key, {}, placed, lambda *args: fields.append(args))

            check()
            self.assertEqual(fields, [("STATE_336C", data + 200, 2), ("STATE_F5DDD", depth + 57, 4),
                                      ("STATE_F5DDC", depth + 56, 4)])
            pages[0].pop(0)
            for wrong, width in ((56, 4), (65, 4), (57, 2)):
                write(setup + 36, b"\x66\xa3", depth + wrong, width)
                with self.assertRaises(ValueError):
                    check()
                pages[0].pop()

    def test_note_callbacks_require_code_fixup_and_registration_call(self):
        site, handler, install = 65, 120, 400
        for op, argument in ((b"\xb8", b""), (b"\xba", b"\x8b\x45\xd8")):
            code = bytearray(site - 1) + op + handler.to_bytes(4, "little") + argument
            call = len(code)
            code += b"\xe8" + (install - call - 5).to_bytes(4, "little")
            record = (site, 1, handler, 4)

            def check(*records):
                qc.gf1_note_callback(code, [list(records)], 0, site, op, handler, install)

            check(record)
            for records in ((), (record, record), ((site, 2, handler, 4),), ((site, 1, handler, 2),),
                            ((site, 1, handler + 1, 4),), (record, (call + 1, 1, install, 4))):
                with self.assertRaises(ValueError):
                    check(*records)
            for pos in range(site - 1, len(code)):
                code[pos] ^= 1
                with self.assertRaises(ValueError):
                    check(record)
                code[pos] ^= 1

    def test_gf1_member_addends_must_match_the_compiled_object(self):
        for public, offset, member in ((omf.GF1_BEND, 75, 11), (omf.GF1_BEND, 189, 2),
                                       (omf.GF1_SCALE_NOTE, 69, 4), (omf.GF1_SCALE_NOTE, 53, 508),
                                       (omf.GF1_NOTE_STATUS, 27, -2), (omf.GF1_STOP_NOTE, 86, 19),
                                       (omf.GF1_WAIT_NOTE_VOICE, 174, 1), (omf.GF1_SUSTAIN, 69, 2),
                                       (omf.GF1_DMA_STOP, 32, 1), (omf.GF1_VOICE_INIT, 52, 4),
                                       (omf.GF1_IRQ_SET, 41, 6), (omf.GF1_IRQ_SET, 48, 2),
                                       (omf.GF1_IRQ_REMOVE, 97, 6), (omf.GF1_IRQ_REMOVE, 112, 2),
                                       (omf.GF1_XFER_SETUP, 27, 4), (omf.GF1_XFER_SETUP, 50, 12),
                                       (omf.GF1_XFER_NEXT, 97, 8), (omf.GF1_XFER_NEXT, 282, 2)):
            entry = build_c.gf1_entry(public)
            fragment = module(omf.gf1_record_shape(public))
            binding, = [b for b in entry["mixed32"] if b["offset"] == offset]
            self.assertEqual(binding["symbol_addend"], member)
            for wrong in (0, float(member), member + 4):
                binding["symbol_addend"] = wrong
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(fragment, entry)

    def test_vibrato_registration_skips_the_relocated_phase_table(self):
        symbol = omf.GF1_VIBRATO_TICK
        entry = build_c.gf1_entry(symbol)
        self.assertEqual(entry["entry_offset"], 16)
        self.assertEqual(build_c.c_byte_kinds(entry), b"\2" * 16 + b"\1" * 320)
        register = build_c.REPLACEMENTS["src/game/music_operation_3208c.asm"]["mixed32"]
        self.assertEqual([b["symbol"] for b in register], [symbol, omf.GF1_TIMER_ON2])
        shape = omf.gf1_record_shape(symbol)
        fragment = build_c.extract_compiled(module(shape), entry)
        self.assertIs(type(fragment), omf.VibratoFragment)
        self.assertEqual(fragment.internal_targets, ((0, 154), (4, 127), (8, 139), (12, 143), (123, 0)))
        fields = {b.define: 0x2000 for b in fragment.bindings}
        for start in (0x2a1ec, 0x31f3c):
            code = fragment.bind(dict(fields, CODE_BASE=start))
            for pos, delta in fragment.internal_targets:
                self.assertEqual(code[pos:pos+4], (start + delta).to_bytes(4, "little"))
            self.assertEqual(code[16:19], b"\x55\x89\xe5")
        with self.assertRaises(ValueError):
            fragment.bind(fields)
        with self.assertRaises(ValueError):
            fragment.bind(dict(fields, CODE_BASE=0xffffffff - 153))

        # A local CODE fixup cannot be replaced by an external reference,
        # even when its ordinal coincides with the segment number.
        i = next(i for i, record in enumerate(shape) if record[0] == 0x9d)
        for j in (0, 5, 10, 15, 30):
            bad = shape.copy()
            tag, rec = bad[i]
            self.assertEqual(rec[j+2], 0x14)
            bad[i] = tag, rec[:j+2] + b"\x16" + rec[j+3:]
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(bad), entry)

    def test_vibrato_table_has_two_independent_reads(self):
        entry = build_c.gf1_entry(omf.GF1_CALC_VIBRATO)
        sites = [(b["offset"], b["symbol"], b["target_source"]) for b in entry["mixed32"]
                 if b["define"] == "STATE_30B0"]
        self.assertEqual(sites, [(i, "_lot7p_gf1_log_table", "src/game/music_defaults.asm") for i in (248, 265)])

    def test_note_voice_status_releases_all_three_interrupt_exits(self):
        entry = build_c.gf1_entry(omf.GF1_VOICE_STATUS)
        self.assertEqual(entry["inline_ranges"], [[19, 3], [86, 2], [135, 2], [149, 2]])
        for index in range(1, 4):
            bad = deepcopy(entry)
            del bad["inline_ranges"][index]
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(bad)

    def test_note_layer_read_uses_the_high_word_of_the_previous_dword(self):
        code, bindings, _ = omf.GF1_MODULES[omf.GF1_NOTE_STATUS]
        layer, = [b for b in bindings if b.kind == "abs32"]
        self.assertEqual((layer.symbol, layer.offset, layer.symbol_addend),
                         ("_lot7p_layer_voices", 27, -2))
        self.assertEqual(code[27:34], b"\xfe\xff\xff\xff\xc1\xfb\x10")

    def test_shared_object_requires_all_publics_and_every_code_record(self):
        for group, starts, chunks, size, inline in (
                (omf.GF1_MEMORY, [0, 172, 480, 708, 808], [0, 172, 345, 517, 690, 862], 924, [0, 9, 5, 5, 5]),
                (omf.GF1_TIMERS, [0, 36, 232, 428, 536], [0, 101, 274, 447, 624], 642, [0, 7, 7, 5, 5]),
                (omf.GF1_IRQ, [0, 152], [0, 172], 291, [5, 5]),
                (omf.GF1_DMA, [0, 140, 432, 472], [0, 172, 345, 519], 583, [0, 5, 0, 5])):
            first = next(iter(group))
            shape = omf.gf1_record_shape(first)
            obj = module(shape)
            self.assertEqual([int.from_bytes(d[1:5], "little") for t, d in shape if t == 0xa1], chunks)
            self.assertEqual(list(group.values()), starts)
            code = b"".join(data[5:] for tag, data in shape if tag == 0xa1)
            self.assertEqual(len(code), size)
            for (public, pos), count in zip(group.items(), inline, strict=True):
                entry = build_c.gf1_entry(public)
                result = build_c.extract_compiled(obj, entry)
                self.assertEqual(code[pos:pos+len(result)], result.data)
                self.assertEqual(build_c.c_byte_kinds(entry).count(3), count)
                for wrong in group.keys() - {public}:
                    changed = deepcopy(entry)
                    changed["symbol"] = wrong
                    with self.assertRaises(ValueError):
                        build_c.c_byte_kinds(changed)
            if group in (omf.GF1_IRQ, omf.GF1_DMA):
                self.assertEqual(code[-7:], bytes.fromhex("5589e589ec5dc3"))
                self.assertEqual(sum(len(omf.GF1_MODULES[p][0]) for p in group), size - 7)
            # A change at the last public or its companion must invalidate the first.
            i = max(i for i, (t, _) in enumerate(shape) if t == 0xa1)
            body = shape[i][1]
            shape[i] = 0xa1, body[:-1] + bytes([body[-1] ^ 1])
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(shape), build_c.gf1_entry(first))

    def test_irq_table_requires_both_halves_of_the_far_address_in_both_directions(self):
        key = qc.DOS_ORDER[0]
        base, extent, _ = qc.VOICE_INIT_DATA_ANCHORS[key]
        table = base + extent - 1018
        layout = SimpleNamespace(code_pages=7, data_pages=4, final_page_size=4096, data_size=16384)
        start = 7*4096 + table
        pages = [[] for _ in range(11)]
        blob = bytearray(11*4096)
        blob[start-18:start] = bytes.fromhex("87008300810082008f008b0089008a004e49")
        blob[start:start+128:8] = bytes(range(8, 16)) + bytes(range(112, 120))
        for stem in ("runtime_platform_36e0c", "runtime_platform_36ea4"):
            pos = qc.GF1_LAYOUT[stem][0]
            data, fields, _ = omf.GF1_MODULES[omf.GF1_PUBLICS[stem]]
            blob[pos:pos+len(data)] = data
            for b in fields:
                if b.kind == "abs32":
                    site = pos + b.offset
                    value = table + b.symbol_addend
                    pages[site//4096].append((site%4096, 2, value, 2))
                    blob[site:site+4] = value.to_bytes(4, "little")

        def check(public):
            fields = []
            qc.gf1_irq_fields(blob, pages, layout, 0, key, lambda name, delta, size: delta,
                              public, lambda *args: fields.append(args))
            self.assertCountEqual(fields, [("STATE_33E2", table, 2), ("STATE_33E4", table+2, 2),
                                           ("STATE_33E8", table+6, 2)])

        for public in omf.GF1_IRQ:
            check(public)
            for at in (start, start + 64, start + 127, 25628 + 41, 25780 + 112):
                blob[at] ^= 1
                with self.assertRaises(ValueError):
                    check(public)
                blob[at] ^= 1
            for i, original in enumerate(pages[6]):
                pages[6][i] = original[:3] + (4,)
                with self.assertRaises(ValueError):
                    check(public)
                pages[6][i] = original
            pages[start//4096].append((start%4096+2, 1, 32, 2))
            with self.assertRaises(ValueError):
                check(public)
            pages[start//4096].pop()

    def test_interrupt_service_requires_startup_selector_and_code_fixup(self):
        entry = 0x200
        layout = SimpleNamespace(entry=entry)
        target = entry + 608
        code = bytearray(4096)
        code[target:target+8] = b"\x2e\x8e\x1d" + (entry+116).to_bytes(4, "little") + b"\xc3"
        binding = next(b for b in omf.GF1_MODULES[omf.GF1_MIDI_SERVICE][1] if b.offset == 11)
        correct = (target + 3, 1, entry + 116, 4)
        with patch.object(qc, "complete_placement", return_value=entry):
            self.assertEqual(qc.gf1_getds(code, [[correct]], 0, layout, {}, {}, binding), target)
            for records in ([], [correct, correct], [(target+3, 2, entry+116, 4)],
                            [(target+3, 1, entry+116, 2)], [(target+3, 1, entry+114, 4)]):
                with self.assertRaises(ValueError):
                    qc.gf1_getds(code, [records], 0, layout, {}, {}, binding)
            for i in range(8):
                code[target+i] ^= 1
                with self.assertRaises(ValueError):
                    qc.gf1_getds(code, [[correct]], 0, layout, {}, {}, binding)
                code[target+i] ^= 1
        with patch.object(qc, "complete_placement", return_value=entry + 1), self.assertRaises(ValueError):
            qc.gf1_getds(code, [[correct]], 0, layout, {}, {}, binding)

    def test_vector_pair_requires_code_fixups_with_cs(self):
        # Place the first offset across two pages to exercise both projections.
        start = 4094 - 9
        base = start - 13872
        blob = bytearray(8192)
        code = omf.GF1_MODULES[omf.GF1_VECTORS][0]
        blob[start:start+len(code)] = code
        pages = [[], []]
        targets = [("CODE_37580", 9, base+27536), ("CODE_375FC", 25, base+27660)]
        for _, offset, target in targets:
            site = start + offset
            blob[site:site+4] = target.to_bytes(4, "little")
            for page in range(site//4096, (site+3)//4096+1):
                pages[page].append((site-page*4096, 1, target, 4))

        def check():
            placed = lambda stem, delta, size: base + delta
            self.assertEqual(list(qc.gf1_vector_fields(blob, pages, 0, placed, start)), targets)

        check()
        for page in pages:
            for i, record in enumerate(page):
                offset, obj, target, width = record
                for wrong in ((offset, 2, target, width), (offset, obj, target+1, width),
                              (offset, obj, target, 2), (offset+1, obj, target, width)):
                    page[i] = wrong
                    with self.assertRaises(ValueError):
                        check()
                page[i] = record
        for _, offset, _ in targets:
            for change in (-1, 0, 4, 5):
                blob[start+offset+change] ^= 1
                with self.assertRaises(ValueError):
                    check()
                blob[start+offset+change] ^= 1

    def test_dma_cursor_requires_the_primary_and_continuation_increment(self):
        key = qc.DOS_ORDER[0]
        # The campaign's final page increment straddles the page boundary.
        base = qc.VOICE_BASE[key]
        setup, callback, init = base + 21288, base + 21748, base + 21196
        self.assertEqual((callback + 282) % 4096, 4094)
        blob = bytearray(56*4096)
        layout = SimpleNamespace(code_pages=55, data_pages=1, final_page_size=2048, data_size=0x20000)
        pages = [[] for _ in range(56)]
        transfer = 0x12000
        depth = transfer - 40
        values = {"STATE_F5DCC": transfer, "STATE_F5DCE": transfer+2, "STATE_F5DD0": transfer+4,
                  "STATE_F5DD4": transfer+8, "STATE_F5DD8": transfer+12, "STATE_F5DDC": transfer+16}
        startup = {"CODE_35EE4": callback, "STATE_336C": qc.VOICE_INIT_DATA_ANCHORS[key][0]+200}
        for public, start in ((omf.GF1_XFER_SETUP, setup), (omf.GF1_XFER_NEXT, callback)):
            code, bindings, _ = omf.GF1_MODULES[public]
            blob[start:start+len(code)] = code
            for b in bindings:
                if b.define not in values:
                    continue
                at = start + b.offset
                value = values[b.define]
                blob[at:at+4] = value.to_bytes(4, "little")
                for page in range(at//4096, (at+3)//4096+1):
                    pages[page].append((at-page*4096, 2, value, 4))
        blob[init+60:init+65] = b"\xb8" + callback.to_bytes(4, "little")
        pages[init//4096].append((init%4096 + 61, 1, callback, 4))

        def check():
            result = []
            qc.gf1_transfer_fields(blob, pages, layout, 0, key, {}, lambda stem, delta, size: base + delta,
                                   set(values), lambda *args: result.append(args))
            self.assertCountEqual(result, [(name, pos, 4) for name, pos in values.items()])

        with patch.object(qc, "voice_critical_context", return_value=({"VOICE_CRITICAL_DEPTH": depth}, {})), \
                patch.object(qc, "voice_startup_targets", return_value=startup):
            check()
            for page, site in ((53, 4094), (54, -2), (init//4096, init%4096 + 61)):
                record, = [r for r in pages[page] if r[0] == site]
                pages[page].remove(record)
                with self.assertRaises(ValueError):
                    check()
                pages[page].extend([record, record])
                with self.assertRaises(ValueError):
                    check()
                pages[page].pop()
            blob[callback+282] ^= 2
            with self.assertRaises(ValueError):
                check()

    def test_patch_read_requires_all_three_loader_calls_and_the_dos_service(self):
        blob = bytearray(26000)
        for site in (228, 372, 760):
            at = 2040 + site
            blob[at:at+5] = b"\xe8" + (25456-at-5).to_bytes(4, "little")

        def check(shift=""):
            result = []
            qc.gf1_patch_read_fields(blob, [], 0, qc.DOS_ORDER[0],
                                     lambda name, delta, size: delta + 4 * (name == shift),
                                     lambda *args: result.append(args))
            self.assertEqual(result, [("PATCH_FILE_ERROR", 70000, 4)])

        anchors = dict(dos_close_open_helpers=42056, validate_patch_file=1808, error=70000)
        with patch.object(qc, "patch_io_targets", return_value=anchors):
            check()
            for name in ("dos_buffer_read_write", "patch_file_read", "validate_patch_file", "load_patch_file"):
                with self.assertRaises(ValueError):
                    check(name)
            for site in (228, 372, 760):
                blob[2040 + site] = 0xe9
                with self.assertRaises(ValueError):
                    check()
                blob[2040 + site] = 0xe8

    def test_memory_callers_and_end_bound_both_queries(self):
        blob = bytearray(31000)
        base = 24000
        for caller, site, target in ((2040, 660, 288), (-23760, 967, 288), (3172, 46, 596),
                                     (-14448, 1910, 824), (-14448, 2119, 824)):
            at = base + caller + site
            blob[at:at+5] = b"\xe8" + (base + target - at - 5).to_bytes(4, "little", signed=True)

        def check(displaced=""):
            def placed(name, delta, size):
                return base + delta + (4 if displaced == name else 0)

            qc.gf1_memory_entries(blob, [], None, 0, {}, {}, placed)

        with patch.object(qc, "startup_callback") as startup:
            check()
            self.assertEqual(startup.call_args.args[-3:], (11, 0, base + 116))
            for name in ("voice_operation_30d8c", "runtime_callback_thunks", "audio_backend_dispatch_2ad20",
                         "load_patch_file", "music_operation_31654", "audio_backend_query_2d180"):
                with self.assertRaises(ValueError):
                    check(name)
            blob[base - 14448 + 2119 + 1] ^= 4
            with self.assertRaises(ValueError):
                check()

    def test_memory_flag_and_mask_require_distinct_widths_and_consistent_readers(self):
        key = qc.DOS_ORDER[0]
        flag, mask = qc.VOICE_INIT_DATA_ANCHORS[key][0] + 208, 0x9000
        layout = SimpleNamespace(code_pages=1, data_pages=4, final_page_size=3100, data_size=0xa000)
        blob = bytearray(5 * 4096)
        pages = [[] for _ in range(5)]
        for site, op in ((129, b"\xc6\x05"), (141, b"\x66\x89\x15"), (339, b"\x66\x8b\x15"),
                         (858, b"\x66\x8b\x15"), (958, b"\x66\x8b\x15")):
            value, width = (flag, 2) if site == 129 else (mask, 4)
            blob[site-len(op):site+4] = op + value.to_bytes(4, "little")
            pages[0].append((site, 2, value, width))

        def check():
            fields = []
            qc.gf1_memory_fields(blob, pages, layout, 0, key, {}, lambda name, delta, size: delta,
                                 {"STATE_3374", "STATE_F558C"}, lambda *args: fields.append(args))
            self.assertEqual(fields, [("STATE_3374", flag, 2), ("STATE_F558C", mask, 4)])

        with patch.object(qc, "voice_critical_context", return_value=({"VOICE_CRITICAL_DEPTH": mask + 2072}, {})):
            check()
            for i, record in enumerate(pages[0]):
                site, obj, value, width = record
                for bad in ((site, obj, value, 6-width), (site, obj, value+2, width), (site, 1, value, width)):
                    pages[0][i] = bad
                    with self.assertRaises(ValueError):
                        check()
                pages[0][i] = record
            blob[4096 + flag] = 1
            with self.assertRaises(ValueError):
                check()

    def test_dma_public_positions_are_checked_even_when_the_calls_agree(self):
        # Retarget both calls along with the programmed transfer entry.
        for shift in (0, 4):
            blob = bytearray(27000)

            def placed(stem, delta, size):
                return delta + (shift if stem == "runtime_platform_36bac" else 0)

            for site, target in ((21120 + 21, 24880), (21156 + 24, 24880),
                                 (21748 + 161, 25020 + shift), (21748 + 209, 25020 + shift),
                                 (22196 + 50, 25312)):
                blob[site:site+5] = b"\xe8" + (target - site - 5).to_bytes(4, "little", signed=True)
            if shift:
                with self.assertRaisesRegex(ValueError, "Displaced GF1 DMA public"):
                    qc.gf1_dma_entries(blob, [], 0, placed)
            else:
                qc.gf1_dma_entries(blob, [], 0, placed)

    def test_dma_page_byte_range_covers_the_full_selector(self):
        layout = SimpleNamespace(code_pages=1, data_pages=6, final_page_size=4096, data_size=6 * 4096)
        for key in qc.DOS_ORDER:
            base = qc.VOICE_INIT_DATA_ANCHORS[key][0]
            start = base + (300 if key[1] == "LAART000.DAT" else 288)
            offset = start + 4096
            blob = bytearray(offset + 512)
            blob[offset:offset+16] = bytes.fromhex("87008300810082008f008b0089008a00")
            pages = [[] for _ in range(7)]
            self.assertEqual(qc.gf1_dma_page_bytes(blob, pages, layout, 0, key), start)
            with self.assertRaises(ValueError):
                qc.gf1_dma_page_bytes(blob[:-1], pages, layout, 0, key)
            page, site = divmod(offset + 510, 4096)
            pages[page].append((site, 2, start, 2))
            with self.assertRaises(ValueError):
                qc.gf1_dma_page_bytes(blob, pages, layout, 0, key)
            pages[page].clear()
            blob[offset + 14] ^= 1
            with self.assertRaises(ValueError):
                qc.gf1_dma_page_bytes(blob, pages, layout, 0, key)

    def test_timer_callback_requires_the_missing_high_zero_and_full_code_relocation(self):
        layout = SimpleNamespace(data_pages=1, code_pages=1, final_page_size=95,
                                 data_size=120, code_size=3072)
        image = {"pieces": [dict(assembly=0, start=0, offset=4096, size=95)]}
        manifest = {"assemblies": [dict(source="src/game/callback_records.asm", size=96)]}
        blob = bytes(4096 + 92) + b"\x10\x03\0"
        pages = [[], [(92, 1, 0x310, 4)]]
        qc.startup_callback(blob, pages, layout, 0, image, manifest, 15, 0, 0x310)
        for bad in (blob[:-1], blob[:-1] + b"\1", blob[:-4] + b"\1" + blob[-3:]):
            with self.assertRaises(ValueError):
                qc.startup_callback(bad, pages, layout, 0, image, manifest, 15, 0, 0x310)
        for wrong in ([], [(92, 1, 0x310, 2)], [(92, 2, 0x310, 4)]):
            with self.assertRaises(ValueError):
                qc.startup_callback(blob, [[], wrong], layout, 0, image, manifest, 15, 0, 0x310)
        layout.data_size = 95
        with self.assertRaises(ValueError):
            qc.startup_callback(blob, pages, layout, 0, image, manifest, 15, 0, 0x310)

    def test_refill_registration_distinguishes_code_and_dma_index(self):
        handler, voice, install, data_at = 0x30534, 0xf557c, 0x355dc, 16
        for start in (4093, 4086):
            init = start - 165
            image = bytearray(4352)
            head = b"\xb8" + handler.to_bytes(4, "little") + b"\x66\x89\x1d" + voice.to_bytes(4, "little")
            call = b"\xe8" + (install - start - 17).to_bytes(4, "little")
            image[data_at + start:data_at + start + 17] = head + call
            pages = [[], []]
            for site, obj, target in ((start + 1, 1, handler), (start + 8, 2, voice)):
                for page in range(site // 4096, (site + 3) // 4096 + 1):
                    pages[page].append((site - page * 4096, obj, target, 4))

            def check(blob, records):
                qc.gf1_refill_registration(blob, records, data_at, init, handler, voice, install)

            check(image, pages)
            for page, records in enumerate(pages):
                for i, (off, obj, addr, width) in enumerate(records):
                    for wrong in (None, (off, 3 - obj, addr, 4), (off, obj, addr, 2), (off, obj, addr + 2, 4)):
                        bad = deepcopy(pages)
                        bad[page][i:i+1] = [wrong] if wrong else []
                        with self.assertRaises(ValueError):
                            check(image, bad)
            for off in range(17):
                bad = image.copy()
                bad[data_at + start + off] ^= 1
                with self.assertRaises(ValueError):
                    check(bad, pages)

    def test_pitch_endpoint_is_the_midi_nesting_counter(self):
        data_at, handler, scale = 37, 4010, 0x34e8
        template, bindings, _ = omf.GF1_MODULES[omf.GF1_MIDI_SERVICE]
        image = bytearray(data_at + handler) + template
        pages = [[], []]
        sites = [handler + b.offset for b in bindings if b.define == "STATE_36E8"]
        self.assertEqual(len(sites), 5)
        for site in sites:
            image[data_at+site:data_at+site+4] = (scale + 512).to_bytes(4, "little")
            pages[site // 4096].append((site % 4096, 2, scale + 512, 2))
        qc.gf1_pitch_depth(image, pages, data_at, handler, scale)
        for site in sites:
            bad = image.copy()
            bad[data_at+site-1] ^= 1
            with self.assertRaises(ValueError):
                qc.gf1_pitch_depth(bad, pages, data_at, handler, scale)
            changed = deepcopy(pages)
            page = changed[site // 4096]
            i = page.index((site % 4096, 2, scale + 512, 2))
            page[i] = (site % 4096, 2, scale + 508, 2)
            with self.assertRaises(ValueError):
                qc.gf1_pitch_depth(image, changed, data_at, handler, scale)

    def test_playback_allocator_checks_the_paired_channels_and_all_exits(self):
        public = omf.GF1_PLAY
        pin, bindings, tail = omf.GF1_MODULES[public]
        self.assertEqual((pin.size, tail), (465, None))
        self.assertEqual(qc.GF1_LAYOUT["voice_operation_307fc"],
                         (-500, 465, ("audio_backend_dispatch_2ad20", -23760, 1198, 695)))
        self.assertEqual([(b.offset, b.symbol) for b in bindings if b.kind == "abs32"], [
            (38, "lot7p_stop_voice_"), (84, "_lot7p_voice_records"), (94, "lot7p_stop_voice_")])
        entry = build_c.gf1_entry(public)
        self.assertEqual(entry["inline_ranges"], [[18, 3], [64, 2], [133, 2], [452, 2]])
        self.assertEqual(build_c.c_byte_kinds(entry).count(1), 456)
        code = level_fixture(public)
        with self.assertRaises(ValueError):
            omf.gf1_record_shape(public, code)
        synthetic = omf.CodeDigest(len(code), sha256(code).hexdigest())
        with patch.dict(omf.GF1_MODULES, {public: (synthetic, bindings, tail)}):
            shape = omf.gf1_record_shape(public, code)
            self.assertEqual([len(body) - 5 for tag, body in shape if tag == 0xa1], [172, 173, 120])
            obj = module(shape)
            self.assertEqual(omf.extract_gf1(obj, public, bindings).data, code)
            for site in (38, 46, 60, 84, 94, 102, 124, 129, 397, 426, 443, 448):
                entry = build_c.gf1_entry(public)
                operand, = [b for b in entry["mixed32"] if b["offset"] == site]
                operand["symbol"] = "lot7p_other_channel_"
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(obj, entry)

    def test_both_stop_callbacks_need_code_fixups_even_across_a_page(self):
        allocator, stop = 4056, 0x2fd88
        data_at = 16
        image = bytearray(4400)
        for site in (allocator + 38, allocator + 94):
            image[data_at + site - 1:data_at + site + 4] = b"\xba" + stop.to_bytes(4, "little")
        pages = [[(4094, 1, stop, 4)], [(-2, 1, stop, 4), (54, 1, stop, 4)]]
        qc.gf1_stop_pointers(image, pages, data_at, allocator, stop)
        for p, i in ((0, 0), (1, 0), (1, 1)):
            off = pages[p][i][0]
            for wrong in ((off, 2, stop, 4), (off, 1, stop, 2), (off, 1, stop + 1, 4), None):
                bad = deepcopy(pages)
                bad[p][i:i+1] = [wrong] if wrong else []
                with self.assertRaises(ValueError):
                    qc.gf1_stop_pointers(image, bad, data_at, allocator, stop)
        for off in (37, 38, 93, 94):
            bad = image.copy()
            bad[data_at + allocator + off] ^= 1
            with self.assertRaises(ValueError):
                qc.gf1_stop_pointers(bad, pages, data_at, allocator, stop)

    def test_external_ordinals_cross_code_records(self):
        for public, chunks, target, sites in (
                (omf.GF1_APPLY_VOLUME, [0, 140, 314], "lot7p_voice_io_delay_", [83, 439]),
                (omf.GF1_REFILL, [0, 172], "lot7p_request_voice_data_", [41, 125, 195]),
                (omf.GF1_REQUEST, [0, 172], "lot7p_transfer_voice_buffer_", [69, 175]),
                (omf.GF1_STOP, [0, 172], "lot7p_release_voice_", [159, 176]),
                (omf.GF1_CONTROL, [0, 173, 345], "lot7p_voice_io_delay_", [84, 167, 252, 310]),
                (omf.GF1_FREQUENCY, [0, 141], "lot7p_write_port_word_", [142, 200])):
            shape = omf.gf1_record_shape(public)
            self.assertEqual([int.from_bytes(d[1:5], "little") for t, d in shape if t == 0xa1], chunks)
            entry = build_c.gf1_entry(public)
            fragment = build_c.extract_compiled(module(shape), entry)
            self.assertEqual([b.offset for b in fragment.bindings if b.symbol == target], sites)
            for site in sites:
                self.assertEqual(fragment.data[site-1:site+4], b"\xe8" + bytes(4))
            i = max(i for i, (tag, _) in enumerate(shape) if tag == 0x9d)
            changed = bytearray(shape[i][1])
            changed[4] = 1
            self.assertNotEqual(changed, shape[i][1])
            shape[i] = 0x9d, bytes(changed)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(shape), entry)

    def test_control_and_rate_do_not_admit_redirected_voice_fields(self):
        for public, first, second in (
                (omf.GF1_FREQUENCY, 58, 68), (omf.GF1_CONTROL, 203, 224),
                (omf.GF1_START, 71, 90), (omf.GF1_APPLY_VOLUME, 73, 131),
                (omf.GF1_UNLOAD_PATCH, 47, 89),
                (omf.GF1_RESET_BUFFERS, 117, 158), (omf.GF1_REFILL, 27, 81),
                (omf.GF1_QUEUE, 25, 76), (omf.GF1_REQUEST, 160, 175),
                (omf.GF1_STOP, 18, 53), (omf.GF1_RESUME, 17, 108)):
            entry = build_c.gf1_entry(public)
            by_site = {b["offset"]: b for b in entry["mixed32"]}
            a, b = by_site[first], by_site[second]
            for field in ("symbol", "define", "target_source"):
                a[field], b[field] = b[field], a[field]
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(omf.gf1_record_shape(public)), entry)

    def test_card_detection_checks_both_native_port_pairs(self):
        profile = build_native.UNITS["w105-gf1"][0]
        self.assertEqual(tuple(profile.split()), build_c.PROFILE_FLAGS["watcom-10.5-gf1"])
        table = {"outbyte": {"lot7p_write_port_byte_": 2304},
                 "inbyte": {"lot7p_read_port_byte_": 2288, "lot7p_port_read_end_": 2296}}
        fragment = omf.Rel32Fragment(*omf.GF1_MODULES[omf.GF1_DETECT][:2])
        calls = native.gf1_port_transfers(fragment, 4096, table)
        code = fragment.bind({"WRITE_PORT_BYTE": 2304 - 4096, "READ_PORT_BYTE": 2288 - 4096})
        self.assertTrue(native.LinkedSpan(4096, code, calls).agrees(fragment))
        for offset in (30, 43, 62, 69):
            changed = bytearray(code)
            changed[offset] ^= 16
            self.assertFalse(native.LinkedSpan(4096, bytes(changed), calls).agrees(fragment))
        for name in ("inbyte", "outbyte"):
            with self.assertRaises(ValueError):
                native.gf1_port_transfers(fragment, 4096, dict(table, **{name: {}}))
        invalid = deepcopy(table)
        invalid["inbyte"]["lot7p_port_read_end_"] += 1
        with self.assertRaises(ValueError):
            native.gf1_port_transfers(fragment, 4096, invalid)


if __name__ == "__main__":
    unittest.main()
