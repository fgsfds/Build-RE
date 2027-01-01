"""DOS and command-line objects, patched console placements and shared WASM code."""

from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
import verify_native as native
from test_c_note_field import module
from verify import ENGINE_HELPER_LAYOUTS


class DosServiceTests(unittest.TestCase):
    def test_timer_callback_loop_and_animation_caller(self):
        layout = SimpleNamespace(code_size=4096, code_pages=1, data_pages=1,
                                 final_page_size=95, data_size=4096)
        manifest = {"assemblies": [{"source": "src/game/callback_records.asm", "size": 96}]}
        image = {"pieces": [{"assembly": 0, "size": 95, "offset": 4096, "start": 0}]}
        for key in qc.DOS_ORDER:
            update = key[0].startswith("patched")
            call = 1000 + (214 if update else 201)
            blob = bytearray(4096 + 95)
            blob[4096+13] = 32
            blob[4096+14:4096+18] = (100).to_bytes(4, "little")
            blob[call:call+5] = b"\xe8" + (400 - call - 5).to_bytes(4, "little", signed=True)
            blob[400:405] = b"\xe9" + (150 - 405).to_bytes(4, "little", signed=True)
            blob[139:145] = b"\x89\x35" + (204).to_bytes(4, "little")
            blob[158:165] = b"\x0f\xaf\x05" + (204).to_bytes(4, "little")
            blob[625:630] = b"\xa1" + (208).to_bytes(4, "little")
            pages = [[(141, 2, 204, 4), (161, 2, 204, 4), (626, 2, 208, 4)], [(14, 1, 100, 4)]]
            positions = {"calibrate_delay": 100, "delay_milliseconds": 150,
                         "delay_milliseconds_thunk": 400, "pitch_scale": 600,
                         "play_fli_update" if update else "play_fli": 1000}

            def place(image, manifest, source, size):
                return positions[Path(source).stem]

            def resolve():
                return qc.delay_counter(blob, pages, 0, layout, image, manifest, key)

            with patch.object(qc, "complete_placement", side_effect=place), \
                    patch.object(qc, "runtime_stream_global_targets", return_value={"STREAM_LIST": (200, 4)}):
                self.assertEqual(resolve(), 204)
                for where in (4096+13, 4096+14, call+1, 400, 141, 161, 626):
                    blob[where] ^= 1
                    with self.assertRaises(ValueError):
                        resolve()
                    blob[where] ^= 1
                pages[0][1] = (161, 2, 204, 2)
                with self.assertRaises(ValueError):
                    resolve()

    def test_open_forwards_mode_to_adjacent_shared_entry(self):
        source = "src/game/open_handle.asm"
        entry = build_c.REPLACEMENTS[source]
        self.assertEqual(entry["size"], 31)
        code, operands = omf.SUPPORT_UNITS["open_handle"]
        self.assertEqual(operands, (omf.Rel32Binding(22, "lot7p_open_shared_handle_", "OPEN_SHARED_HANDLE",
                                                    "src/game/open_shared_handle.asm"),))
        body = omf.Rel32Fragment(code, operands).bind({"OPEN_SHARED_HANDLE": 31})
        self.assertEqual(body[9:15], bytes.fromhex("8b40fc 50 6a00"))
        self.assertEqual(body[21:], bytes.fromhex("e805000000 83c410 5dc3"))
        callers = [(name, pos, owner, length, offset) for name, edges in qc.ENGINE_TRANSFERS.items()
                   for pos, _, sym, _, owner, length, offset in edges if sym == "open_handle"]
        self.assertEqual(len(callers), 8)
        for name, pos, owner, length, offset in callers:
            self.assertEqual((owner, length, offset), ("open_handle", 31, 0))
            fields = omf.ENGINE_MODULES[name][1]
            match, = (f for f in fields if f.offset == pos)
            self.assertEqual((match.target_source, match.symbol), (source, "lot7p_open_handle_"))

    def test_relocation_cache_keys_the_image_contents_and_freezes_records(self):
        mutable = bytearray(b"fixture-1")
        records = [[(1, 2, 40, 2)]]
        with patch.object(qc, "parse_le", return_value=("layout", records, 12)) as parser:
            try:
                first = qc.parse(mutable)
                records[0].clear()
                self.assertIs(qc.parse(bytes(mutable)), first)
                self.assertEqual(first[1], (((1, 2, 40, 2),),))
                mutable[-1] += 1
                self.assertNotEqual(qc.parse(mutable), first)
                self.assertEqual(parser.call_count, 2)
            finally:
                qc._decoded_image.cache_clear()

    def test_qualification_inputs_expire_on_success_and_failure(self):
        def inspect(reference, attempt):
            first = qc.game_manifest()
            self.assertIs(first, qc.game_manifest())
            image = qc.reference_bytes(reference, "edition", "game")
            self.assertIs(image, qc.reference_bytes(reference, "edition", "game"))
            self.assertEqual((first["pass"], image), (attempt, bytes([attempt])))
            if attempt == 2:
                raise ValueError("fail this run")
            return image

        with patch.object(Path, "read_text", side_effect=['{"pass":1}', '{"pass":2}', '{"pass":3}']) as text, \
                patch.object(Path, "read_bytes", side_effect=[bytes([i]) for i in (1, 2, 3)]) as data, \
                patch.object(qc, "_qualify", side_effect=inspect):
            self.assertEqual(qc.qualify("ref", 1), bytes([1]))
            with self.assertRaisesRegex(ValueError, "fail this run"):
                qc.qualify("ref", 2)
            self.assertEqual(qc.qualify("ref", 3), bytes([3]))
            self.assertEqual((text.call_count, data.call_count), (3, 3))
            self.assertIsNone(qc._inputs.get())

    def test_page_filter_preserves_both_projections_and_malformed_writes(self):
        field = (2, 80, 2)
        primary, continuation = (4095, *field), (-1, *field)

        def decode(pages):
            with patch.object(qc, "parse_le", return_value=("layout", pages, 0)):
                qc._decoded_image.cache_clear()
                return qc.parse(b"crossing")[1]

        self.addCleanup(qc._decoded_image.cache_clear)
        both = decode([[primary], [continuation], [], []])
        self.assertEqual(qc.require_canonical_page_fixups(both, 4095, 4, {0: field}), 2)
        self.assertEqual([i for i, _ in qc.intersecting_pages(both, 4095, 4)], [0, 1])
        for records in ([[primary], []], [[], [continuation]], [[], [], [(-4097, *field)]],
                        [[primary], [continuation, continuation]]):
            pages = decode(records)
            for site in (4095, 4098):
                with self.assertRaises(ValueError):
                    qc.require_no_intersecting_fixups(pages, site, 1)
            with self.assertRaises(ValueError):
                qc.require_canonical_page_fixups(pages, 4095, 4, {0: field})
            qc.require_no_intersecting_fixups(pages, 4099, 1)

    def test_compact_object_and_instruction_identity(self):
        for public, stem in omf.DOS_PUBLICS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                shape = omf.dos_service_records(public)
                raw = module(shape)
                fragment = build_c.extract_compiled(raw, entry)
                code, bindings, _ = omf.DOS_SERVICES[stem]
                self.assertEqual(omf.template_bytes(fragment), code)
                for i, (tag, body) in enumerate(shape):
                    if tag in (0x99, 0x8c, 0x91, 0xa1, 0x9d):
                        changed = body[:-1] + bytes([body[-1] ^ 1])
                        with self.assertRaises(ValueError):
                            build_c.extract_compiled(module([*shape[:i], (tag, changed), *shape[i+1:]]), entry)
                for i, b in enumerate(bindings):
                    key = ("mixed32" if isinstance(b, omf.Mixed32Binding) else
                           "abs32" if isinstance(b, omf.Abs32Binding) else "rel32")
                    for field, value in (("offset", 1.5), ("target_source", "other.asm"),
                                         ("symbol", "other_"), ("define", "DIFFERENT_TARGET")):
                        bad = deepcopy(entry)
                        bad[key][i][field] = value
                        with self.assertRaises(ValueError):
                            build_c.extract_compiled(raw, bad)
                        if entry.get("inline_ranges"):
                            with self.assertRaises(ValueError):
                                build_c.inline_assembly_ranges(bad)

    def test_inline_instructions_have_exact_boundaries(self):
        hardware = {
            "open_shared_handle": ("b43dcd21d1d0d1c8 31c0b443cd21720ff6c302740af6c1017405b000b406f9d1d0d1c8 "
                                   "b43ecd21d1d0d1c8 b43ecd21d1d0d1c8 b440cd21d1d0d1c8 b43ecd21d1d0d1c8 b43ccd21d1d0d1c8 "
                                   "b43ecd21d1d0d1c8 b43dcd21d1d0d1c8"),
            "set_handle_raw_mode": "b000b444cd21d1d2d1ca 30f6b001b444cd21d1d2d1ca",
            "read_handle": "b43fcd21d1d0d1c8 b43fcd21d1d0d1c8",
            "save_segment_registers": "8cc8 8cd8 8cc0 8cd0 8ce0 8ce8",
            "is_terminal": "b000b444cd21d1d2d1ca",
            "read_console_input": "b401cd21",
            "read_console_byte": "b408cd21",
            "console_input_available": "b40bcd21",
            "get_interrupt_vector": "06cd218cc207",
            "seek_handle": "88c8b4428bcac1e910cd2166d1d266d1cac1e210668bd0",
            "tell_handle": "b4428bcac1e910cd2166d1d266d1cac1e210668bd0",
            "read_stream_handle": "b43fcd21d1d0d1c8",
            "delete_file": "b441cd21d1d0d1c8",
            "close_handle": "b43ecd21d1d0d1c8",
            "set_handle_flags": "",
            "raw_write_handle": "b4428bcac1e910cd2166d1d266d1cac1e210668bd0 b440cd21d1d0d1c8",
            "write_handle": ("b4428bcac1e910cd2166d1d266d1cac1e210668bd0 b440cd21d1d0d1c8 "
                             "29c489e0 b440cd21d1d0d1c8 b440cd21d1d0d1c8 b440cd21d1d0d1c8"),
            "parse_command_arguments": "",
            "build_command_arguments": "",
            "has_command_line_option": "",
            "command_line_option_value": "",
        }
        for stem, expected in hardware.items():
            entry = build_c.dos_entry(stem)
            code = omf.DOS_SERVICES[stem][0]
            data = (build_c.ROOT / entry["source"]).read_bytes()
            headers = [(build_c.ROOT / f).read_bytes() for f in entry.get("headers", [])]
            build_c.validate_inline_assembly(entry, data, headers)
            ranges = build_c.inline_assembly_ranges(entry)
            self.assertEqual([code[i:i+n].hex() for i, n in ranges], expected.split())
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code) - len(bytes.fromhex(expected)))
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(entry, inline_ranges=[[1, 1]]))
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, data + b'\n#pragma aux extra = "nop"\n', headers)

    def test_dos_record_boundaries_and_external_ordinals(self):
        for stem, sizes, last in (
                ("open_shared_handle", [173, 172, 139], bytes.fromhex("a41d5605a4285601e46f5606a47e5607")),
                ("read_handle", [171, 37], bytes.fromhex("a40f5601a41d5602a4375602a4695603")),
                ("parse_command_arguments", [173, 45], None),
                ("build_command_arguments", [171, 12], b"\xe4\x01\x56\x08"),
                ("write_handle", [174, 172, 121], b"\xa4\x60\x56\x02")):
            with self.subTest(stem=stem):
                entry = build_c.dos_entry(stem)
                parts = omf.dos_service_records(entry["symbol"])
                loads = [(i, data) for i, (t, data) in enumerate(parts) if t == 0xa1]
                self.assertEqual([len(d) - 6 for _, d in loads], sizes)
                i, data = loads[1]
                self.assertEqual(int.from_bytes(data[2:6], "little"), sizes[0])
                # Even a valid OMF checksum must not hide a shifted second chunk.
                damaged = parts.copy()
                damaged[i] = (0xa1, data[:2] + bytes(4) + data[6:])
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(damaged), entry)
                if last:
                    self.assertEqual([d for t, d in parts if t == 0x9d][-1], last)
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(parts[:i] + parts[i+1:]), entry)

    def test_open_uses_mask_before_handle_count_and_stream_mode(self):
        image = dict(version="retail-1.00", program="LAART000.DAT")
        layout = SimpleNamespace(code_pages=1)
        blob = bytearray(8192)
        def resolve(pages):
            return qc.open_handle_targets(image, {}, layout, pages, 0, blob)

        with patch.object(qc, "runtime_handle_targets", return_value={"HANDLE_TABLE_COUNT": (28, 2)}), \
             patch.object(qc, "runtime_stream_global_targets", return_value={"DEFAULT_STREAM_TRANSLATION": (37, 2)}), \
             patch.object(qc, "complete_placement", return_value=4096) as locate:
            self.assertEqual(resolve([[], []]), {"FILE_CREATE_MASK": 24, "DEFAULT_FILE_MODE": 37})
            locate.assert_called_once_with(image, {}, "src/game/runtime_file_and_opl_data.asm", 2372)
            with self.assertRaises(ValueError):
                resolve([[], [(21, 2, 0, 2)]])
            blob[4096+24] = 1
            with self.assertRaises(ValueError):
                resolve([[], []])
            blob[4096+24] = 0
            locate.return_value += 4
            with self.assertRaises(ValueError):
                resolve([[], []])

    def test_command_line_widths_and_shared_profile(self):
        row = next(r for r in ENGINE_HELPER_LAYOUTS if r["source"] == "build_command_arguments")
        qc.require_dos_editions(row)
        for i in range(len(row["fields"])):
            changed = deepcopy(row)
            changed["fields"][i]["width"] ^= 6
            with self.assertRaises(ValueError):
                qc.require_dos_editions(changed)
        for stem in ("has_command_line_option", "command_line_option_value"):
            entry = build_c.dos_entry(stem)
            self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], ("-4r", "-mf", "-s", "-ot", "-or", "-ol"))
            for attr, value in (("kind", "abs32"), ("symbol_addend", 1), ("offset", 54.0)):
                bad = deepcopy(entry)
                bad["mixed32"][2][attr] = value
                with self.assertRaises(ValueError):
                    build_c.leaf_storage(bad)

    def test_writers_require_verified_dos_header(self):
        for stem in ("write_handle", "raw_write_handle"):
            entry = build_c.dos_entry(stem)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            header = (build_c.ROOT / entry["headers"][0]).read_bytes()
            for headers in ([], [header.replace(b"40h", b"41h")], [header, header]):
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source, headers)
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(entry, headers=[]))

    def test_patched_only_console_entries_and_zero_alignment(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for row in ENGINE_HELPER_LAYOUTS:
            if row["source"] not in qc.DOS_STARTS:
                continue
            qc.require_dos_editions(row)
            with self.assertRaises(ValueError):
                qc.require_dos_editions(dict(row, editions=[row["editions"][0]]*4))
            with self.assertRaises(ValueError):
                qc.require_dos_editions(dict(row, editions=[dict(e, size=1) for e in row["editions"]]))
        for image in manifest["images"][:4]:
            def pieces(stem):
                return [(p["offset"], p["size"]) for p in image["pieces"]
                        if manifest["assemblies"][p["assembly"]]["source"] == f"src/game/{stem}.asm"]
            status = pieces("console_input_available")
            if image["version"] == "retail-1.00":
                self.assertEqual(status + pieces("read_console_byte"), [])
                continue
            (start, size), = status
            self.assertEqual(size, 23)
            self.assertEqual(pieces("delay_milliseconds_thunk"), [(start + 24, 5)])
            self.assertEqual(sorted(pieces("runtime_padding_8")), [(start + 23, 1), (start + 29, 1)])


class NativeAssemblyTests(unittest.TestCase):
    def test_all_vectors_have_exact_three_byte_slots(self):
        body = bytearray().join(b"\xcc\x90\xc3" if i == 3 else bytes([0xcd, i, 0xc3]) for i in range(256))
        native.check_interrupt_slots(body)
        for i in (0, 9, 10, 13, 766, 767):
            bad = body.copy()
            bad[i] ^= 1
            with self.assertRaises(ValueError):
                native.check_interrupt_slots(bad)
        with self.assertRaises(ValueError):
            native.check_interrupt_slots(body[:-1])

    def test_wasm_object_requires_ordered_nonrelocatable_code(self):
        code = bytes(161)
        shape = [
            (0x80, b"\trtcmp.asm"), (0x96, b"\0\4FLAT\4CODE\5_TEXT\4DATA\5_DATA"),
            (0x99, b"\x69\xa1\0\0\0\4\3\1"), (0x99, b"\xa9\0\0\0\0\6\5\1"),
            (0x9a, b"\2"), (0x90, b"\0\1\x15compare_strings_words\0\0\0"),
            (0xa0, b"\1\0\0" + code[:6]), (0xa0, b"\1\6\0" + code[6:]), (0x8a, b"\0"),
        ]
        self.assertEqual(native.wasm_code(module(shape), "rtcmp"), code)
        for i, record in ((5, (0x90, b"")), (7, (0xa0, b"\1\5\0" + code[6:])),
                          (7, (0x9d, b"\x00")), (8, (0x8a, b"\1"))):
            with self.assertRaises(ValueError):
                native.wasm_code(module([*shape[:i], record, *shape[i+1:]]), "rtcmp")


if __name__ == "__main__":
    unittest.main()
