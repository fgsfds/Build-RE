"""Check Watcom audio callers, switch ownership and the shared sample cache."""

from copy import deepcopy
from pathlib import Path
from struct import pack, unpack_from
from types import SimpleNamespace
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


# Unlinked output from the C files. No DOS tools or game inputs needed.
CODE = {
    "audio_library_2da30": bytes.fromhex(
        "53515283ec048904248b0d00000000bbffff00004189ca29c0eca84074054b85db77f28a042489caee83c4045a595bc35351"
        "52b8ff000000b9ffff00008b1d00000000e8000000004389da29c0eca88075144b89da29c0ec3dfe000000750631c05a595b"
        "c3434985c977deb8ffffffff5a595bc3535152b83f000000b9ffff00008b1d00000000e8000000004389da29c0eca8807514"
        "4b89da29c0ec3dfe000000750631c05a595bc3434985c977deb8feffffff5a595bc35289c2b800000000e80000000085c074"
        "0ae800000000a300000000891500000000ba04000000e80000000085c07507e8000000005ac34a85d27feb5ac38d40000c80"
        "e80000000089d0e80000000089d8e9000000008d40000c90e80000000089d0e80000000089d8eb528bc00ca0e80000000089"
        "d0e80000000089d8eb3e8bc00cb0e80000000089d0e80000000089d8eb2a8bc00cc0e80000000089d0eb1d900cd0e8000000"
        "0089d0eb11900ce0e80000000089d0e80000000089d853515283ec048904248b0d000000008b1d000000004185db760e89ca"
        "29c0eca84074054b85db77f28a04248d51ffee83c4045a595bc3"),
    "audio_backend_query": bytes.fromhex(
        "42000000550000005b00000061000000670000006d00000073000000790000007f000000850000008b000000910000009b00"
        "00004083f80c77672eff248500000000a1000000004083f80c77542eff248500000000b800000000c3b800000000c3b80000"
        "0000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b800000000c3b8ffffffff"
        "e900000000b800000000c3b800000000c390"),
    "audio_library_2b550": bytes.fromhex(
        "535183fa047605ba0400000089c331c089d14a85c9740c31c9c1e0088a0b4301c8ebed595bc38bc053515283ec0489c38b40"
        "184031d28a50ff894318f6c280742583e27f8b43188a08880c2480e17f81e1ff00000040c1e2078943188a242401caf6c480"
        "75de89d083c4045a595bc390535231d28915000000008b150000000085d274318b1d000000008b42144389421889d0891d00"
        "000000e800000000c7420c01000000c74210000000008942088b1285d275cf5a5bc3"),
    "fx_error_message": bytes.fromhex(
        "4d0000004d0000005d00000066000000c1000000ca000000da000000780000008800000098000000e8000000e8000000a8"
        "000000b10000005283c00283f8060f879e0000002eff248500000000a100000000e80000000089c289d05ac3ba00000000"
        "89d05ac3a10000000083f80677782eff24851c000000b8ffffffffe80000000089c289d05ac3b8ffffffffe80000000089"
        "c289d05ac3b8ffffffffe80000000089c289d05ac3ba0000000089d05ac3b8ffffffffe80000000089c289d05ac3ba0000"
        "000089d05ac3b8ffffffffe80000000089c289d05ac3ba0000000089d05ac3ba0000000089d05ac3"),
    "stop_music_device": bytes.fromhex(
        "56000000650000004c000000790000005b000000740000005352e8000000008b1d0000000031d285db740f740d89d8e800"
        "000000891500000000a10000000083f80577352eff248500000000e80000000089d05a5bc3e800000000e80000000089d0"
        "5a5bc3e800000000e80000000089d05a5bc3e80000000089d05a5bc38bc0"),
    "configure_music_callbacks_0": bytes.fromhex(
        "535189c3e80000000031c985c07513bb05000000b8ffffffff891d00000000595bc389d8e800000000c70200000000c742"
        "0400000000c7420c00000000c7421000000000c7421800000000894a08894a14894a1c894a20894a24894a2883fb017207"
        "762d83fb02eb2885db7524e80000000085c07415e800000000c7422400000000c7422800000000eb06894a24894a2889d0"
        "e80000000085c07410ba01000000b9ffffffff89150000000089c8595bc38d4000"),
    "load_sample_file": bytes.fromhex(
        "53515689d66800010000680202000050e80000000089c183c40cba2c00000031dbe8000000008b150000000001f289c8bb"
        "00800000e80000000089c289c8e80000000089d05e595bc3"),
}

