"""GF1 banked addresses, packed voices and port calls from Watcom 10.5."""

from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import build_native
import omf_leaf as omf
import qualify_c as qc
import verify_native as native
from test_c_note_field import module


class GravisModules(unittest.TestCase):
    def test_card_driver_omf_symbols_and_companions(self):
        self.assertEqual(qc.GF1_LAYOUT.keys(), omf.GF1_PUBLICS.keys())
        for stem, public in omf.GF1_PUBLICS.items():
            with self.subTest(public=public):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                shape = omf.gf1_record_shape(public)
                fragment = build_c.extract_compiled(module(shape), entry)
                code, bindings, tail = omf.GF1_MODULES[public]
                self.assertEqual(omf.template_bytes(fragment), code)
                self.assertEqual(getattr(fragment, "bindings", ()), bindings)
                self.assertEqual(len(fragment), qc.GF1_LAYOUT[stem][1])
                self.assertEqual(entry["profile"], "watcom-10.5-gf1")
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

    def test_irq_exclusion_and_only_the_placed_bytes_count(self):
        for public, (code, _, _) in omf.GF1_MODULES.items():
            entry = build_c.gf1_entry(public)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            headers = [h for _, _, h in build_c.header_inputs(entry)]
            build_c.validate_inline_assembly(entry, source, headers)
            inline = "voiceirq.h" in omf.GF1_HEADERS.get(public, ()) and public != omf.GF1_TIMER_INIT
            instructions = [b"\x66\x9c\xfa", b"\x66\x9d"] if inline else []
            if public in (omf.GF1_TIMER_ON1, omf.GF1_TIMER_ON2):
                instructions.append(b"\x66\x9d")
            if public == omf.GF1_STOP:
                instructions[1:1] = [b"\x1e", b"\x1f"]
                self.assertEqual(code[144:150], b"\xff\x96\xd9\0\0\0")
                for inst in (b"push ds", b"pop ds"):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(inst, b"nop"), headers)
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code) - sum(map(len, instructions)))
            if inline:
                self.assertEqual([code[i:i+n] for i, n in entry["inline_ranges"]], instructions)
                for inst in (b"pushf", b"cli", b"popf"):
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source, [h.replace(inst, b"nop") for h in headers])
                bad = deepcopy(entry)
                bad["inline_ranges"][1][0] -= 1
                with self.assertRaises(ValueError):
                    build_c.c_byte_kinds(bad)

    def test_voice_record_and_port_offsets_in_every_original_layout(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for key in qc.DOS_ORDER:
            image, = [im for im in manifest["images"] if (im["version"], im["program"]) == key]
            base = qc.VOICE_BASE[key]
            data = qc.VOICE_INIT_DATA_ANCHORS[key][0]
            row = next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == "voice_support_35bfb")
            depth = next(e["values"]["VOICE_CRITICAL_DEPTH"] for e in row["editions"]
                         if (e["version"], e["name"]) == key)
            for stem, sites in (("voice_operation_2f990", {23: data + 64, 44: data + 66, 59: data + 70}),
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

    def test_timer_module_checks_all_five_publics_before_accepting_one(self):
        shape = omf.gf1_record_shape(omf.GF1_TIMER_INIT)
        obj = module(shape)
        self.assertEqual([int.from_bytes(d[1:5], "little") for t, d in shape if t == 0xa1],
                         [0, 101, 274, 447, 624])
        self.assertEqual(list(omf.GF1_TIMERS.values()), [0, 36, 232, 428, 536])
        code = b"".join(data[5:] for tag, data in shape if tag == 0xa1)
        self.assertEqual(len(code), 642)
        for public, pos in omf.GF1_TIMERS.items():
            entry = build_c.gf1_entry(public)
            result = build_c.extract_compiled(obj, entry)
            self.assertEqual(code[pos:pos+len(result)], result.data)
            self.assertEqual(build_c.c_byte_kinds(entry).count(3), {0: 0, 36: 7, 232: 7}.get(pos, 5))
            for wrong in omf.GF1_TIMERS.keys() - {public}:
                changed = deepcopy(entry)
                changed["symbol"] = wrong
                with self.assertRaises(ValueError):
                    build_c.c_byte_kinds(changed)
        # A byte in timer 2 must invalidate the initializer too.
        i = max(i for i, (t, _) in enumerate(shape) if t == 0xa1)
        body = shape[i][1]
        shape[i] = 0xa1, body[:-1] + bytes([body[-1] ^ 1])
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(shape), build_c.gf1_entry(omf.GF1_TIMER_INIT))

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
