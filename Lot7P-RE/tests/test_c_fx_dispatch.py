"""AudioLib FX dispatch tables, argument cleanup and shared state."""

from copy import deepcopy
from dataclasses import replace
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


# Unlinked Watcom output, including the eight object-relative case addresses.
# The alignment companions are outside each original contribution.
CODE = {
    "fx_operation_00": bytes.fromhex(
        "4800000048000000a8000000e7000000e70000008800000048000000c7000000565789d789ca8b4c240ca300"
        "00000031f6890d0000000083f8070f87a70000002eff24850000000031c983fb027505b90100000083fa1075"
        "0380c9028b150000000089fbe80000000085c00f8486000000bf03000000beffffffff893d0000000089f05f"
        "5ec20400e80000000085c07466b901000000beffffffff890d0000000089f05f5ec20400e80000000085c074"
        "46c7050000000003000000beffffffff89f05f5ec20400e80000000085c07427bb03000000beffffffff891d"
        "0000000089f05f5ec20400ba02000000beffffffff89150000000089f05f5ec204008bc0"),
    "fx_operation_02": bytes.fromhex(
        "37000000370000004b0000005f0000005f00000041000000370000005500000053528b1d0000000031d283fb"
        "0777302eff249d00000000e80000000089d05a5bc3e80000000089d05a5bc3e80000000089d05a5bc3e80000"
        "000089d05a5bc3c7050000000002000000baffffffff89d05a5bc390"),
    "fx_operation_06": bytes.fromhex(
        "3900000039000000810000007100000071000000580000003900000081000000535189c38b0d0000000031c0"
        "83f90777402eff248d0000000089d8e80000000083f8ff753cb903000000b8feffffff890d00000000595bc3"
        "89d8e80000000083fbff751dc7050000000001000000595bc3ba02000000b8ffffffff891500000000595bc3"),
    "fx_operation_07": bytes.fromhex(
        "48000000480000009c000000e2000000e20000007600000048000000bf00000056575589de89cf8b5c24148b"
        "4c24188b2d0000000083fd070f87a4000000c1e5022effa50000000051538b6c24185589f989f3e800000000"
        "83f8ff0f8590000000c7050000000003000000b8feffffff5d5f5ec20c00515389f131dbe80000000083f8ff"
        "756bbb01000000b8feffffff891d000000005d5f5ec20c0089da89f3e80000000085c07d48b901000000b8fe"
        "ffffff890d000000005d5f5ec20c0089da89cbe80000000085c07d25ba01000000b8feffffff891500000000"
        "5d5f5ec20c00c7050000000002000000b8ffffffff5d5f5ec20c0090"),
    "fx_operation_08": bytes.fromhex(
        "5a0000005a000000b20000000001000000010000850000005a000000da00000056575583ec088b7c241889ce"
        "8b4c241c8b2d0000000083fd070f87c1000000c1e502892c24bdff00000029f5896c24048b2c242effa50000"
        "0000515789f1e80000000083f8ff0f85a3000000be03000000b8feffffff89350000000083c4085d5f5ec208"
        "0051578b4c240ce80000000083f8ff0f8576000000bb01000000b8feffffff891d0000000083c4085d5f5ec2"
        "08008b54240489fbe80000000085c07d4eb901000000b8feffffff890d0000000083c4085d5f5ec2080089fa"
        "89cbe80000000085c07d28ba01000000b8feffffff89150000000083c4085d5f5ec20800c705000000000200"
        "0000b8ffffffff83c4085d5f5ec20800"),
    "detect_fx_device": bytes.fromhex(
        "4a000000bf000000fd00000010010000100100002f0100006a010000fd000000535156575583ec1ca3000000"
        "0031db83f8070f87790100008d7a048d6a08897c24182eff24850000000089e0e80000000085c07415bd0100"
        "0000bbffffffff892d00000000e957010000b90600000083ec188d74241889e7f3a5e800000000e800000000"
        "85c0741bbf01000000bbffffffff893d0000000089d883c41c5d5f5e595bc38b442418c7020800000089eae8"
        "0000000089d883c41c5d5f5e595bc3e80000000085c0741bbe01000000bbffffffff89350000000089d883c4"
        "1c5d5f5e595bc389f8c7020800000089eae80000000089d883c41c5d5f5e595bc3891a895a04895a0889d883"
        "c41c5d5f5e595bc3c70200000000c7420400000000c742080000000089d883c41c5d5f5e595bc3e800000000"
        "85c0741bb901000000bbffffffff890d0000000089d883c41c5d5f5e595bc3c70208000000895a04895a0889"
        "d883c41c5d5f5e595bc3b878030000e80000000085c0741ac7050000000001000000bbffffffff89d883c41c"
        "5d5f5e595bc3c70208000000c7420408000000c742080100000089d883c41c5d5f5e595bc3ba02000000bbff"
        "ffffff89150000000089d883c41c5d5f5e595bc3"),
}