SB = "audio_backend_query"
FX = "fx_error_message"
STOP = "stop_music_device"
FM = "configure_music_callbacks_0"
LOAD = "load_sample_file"
MIDI = "audio_library_2b550"
MPU = "audio_library_2da30"
START = {MPU: 186928, SB: 157868, FX: 146112, STOP: 149100, FM: 149436, LOAD: 139889, MIDI: 177488}
ENTRY = {MPU: 0, SB: 52, FX: 56, STOP: 24, FM: 0, LOAD: 0, MIDI: 0}


def extract(stem):
    records = omf.audio_service_records(stem, CODE[stem])
    return build_c.extract_compiled(module(records), build_c.REPLACEMENTS[f"src/game/{stem}.asm"])


def row_for(stem):
    return deepcopy(next(row for row in qc.ENGINE_HELPER_LAYOUTS if row["source"] == stem))


class AudioObjects(unittest.TestCase):
    def test_functions_tables_and_local_call(self):
        self.assertEqual(set(CODE), set(omf.AUDIO_SERVICES))
        for stem, code in CODE.items():
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            fragment = extract(stem)
            offset = ENTRY[stem]
            self.assertEqual(fragment.data, code)
            self.assertEqual(entry.get("entry_offset", 0), offset)
            ranges = [[0, offset]] if offset else []
            if stem == MPU:
                ranges = [[245, 3], [269, 3], [290, 2], [310, 2], [330, 2], [343, 1], [355, 1]]
            if stem == SB:
                ranges.append([167, 1])
            self.assertEqual(entry.get("data_ranges", []), ranges)
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code) - sum(n for _, n in ranges))
            for ed in row_for(stem)["editions"]:
                base = 0x89000
                defines = dict(ed["values"], CODE_BASE=base, AUDIO_SAMPLE_CACHE=0x93000, **ed["calls"])
                linked = fragment.bind(defines)
                for site in range(0, offset, 4):
                    self.assertEqual(unpack_from("<I", linked, site)[0], base + unpack_from("<I", code, site)[0])
                if stem == SB:
                    self.assertEqual(unpack_from("<I", linked, 62), (base,))
                    self.assertEqual(unpack_from("<I", linked, 81), (base,))
                if stem == FX:
                    self.assertEqual(unpack_from("<I", linked, 73), (base,))
                    self.assertEqual(unpack_from("<I", linked, 116), (base + 28,))
                    self.assertEqual(87 + unpack_from("<i", linked, 83)[0], 56)
                if stem == MIDI:
                    self.assertEqual(158 + unpack_from("<i", linked, 154)[0], 40)
                    self.assertEqual(fragment.exports, (("lot7p_midi_read_delta_", 40),
                                                        ("lot7p_midi_reset_tracks_", 112)))
                if stem == STOP:
                    self.assertEqual(unpack_from("<I", linked, 72), (base,))
                for op in fragment.bindings:
                    if op.kind == "rel32":
                        self.assertEqual(linked[op.offset-1], 0xe9 if stem == SB else 0xe8)
                        delta, = unpack_from("<i", linked, op.offset)
                        self.assertEqual(op.offset + 4 + delta, ed["calls"][op.define])
                    else:
                        self.assertEqual(unpack_from("<I", linked, op.offset)[0], defines[op.define])

    def test_reject_record_corruption_and_symbol_aliases(self):
        for stem, code in CODE.items():
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            records = omf.audio_service_records(stem, code)
            for i, (kind, raw) in enumerate(records):
                if kind not in (0x8c, 0x91, 0x99, 0x9d, 0xa1):
                    continue
                wrong = records.copy()
                wrong[i] = kind, raw[:-1] + bytes([raw[-1] ^ 1])
                with self.assertRaises(ValueError, msg=(stem, i)):
                    build_c.extract_compiled(module(wrong), entry)
            bad = deepcopy(entry)
            first = bad["mixed32"][0]
            first["symbol"] = next(op["symbol"] for op in bad["mixed32"] if op["symbol"] != first["symbol"])
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(records), bad)
        # Redirect the recursive REL32 to the adjacent text external.
        records = omf.audio_service_records(FX, CODE[FX])
        old = bytes.fromhex("a453160202")
        i = next(i for i, (tag, raw) in enumerate(records) if tag == 0x9d and old in raw)
        records[i] = 0x9d, records[i][1].replace(old, old[:-1] + b"\x03")
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(records), build_c.audio_service_entry(FX))


