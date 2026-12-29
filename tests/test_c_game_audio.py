"""Check the DSP driver, its two DMA entries and the saved IRQ vector."""

from copy import deepcopy
from pathlib import Path
from struct import pack
from types import SimpleNamespace
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


# Unlinked Watcom output. Both DMA publics share one CODE segment.
BEGIN = "begin_audio_dma"
PROGRAM = "program_audio_dma"
STOP = "shutdown_audio"
CODE = {
    BEGIN: bytes.fromhex(
        "a300000000a10000000001c28915000000008b15000000006631d2a1000000006631c039c2750da1000000008b15000000"
        "00eb118b150000000081e2ffff0000b80000010029d089c2a100000000"),
    PROGRAM: bytes.fromhex(
        "53515689c189d3ba0a000000b805000000eeba0c00000031c0eeba0b000000b849000000ee89c825ff000000ba02000000"
        "ee89c8c1f80825ff000000ba02000000ee4b89de81e6ff000000ba0300000089f0eec1fb0881e3ff000000ba0300000089"
        "d8ee89c8c1f81025ff000000ba83000000eeba0a000000b801000000eeb81400000088c4668b15000000006683c20ceca8"
        "8075fb88e0ee89f088c4668b15000000006683c20ceca88075fb88e0ee89d888c4668b15000000006683c20ceca88075fb"
        "88e0ee5e595bc3"),
    STOP: bytes.fromhex(
        "535152803d00000000007470b8d300000088c4668b15000000006683c20ceca88075fb88e0ee668b15000000006683faff"
        "741666b80101668b1500000000cd3166c70500000000ffff668b1d00000000ba2100000031c06689d8eee800000000668b"
        "0d040000008b1d00000000b80f000000e800000000e8000000005a595bc3"),
}
START = {BEGIN: 139962, PROGRAM: 140040, STOP: 139282}


def entry(stem):
    return build_c.REPLACEMENTS[f"src/game/{stem}.asm"]


def records(stem):
    code = CODE[BEGIN] + CODE[PROGRAM] if stem in (BEGIN, PROGRAM) else CODE[stem]
    return omf.game_audio_records(stem, code)


def extract(stem):
    return build_c.extract_compiled(module(records(stem)), entry(stem))


def row_for(stem):
    return deepcopy(next(row for row in qc.ENGINE_HELPER_LAYOUTS if row["source"] == stem))


class DspObjects(unittest.TestCase):
    def test_fallthrough_and_inline_ranges(self):
        self.assertEqual(records(BEGIN), records(PROGRAM))
        for stem, inline in ((BEGIN, 0), (PROGRAM, 63), (STOP, 34)):
            e = entry(stem)
            self.assertEqual(extract(stem).data, CODE[stem])
            self.assertEqual(build_c.c_byte_kinds(e).count(3), inline)
            self.assertEqual(build_c.c_byte_kinds(e).count(1), len(CODE[stem]) - inline)
            src = Path(e["source"]).read_bytes()
            header = Path("src/c/dsp.h").read_bytes()
            build_c.validate_inline_assembly(e, src, [header])
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(e, src, [header.replace(b"jnz again", b"jz again")])
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(e, inline_ranges=[[0, 1]]))

    def test_reject_changed_sibling_public_or_record(self):
        for stem in CODE:
            original = records(stem)
            for i, (kind, raw) in enumerate(original):
                if kind not in (0x8c, 0x91, 0x99, 0x9d, 0xa1):
                    continue
                damaged = original.copy()
                damaged[i] = kind, raw[:-1] + bytes([raw[-1] ^ 1])
                with self.assertRaises(ValueError, msg=(stem, i)):
                    build_c.extract_compiled(module(damaged), entry(stem))
        with self.assertRaises(ValueError):
            omf.game_audio_records(BEGIN, CODE[BEGIN])
        with self.assertRaises(ValueError):
            omf.game_audio_records(PROGRAM, CODE[BEGIN] + CODE[PROGRAM] + b"\x90")

    def test_selector_and_offset_share_one_far_pointer(self):
        fragment = extract(STOP)
        fields = [b for b in fragment.bindings if b.symbol == "_lot7p_saved_audio_vector"]
        self.assertEqual([(b.offset, b.symbol_addend) for b in fields], [(99, 4), (105, 0)])
        for key, wrong in (("symbol_addend", 0), ("symbol", "_lot7p_saved_pic_mask")):
            e = deepcopy(entry(STOP))
            next(b for b in e["mixed32"] if b["offset"] == 99)[key] = wrong
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(records(STOP)), e)


class DspLayout(unittest.TestCase):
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
        self.enterContext(patch.object(qc, "runtime_vector_service_target", return_value=153707))
        for site, target in ((139244, 139962), (140356, 139962), (140327, 140040), (54084, 139282),
                             (139373, 153705), (139396, 153707), (139401, 153752)):
            self.write(site, b"\xe8" + pack("<i", target - site - 5))
        for site, op, target, width in (
                (138810, "803d", 968031, 4), (138824, "66833d", 6614, 2), (138851, "668915", 968066, 4),
                (138857, "66a3", 6614, 2), (138944, "668915", 968068, 4), (139082, "66a3", 968062, 4),
                (139114, "668915", 963868, 4), (139119, "a3", 963864, 4), (140259, "a1", 962204, 4),
                (140283, "3b05", 962220, 4), (140391, "66a1", 968068, 4)):
            prefix = bytes.fromhex(op)
            self.write(site - len(prefix), prefix + pack("<I", target))
            self.pages[site // 4096].append((site % 4096, 2, target, width))
        self.write(61*4096 + 6614, b"\xff\xff")
        self.write(153705, b"\xfa\xc3")
        self.write(153752, b"\xfb\xc3")

    def check(self, stem, row=None):
        row = row or row_for(stem)
        edition = row["editions"][0]
        defines = dict(edition["calls"], CODE_BASE=START[stem])
        return qc.game_audio_targets(extract(stem), row, edition, START[stem],
                                     *qc.DOS_ORDER[0], defines, self.blob)

    def test_complete_anchor_sets(self):
        for stem, counts in ((BEGIN, (9, 0)), (PROGRAM, (3, 0)), (STOP, (8, 3))):
            fields, absolute, relative = self.check(stem)
            self.assertEqual((len(absolute), len(relative)), counts)
            self.assertEqual(set(fields), {v["offset"] for v in absolute})
        self.assertEqual(fields[99], (2, 963868, 4))
        self.assertEqual(fields[105], (2, 963864, 4))
        self.assertEqual(fields[41], (2, 6614, 2))

    def test_reject_wrong_calls_and_data_anchors(self):
        for stem, sites in ((BEGIN, (139244, 140356, 140327, 140259, 140283)),
                            (PROGRAM, (140327, 138944, 140391)),
                            (STOP, (54084, 138851, 139114, 139119, 139373, 139396, 139401,
                                    153705, 153752, 61*4096 + 6614))):
            for site in sites:
                self.blob[self.at+site] ^= 1
                with self.assertRaises(ValueError, msg=(stem, site)):
                    self.check(stem)
                self.blob[self.at+site] ^= 1
            row = row_for(stem)
            row["fields"][0]["delta"] += 1
            with self.assertRaises(ValueError):
                self.check(stem, row)

    def test_reject_duplicate_physical_fixup(self):
        page = self.pages[139114 // 4096]
        page.append(next(item for item in page if item[0] == 139114 % 4096))
        with self.assertRaises(ValueError):
            self.check(STOP)


if __name__ == "__main__":
    unittest.main()
