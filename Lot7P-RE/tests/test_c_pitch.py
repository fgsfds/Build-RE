"""Verify Watcom's x87 initializer, constant segment and independent reader."""

from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


ENTRY = build_c.REPLACEMENTS["src/game/build_pitch_table.asm"]
CODE = bytes.fromhex(
    "535152565783ec0c833d00000000007564be6400000031c931ff897c240889f3"
    "6bd164db442408dc0d00000000dd0508000000e800000000dc0d10000000e800"
    "000000df3c248b04248982000000008b4424084083c2048944240839da75c483"
    "c6644183c71983f90c7cafc705000000000100000083c40c5f5e5a595bc38bc0"
    "535152565789c1833d00000000007505e80000000085c9750aa100000000e97e"
    "000000bbb004000089ca89c8c1fa1ff7fb89d385d27d068d9ab0040000be6400"
    "000089da89d8c1fa1ff7fe89c789da89d8c1fa1ff7fe89d0c1fa1fc1e2021bc2"
    "c1f80289fa89c68d04950000000029d0c1e00301d0c1e60289ca8bb486000000"
    "0029dabbb004000089d0c1fa1ff7fb85c07d08f7d888c1d3eeeb0488c1d3e689"
    "f05f5e5a595bc3"
)


class PitchInitializer(unittest.TestCase):
    def test_complete_object(self):
        records = omf.pitch_records(CODE)
        obj = module(records)
        self.assertEqual(build_c.LEGACY_PROFILES[ENTRY["profile"]], ("-5r", "-mf", "-s", "-omaxnet"))
        self.assertEqual(build_c.extract_compiled(obj, ENTRY).data, CODE[:128])
        scale = build_c.REPLACEMENTS["src/game/pitch_scale.asm"]
        self.assertEqual(build_c.extract_compiled(obj, scale).data, CODE[128:])
        self.assertEqual(build_c.inline_assembly_ranges(ENTRY), [])
        self.assertEqual(build_c.inline_assembly_ranges(scale), [[151, 2], [157, 2]])
        self.assertEqual(CODE[128+151:128+153], b"\xd3\xee")
        self.assertEqual(CODE[128+157:128+159], b"\xd3\xe6")
        with self.assertRaises(ValueError):
            build_c.inline_assembly_ranges(dict(scale, inline_ranges=[[151, 2]]))
        for i, (tag, data) in enumerate(records):
            if tag not in (0x8c, 0x99, 0x91, 0xa1, 0x9d):
                continue
            with self.subTest(record=i):
                wrong = records.copy()
                wrong[i] = (tag, data[:-1] + bytes([data[-1] ^ 1]))
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(wrong), ENTRY)
        for i in range(8):
            wrong = deepcopy(ENTRY)
            wrong["mixed32"][i]["symbol_addend"] = 4
            with self.assertRaises(ValueError):
                build_c.extract_compiled(obj, wrong)

    def test_reader_and_local_const_fixups(self):
        # Model one image using only initialized bytes and a small synthetic map.
        row = next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == "build_pitch_table")
        edition = row["editions"][0]
        start, data = 0, 8192
        ready, table, const = 10216, 996648, 4068
        layout = SimpleNamespace(code_pages=2, data_pages=3, final_page_size=4096, data_size=table+1200)
        pieces = {"build_pitch_table": 0, "pitch_scale": 128, "shared_data": data+const-2516,
                  "runtime_file_and_opl_data": data+ready-124, "floating_power": 6336,
                  "truncate_floating_integer": 5248}
        fragment = build_c.extract_compiled(module(omf.pitch_records(CODE)), ENTRY)
        math = dict(FLOATING_POWER=6336, TRUNCATE_FLOATING_INTEGER=5248, CODE_BASE=start)
        image = bytearray(data+12288)
        image[:128] = fragment.bind(dict(math, **edition["values"]))
        image[data+const:data+const+24] = omf.PITCH_CONSTANTS
        reader = 128
        image[reader+16:reader+21] = b"\xe8\x6b\xff\xff\xff"
        pages = [[] for _ in range(5)]
        for offset, opcode, value, width in [(9, b"\x83\x3d", ready, 2),
                                              (26, b"\xa1", table, 4),
                                              (125, b"\x8b\xb4\x86", table, 4)]:
            site = reader + offset
            image[site-len(opcode):site+4] = opcode + value.to_bytes(4, "little")
            pages[0].append((site, 2, value, width))

        def check(blob, lookup=False):
            with patch.object(qc, "pinned_image", return_value=({}, {})), \
                    patch.object(qc, "parse", return_value=(layout, pages, 0)), \
                    patch.object(qc, "complete_placement",
                                 side_effect=lambda im, m, s, n: pieces[Path(s).stem]):
                if lookup:
                    scale_row = next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == "pitch_scale")
                    scale = build_c.extract_compiled(module(omf.pitch_records(CODE)),
                                                     build_c.REPLACEMENTS["src/game/pitch_scale.asm"])
                    definitions = dict(BUILD_PITCH_TABLE=-128, CODE_BASE=reader)
                    result = qc.pitch_targets(scale, scale_row, scale_row["editions"][0], reader,
                                              edition["version"], edition["name"], definitions, blob)
                    self.assertEqual(definitions["PITCH_TABLE"], table)
                    self.assertEqual(definitions["PITCH_TABLE_READY"], ready)
                    return result
                definitions = math.copy()
                result = qc.pitch_targets(fragment, row, edition, start, edition["version"],
                                          edition["name"], definitions, blob)
                self.assertEqual(fragment.bind(definitions), bytes(image[:128]))
                return result

        expected, absolute, relative = check(bytes(image))
        self.assertEqual(list(expected), [10, 41, 47, 58, 75, 109])
        self.assertEqual([r["target_offset"] for r in absolute], [ready, const, const+8, const+16, table, ready])
        self.assertEqual([r["code_offset"] for r in relative], [6336, 5248])
        expected, _, relative = check(bytes(image), lookup=True)
        self.assertEqual(list(expected), [9, 26, 125])
        self.assertEqual([r["code_offset"] for r in relative], [start])
        for position in (52, 63, reader+9, reader+17, reader+26, reader+125, data+ready):
            wrong = image.copy()
            wrong[position] ^= 1
            with self.subTest(position=position), self.assertRaises(ValueError):
                check(bytes(wrong))
        wrong = image.copy()
        pos = data + const + 8
        wrong[pos:pos+16] = image[pos+8:pos+16] + image[pos:pos+8]
        with self.assertRaises(ValueError):
            check(bytes(wrong))
        pages[0].append(pages[0][-1])
        with self.assertRaises(ValueError):
            check(bytes(image))