class AudioLayout(unittest.TestCase):
    def write(self, site, code):
        self.blob[self.at+site:self.at+site+len(code)] = code

    def setUp(self):
        manifest = qc.game_manifest()
        image = next(im for im in manifest["images"] if (im["version"], im["program"]) == qc.DOS_ORDER[0])
        self.at = image["prefix_size"]
        layout = SimpleNamespace(code_size=247332, code_pages=61, data_size=1011776, data_pages=4, final_page_size=2107)
        self.blob = bytearray(self.at + 65*4096)
        self.pages = [[] for _ in range(65)]
        self.enterContext(patch.object(qc, "pinned_image", return_value=(manifest, image)))
        self.enterContext(patch.object(qc, "parse", return_value=(layout, self.pages, self.at)))

        for stem, start in START.items():
            edition = row_for(stem)["editions"][0]
            values = dict(edition["values"], AUDIO_SAMPLE_CACHE=962232, CODE_BASE=start, **edition["calls"])
            self.write(start, extract(stem).bind(values))
        for site, target in ((1501, 146168), (1575, 146168), (1411, 149124),
                             (150240, 151118), (149050, 149436), (139688, 139889)):
            self.write(site, b"\xe8" + pack("<i", target - site - 5))
        for site, opcode, target, width in (
                (158312, b"\x89\x35", 7904, 2),
                (138903, b"\xa3", 962232, 4), (139626, b"\xa1", 962232, 4),
                (140466, b"\x8b\x1d", 962232, 4), (150228, b"\x8b\x15", 7244, 2),
                (150247, b"\x89\x1d", 7244, 2), (179033, b"\xa3", 8192, 2), (184473, b"\xb8", 3648, 2)):
            self.write(site - len(opcode), opcode + pack("<I", target))
            self.pages[site // 4096].append((site % 4096, 2, target, width))
        self.write(179037, b"\x31\xc0\xc3")
        data = 61 * 4096
        self.write(data + 7228, pack("<5i", -1, 0, -1, 0, 0))
        for _, offset, text in qc.BLASTER_MESSAGES:
            self.write(data + 1552 + offset, text)
        self.write(192944, bytes.fromhex("4083f803772d"))
        self.write(data + 3648, b"NOAL\0")
        for site, text in ((1996, b"Fx ok."), (2004, b"UltraSound error."), (2024, b"Invalid Sound Fx device."),
                           (2052, b"Invalid VOC file."), (2072, b"Unknown Fx error code.")):
            self.write(data + site, text)
        for start, head in {
            151118: "53515256578bf09c", 153754: "5589e58d4510", 154371: "5156575589e5",
            154579: "535289c26689", 155213: "5189d96689c3", 157920: "4083f80c7767",
            160292: "5352a1", 160456: "5351523dff000000", 160628: "53515283ec18",
            160988: "52e892feffff", 161120: "5352e80dfeffff", 162756: "83c00283f808774b",
            165456: "c38d4000", 165940: "83c00283f804772f", 167248: "4083f803772d",
            168525: "83c00283f80a7751", 179032: "a3", 179040: "5357833d",
            183256: "5352e805fcffff", 183424: "5351525783ec18", 183616: "5156575589c7",
            183860: "5589e5515657", 184136: "51565789c689df", 184332: "5389d383f809",
            184360: "5183f8097f61", 184468: "53515256b8", 186856: "53515231d289d0",
        }.items():
            self.write(start, bytes.fromhex(head))

    def check(self, stem, row=None):
        row = row or row_for(stem)
        edition = row["editions"][0]
        defines = dict(edition["calls"], CODE_BASE=START[stem], **edition.get("defines", {}))
        return qc.audio_service_targets(extract(stem), row, edition, START[stem],
                                        *qc.DOS_ORDER[0], defines, self.blob)

    def test_mpu_callbacks_and_sender(self):
        base, config, data = START[MPU], 149616, 61 * 4096
        self.write(data + 10024, pack("<II", 0x330, 500))
        self.write(data + 3956, b"MPUDELAY\0")
        self.write(193772, bytes.fromhex("53515256575589c6"))
        self.write(215197, bytes.fromhex("5351528a10fec20f"))
        self.write(config + 5, b"\xe8" + pack("<i", base + 184 - config - 10))
        for i, offset in enumerate((248, 272, 292, 312, 332, 344, 356)):
            site = config + 36 + i * 7
            opcode = bytes((0xc7, 0x42, i * 4)) if i else b"\xc7\x02"
            self.write(site - len(opcode), opcode + pack("<I", base + offset))
            self.pages[site // 4096].append((site % 4096, 1, base + offset, 4))

        fields, _, relative = self.check(MPU)
        self.assertEqual(sorted(fields), [11, 63, 131, 188, 207, 213, 383, 389])
        self.assertEqual([r["code_offset"] - base for r in relative],
                         [0, 0, 6844, 28269, 48, 116] + [372] * 13)
        for site in (config + 6, config + 36, config + 78, data + 10024, data + 10028,
                     data + 3956, base + 68, base + 264, base + 288, base + 370, 193772, 215197):
            self.blob[self.at + site] ^= 1
            with self.assertRaises(ValueError, msg=site):
                self.check(MPU)
            self.blob[self.at + site] ^= 1
        page = self.pages[config // 4096]
        at, obj, target, _ = page[-1]
        page[-1] = at, obj, target, 2
        with self.assertRaises(ValueError):
            self.check(MPU)

    def test_midi_reader_entries_and_backend(self):
        backend, delta = 177672, 177528
        for site, opcode, pointer in ((backend + 55, b"\x8b\x0d", 979408),
                                      (backend + 147, b"\xa1", 979480),
                                      (backend + 156, b"\xa3", 979480)):
            self.write(site - len(opcode), opcode + pack("<I", pointer))
            self.pages[site // 4096].append((site % 4096, 2, pointer, 4))
        for offset in (237, 340, 397, 454, 513, 546, 588, 630, 681, 739, 1942, 2277, 2334):
            self.write(backend + offset, b"\xe8" + pack("<i", delta - backend - offset - 5))
        fields, _, relative = self.check(MIDI)
        self.assertEqual(fields, {118: (2, 979480, 4), 124: (2, 979408, 4),
                                  134: (2, 979480, 4), 149: (2, 979480, 4)})
        self.assertEqual(relative, [dict(offset=154, symbol="lot7p_midi_read_delta_",
                                         target_source="src/game/audio_library_2b550.asm", code_offset=delta)])
        for site in (177642, backend + 55, backend + 147, backend + 156, backend + 237, backend + 2334):
            self.blob[self.at+site] ^= 1
            with self.assertRaises(ValueError, msg=site):
                self.check(MIDI)
            self.blob[self.at+site] ^= 1
        row = row_for(MIDI)
        row["editions"][0]["defines"]["LEADING_PADDING_BYTES"] = 4
        with self.assertRaises(ValueError):
            self.check(MIDI, row)

    def test_bound_targets_and_table_extents(self):
        for stem, counts in ((SB, (28, 1)), (FX, (23, 6)), (STOP, (10, 8)), (FM, (9, 5)), (LOAD, (1, 4))):
            fields, absolute, relative = self.check(stem)
            self.assertEqual((len(absolute), len(relative)), counts)
            self.assertEqual(len(fields), len(absolute))
            changed = row_for(stem)
            changed["fields"][-1]["delta"] = 17
            with self.assertRaises(ValueError):
                self.check(stem, changed)
        self.assertEqual(self.check(SB)[2][0]["code_offset"], 192944)
        self.assertEqual(self.check(SB)[0][62], self.check(SB)[0][81])
        self.assertEqual(self.check(FX)[2][0]["code_offset"], 146168)
        self.assertEqual(self.check(STOP)[0][33], self.check(STOP)[0][54])
        self.assertEqual(self.check(FM)[0][126], (1, 160456, 4))
        self.assertEqual(self.check(LOAD)[0][40], (2, 962232, 4))

    def test_wrong_caller_driver_text_slot_and_record_width(self):
        data = 61 * 4096
        for stem, sites in ((SB, (146238, 158018, 158312, 192944, data + 2256, data + 7904)),
                            (FX, (1502, 1576, 146195, 162756, data + 2004, data + 7232)),
                            (STOP, (1412, 150241, 150247, 165456, data + 7244)),
                            (FM, (149051, 183616, 160456, 184473, data + 3648, 179033, 179039)),
                            (LOAD, (139689, 138903, 139626, 140466, 154371))):
            for site in sites:
                self.blob[self.at + site] ^= 1
                with self.assertRaises(ValueError, msg=(stem, site)):
                    self.check(stem)
                self.blob[self.at + site] ^= 1
        self.pages[138903 // 4096][0] = (138903 % 4096, 2, 962232, 2)
        with self.assertRaises(ValueError):
            self.check(LOAD)


if __name__ == "__main__":
    unittest.main()