DRIVER_HEADS = {
    161240: "535152565755", 161744: "5351833d", 161888: "535189c389d1", 162004: "535152565783",
    164968: "5389c3833d", 165460: "535152833d", 166556: "56575589c689", 167008: "53515257558b",
    167788: "53515289c383", 170784: "535156575583", 172176: "5589e5565783", 172568: "56575589c683",
    173322: "56575583ec0c", 174792: "53575589d3e8", 175828: "56575583ec08", 176460: "515256578b15",
    177048: "5156575589c1", 177224: "535152565755",
}
START = {"detect_fx_device": 146348, "fx_operation_00": 146808, "fx_operation_02": 147200,
         "fx_operation_06": 147636, "fx_operation_07": 147768, "fx_operation_08": 148016}
CALLS = {"detect_fx_device": 1355, "fx_operation_00": 1429, "fx_operation_02": 1047, "fx_operation_08": 1325}


def extract(stem):
    entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
    records = omf.fx_dispatch_records(stem, CODE[stem])
    return build_c.extract_compiled(module(records), entry)


class DispatchObjects(unittest.TestCase):
    def test_complete_objects_and_table_ownership(self):
        self.assertEqual(set(CODE), set(omf.FX_DISPATCH_UNITS))
        for stem, code in CODE.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                self.assertEqual((entry["entry_offset"], entry["data_ranges"]), (32, [[0, 32]]))
                fragment = extract(stem)
                self.assertEqual(fragment.data, code)
                self.assertEqual(len(fragment.internal_targets), 9)
                row = next(row for row in qc.ENGINE_HELPER_LAYOUTS if row["source"] == stem)
                for ed in row["editions"]:
                    base = 0x70000
                    values = dict(ed["values"], CODE_BASE=base, FX_CONFIGURATION_VALUE=0x90000, **ed["calls"])
                    linked = fragment.bind(values)
                    self.assertEqual(unpack_from("<8I", linked), tuple(base + t for t in unpack_from("<8I", code)))
                    self.assertEqual(unpack_from("<I", linked, fragment.internal_targets[-1][0]), (base,))
                    for binding in fragment.bindings:
                        if binding.kind == "rel32":
                            self.assertEqual(linked[binding.offset-1], 0xe8)
                            distance, = unpack_from("<i", linked, binding.offset)
                            self.assertEqual(binding.offset + 4 + distance, ed["calls"][binding.define])
                with self.assertRaises(ValueError):
                    fragment.bind(dict(values, CODE_BASE=0xffffffff))

    def test_reject_changed_public_ordinal_or_instruction(self):
        for stem, code in CODE.items():
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            records = omf.fx_dispatch_records(stem, code)
            for i, (kind, raw) in enumerate(records):
                if kind not in (0x8c, 0x91, 0x9d, 0xa1):
                    continue
                for pos in (0, len(raw)-1):
                    wrong = records.copy()
                    wrong[i] = kind, raw[:pos] + bytes([raw[pos] ^ 1]) + raw[pos+1:]
                    with self.assertRaises(ValueError, msg=(stem, i, pos)):
                        build_c.extract_compiled(module(wrong), entry)
            for site, _ in extract(stem).internal_targets:
                wrong = code[:site] + bytes([code[site] ^ 1]) + code[site+1:]
                with self.assertRaises(ValueError, msg=(stem, site)):
                    omf.fx_dispatch_records(stem, wrong)

    def test_shared_error_qualified_the_same_way(self):
        for stem in ["detect_fx_device", *(f"fx_operation_{n:02}" for n in range(13))]:
            path = Path(__file__).resolve().parents[1] / f"src/c/{stem}.c"
            if "lot7p_fx_error" in path.read_text():
                self.assertIn("extern int lot7p_fx_error;", path.read_text(), stem)


