"""DOS 9.01 service objects, patched console placements and shared WASM code."""

from copy import deepcopy
import json
from pathlib import Path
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
                    key = "abs32" if isinstance(b, omf.Abs32Binding) else "rel32"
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
        }
        for stem, expected in hardware.items():
            entry = build_c.dos_entry(stem)
            code = omf.DOS_SERVICES[stem][0]
            data = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, data)
            ranges = build_c.inline_assembly_ranges(entry)
            self.assertEqual([code[i:i+n].hex() for i, n in ranges], expected.split())
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code) - len(bytes.fromhex(expected)))
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(entry, inline_ranges=[[1, 1]]))
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, data + b'\n#pragma aux extra = "nop"\n')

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