class DispatchLayout(unittest.TestCase):
    """Synthetic retail driver entries. No original image or game assets needed."""

    def setUp(self):
        manifest = qc.game_manifest()
        image = next(im for im in manifest["images"] if (im["version"], im["program"]) == qc.DOS_ORDER[0])
        self.at = image["prefix_size"]
        layout = SimpleNamespace(code_pages=61, data_size=1011776, data_pages=4, final_page_size=2107)
        self.blob = bytearray(self.at + 65*4096)
        self.pages = [[] for _ in range(65)]
        self.enterContext(patch.object(qc, "pinned_image", return_value=(manifest, image)))
        self.enterContext(patch.object(qc, "parse", return_value=(layout, self.pages, self.at)))
        self.write(61*4096 + 7228, pack("<ii", -1, 0))
        for stem in START:
            row = self.row(stem)
            edition = row["editions"][0]
            self.assertEqual((edition["version"], edition["name"]), qc.DOS_ORDER[0])
            base = START[stem]
            values = dict(edition["values"], CODE_BASE=base, FX_CONFIGURATION_VALUE=968380, **edition["calls"])
            self.write(base, extract(stem).bind(values))
            if stem in CALLS:
                call = 137 + CALLS[stem]
                self.write(call, b"\xe8" + pack("<i", base + 32 - call - 5))
        self.write(1179, b"\xb8" + pack("<I", 1076))
        self.pages[0].append((1180, 1, 1076, 2))
        for site in (146808+51, 146808+94):
            self.pages[site//4096].append((site % 4096, 2, 968380, 4))
        for start, slot in ((173316, 8112), (176452, 8136), (167000, 7976), (177216, 8148)):
            self.write(start, b"\xa3" + pack("<I", slot) + b"\xc3")
            self.pages[start//4096].append((start % 4096 + 1, 2, slot, 2))
        for start, head in DRIVER_HEADS.items():
            self.write(start, bytes.fromhex(head))
        for offset, size in ((161744+141, 24), (172176+389, 12), (172568+151, 8), (175828+310, 8)):
            self.write(offset, b"\xc2" + pack("<H", size))

    def write(self, site, code):
        self.blob[self.at+site:self.at+site+len(code)] = code

    @staticmethod
    def row(stem):
        return deepcopy(next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == stem))

    def check(self, stem, row=None, fragment=None):
        row = row or self.row(stem)
        ed = row["editions"][0]
        defs = dict(ed["calls"], CODE_BASE=START[stem])
        return qc.fx_dispatch_targets(fragment or extract(stem), row, ed, START[stem],
                                      *qc.DOS_ORDER[0], defs, self.blob)

    def test_table_sites_and_driver_bindings(self):
        for stem in START:
            fragment = extract(stem)
            fields, absolute, relative = self.check(stem)
            self.assertEqual(len(fields), len(absolute))
            self.assertEqual(len(fields) + len(relative), len(fragment.bindings) + 9)
            for site, delta in fragment.internal_targets:
                self.assertEqual(fields[site], (1, START[stem] + delta, 4))
            changed = self.row(stem)
            changed["fields"][-1]["delta"] += 1
            with self.assertRaises(ValueError):
                self.check(stem, row=changed)
            with self.assertRaises(ValueError):
                self.check(stem, fragment=replace(fragment, bindings=fragment.bindings[::-1]))

    def test_wrong_callback_address_and_driver_cleanup(self):
        for stem, position in (("fx_operation_02", 1180), ("fx_operation_02", 173317),
                               ("fx_operation_02", 61*4096 + 7976), ("fx_operation_00", 146808+94),
                               ("fx_operation_00", 61*4096 + 7228), ("fx_operation_08", 137+1325+1),
                               ("detect_fx_device", 161744+142), ("fx_operation_07", 172176+390),
                               ("fx_operation_08", 172568+152), ("fx_operation_07", 175828+311)):
            self.blob[self.at+position] ^= 1
            with self.assertRaises(ValueError, msg=(stem, position)):
                self.check(stem)
            self.blob[self.at+position] ^= 1
        self.pages[0][0] = (1180, 1, 1076, 4)
        with self.assertRaises(ValueError):
            self.check("fx_operation_02")
