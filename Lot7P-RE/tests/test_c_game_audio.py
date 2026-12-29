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
SETUP = "initialize_audio"
IRQ = "audio_interrupt"
MIX = "mix_audio_samples"
CHANNEL = "start_sample_channel"
CODE = {
    CHANNEL: bytes.fromhex(
        "5156575583ec1489c5891424895c2408803d00000000000f840000000085db0f8e0000000089e8e80000000089442410c744"
        "240cffffffff31d2833c9500000000007d2431ff31c0eb106bf20d8a8c06000000003a0c28750f403b4424107cea85ff7504"
        "8954240c4283fa047ccc837c240cff0f85cb00000031c08944240cba010000008b44240c8b1c95000000003b1c8500000000"
        "7d048954240c4283fa047ce231f68974240431d23b54240c745031ff31c0eb106bf20d8a8c06000000003a0c28753b403b44"
        "24107cea85ff75308b7c240cc1e70fa10000000001c789d6c1e60f01c6b900200000f3a58b44240c8b149500000000891485"
        "00000000eb264283fa047ca4837c24040075198b54240cc1e20f89e8e8000000008b54240c8904950000000031c08b7c240c"
        "8b742410eb0e6bd70d8a1c28889c02000000004039f07cee8b44240cc7048500000000ffffffff817c2408ff0000007c2431"
        "d28b5c240cc1e30a89d0c1e00201d88d5a808998000000004281fa000100007ce0eb2831d28d42808b5c24080fafd8c1fb08"
        "8b74240cc1e60a89d0899c86000000004281fa000100007cda8b44240c8b14248914850000000089c2c1e20f8b0c85000000"
        "0001ca4a891485000000008d51ffc1e20c89148500000000e900000000"),
    SETUP: bytes.fromhex(
        "53515257803d00000000000f84c601000066833d00000000ff753bbb2000000066b80001cd31730466b8ffff6689150000"
        "000066a300000000663dffff750ab8ffffffff5f5a595bc325ffff0000c1e004a300000000b800000200e80000000089c7"
        "a30000000085c074d4b900800000b880808080f3ab31c0a00000000048c1e004ba2002000001c266891500000000b00166"
        "8b15000000006683c206eeecececec30c0ee6683c20466b96400ec3caa740be2f966b80100e9030000006631c0b8d10000"
        "0088c4668b15000000006683c20ceca88075fb88e0eeb84000000088c4668b15000000006683c20ceca88075fb88e0eeb8"
        "a600000088c4668b15000000006683c20ceca88075fb88e0eeba21000000ec66a30000000030e4247f25ffff0000ba2100"
        "0000eeb80f000000e80000000066891504000000a300000000e800000000b80f0000008cc9bb00000000e800000000e800"
        "00000031d2bbffffffff891c950000000031c9890c9500000000890c95000000004283fa047ce3a100000000a300000000"
        "a10000000005000100008b150000000031d0a300000000a100000000ba00010000e800000000a100000000ba00010000e8"
        "00000000a100000000310500000000a100000000ba00010000e80000000031c05f5a595bc3"),
    IRQ: bytes.fromhex(
        "601e060fa00fa889e5fce800000000a10000000005000001006631c0a300000000a1000000003b05000000007d398b1500"
        "0000006631d2a1000000006631c039c275188b15000000002b1500000000a100000000e800000000eb35a100000000ba00"
        "000100ebeda100000000ba00010000e800000000a100000000310500000000a100000000ba00010000e80000000031c066"
        "a10000000083c00ee800000000e900000000"),
    MIX: bytes.fromhex(
        "5351565783ec045289c731d289542404e96d000000b98000000031d289d0c1e0028bb00000000085f67c3589f3c1fb0c8b"
        "b00000000029de8b1d0000000001f38a1b81e3ff00000089d6c1e60a038c9e000000008b98000000002998000000004283"
        "fa047cb685c97d0431c9eb0d81f9ff0000007e05b9ff000000880f47ff4424048b4424043b04247c8a83c4085f5e595bc3"),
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
START = {BEGIN: 139962, PROGRAM: 140040, STOP: 139282, SETUP: 138804, IRQ: 140243, MIX: 140408,
         CHANNEL: 139410}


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
        self.assertEqual(set(CODE), set(omf.GAME_AUDIO))
        for stem, inline in ((BEGIN, 0), (PROGRAM, 63), (STOP, 34), (SETUP, 143), (IRQ, 0),
                             (MIX, 2), (CHANNEL, 2)):
            e = entry(stem)
            self.assertEqual(extract(stem).data, CODE[stem])
            self.assertEqual(build_c.c_byte_kinds(e).count(3), inline)
            self.assertEqual(build_c.c_byte_kinds(e).count(1), len(CODE[stem]) - inline)
            src = Path(e["source"]).read_bytes()
            headers = [Path(path).read_bytes() for path in e["headers"]]
            build_c.validate_inline_assembly(e, src, headers)
            with self.assertRaises(ValueError):
                if stem == MIX:
                    build_c.validate_inline_assembly(e, src.replace(b"mov bl", b"mov al"), headers)
                elif stem == CHANNEL:
                    build_c.validate_inline_assembly(e, src.replace(b"rep movsd", b"rep movsw"), headers)
                elif stem == IRQ:
                    build_c.validate_inline_assembly(e, src.replace(b"aborts", b'aborts "sti"'), headers)
                else:
                    headers[1] = headers[1].replace(b"jnz again", b"jz again")
                    build_c.validate_inline_assembly(e, src, headers)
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
        layout = SimpleNamespace(entry=153064, code_size=247332, code_pages=61,
                                 data_size=1011776, data_pages=4, final_page_size=2107)
        self.blob = bytearray(self.at + 65*4096)
        self.pages = [[] for _ in range(65)]
        self.enterContext(patch.object(qc, "pinned_image", return_value=(manifest, image)))
        self.enterContext(patch.object(qc, "parse", return_value=(layout, self.pages, self.at)))
        self.enterContext(patch.object(qc, "runtime_vector_service_target", return_value=153707))
        for site, target in ((139244, 139962), (140356, 139962), (140327, 140040), (54084, 139282),
                             (139373, 153705), (139396, 153707), (139401, 153752),
                             (138895, 144984), (139106, 155158), (139123, 153705),
                             (139140, 153707), (139145, 153752), (139229, 140408),
                             (139270, 140408), (140253, 153672), (140382, 140408), (140398, 144976)):
            self.write(site, b"\xe8" + pack("<i", target - site - 5))
        for site, op, target, width in (
                (138810, "803d", 968031, 4), (138824, "66833d", 6614, 2), (138851, "668915", 968066, 4),
                (138857, "66a3", 6614, 2), (138944, "668915", 968068, 4), (139082, "66a3", 968062, 4),
                (139114, "668915", 963868, 4), (139119, "a3", 963864, 4), (140259, "a1", 962204, 4),
                (140283, "3b05", 962220, 4), (140391, "66a1", 968068, 4),
                (139287, "803d", 968031, 4), (139304, "668b15", 968068, 4),
                (139340, "668b15", 968066, 4), (139358, "668b1d", 968062, 4),
                (139381, "668b0d", 963868, 4), (139387, "8b1d", 963864, 4),
                (139187, "a1", 962200, 4), (139192, "a3", 962208, 4),
                (139215, "a3", 962212, 4), (140347, "a1", 962208, 4),
                (140362, "a1", 962212, 4), (139929, "8b15", 962232, 4),
                (139471, "833c95", 81724, 4), (139845, "891485", 76588, 4),
                (139867, "891485", 76572, 4), (139780, "8998", 76604, 4),
                (139963, "a3", 962204, 4), (139976, "8915", 962220, 4)):
            prefix = bytes.fromhex(op)
            self.write(site - len(prefix), prefix + pack("<I", target))
            self.pages[site // 4096].append((site % 4096, 2, target, width))
        self.write(61*4096 + 6614, b"\xff\xff")
        self.write(153705, b"\xfa\xc3")
        self.write(153752, b"\xfb\xc3")
        self.write(140403, b"\xe9" + pack("<i", 128798 - 140408))
        self.write(128798, bytes.fromhex("ba2000000089d0ee0fa90fa1071f61cf"))
        self.write(139133, b"\x8c\xc9\xbb" + pack("<I", 140243))
        self.write(153672, b"\x2e\x8e\x1d" + pack("<I", 153180) + b"\xc3")
        for site, target in ((139136, 140243), (153675, 153180)):
            self.pages[site // 4096].append((site % 4096, 1, target, 4))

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

    def test_sample_channel_cache_and_shared_return(self):
        self.write(77761, bytes.fromhex("83c4145d5f5e59c3"))
        self.write(152116, bytes.fromhex("515789c7068cd88ec029c94931c0f2ae"))
        for site, opcode, target in (
                (130440, "e8", 139410), (130887, "e8", 139410),
                (139433, "0f84", 77761), (139441, "0f8e", 77761), (139884, "e9", 77761),
                (139449, "e8", 152116), (139688, "e8", 139889)):
            op = bytes.fromhex(opcode)
            self.write(site, op + pack("<i", target - site - len(op) - 4))
        for site, prefix, value in (
                (139725, "889c02", 962244), (139700, "890495", 82764),
                (140443, "8bb0", 81724), (140458, "8bb0", 76572),
                (140488, "038c9e", 76604), (140494, "8b98", 76588)):
            op = bytes.fromhex(prefix)
            self.write(site - len(op), op + pack("<I", value))
            self.pages[site // 4096].append((site % 4096, 2, value, 4))
        fields, absolute, relative = self.check(CHANNEL)
        self.assertEqual((len(fields), len(absolute), len(relative)), (18, 18, 5))
        self.assertEqual([v["code_offset"] for v in relative], [77761, 77761, 152116, 139889, 77761])
        for site in (80, 188, 315):
            self.assertEqual(fields[site], (2, 962244, 4))
        for site in (243, 250, 290, 447):
            self.assertEqual(fields[site], (2, 82764, 4))
        for site in (130440, 130887, 139434, 139442, 139884, 77766, 152116, 139449,
                     139688, 139725, 139700, 140443, 140458, 140488, 140494):
            self.blob[self.at+site] ^= 1
            with self.assertRaises(ValueError, msg=site):
                self.check(CHANNEL)
            self.blob[self.at+site] ^= 1

    def test_setup_irq_and_mixer_targets(self):
        for stem, counts in ((SETUP, (29, 8)), (IRQ, (15, 6)), (MIX, (6, 0))):
            fields, absolute, relative = self.check(stem)
            self.assertEqual((len(absolute), len(relative)), counts)
            self.assertEqual(set(fields), {v["offset"] for v in absolute})
            if stem == SETUP:
                self.assertEqual(fields[332], (1, 140243, 4))
                self.assertEqual(fields[310], (2, 963868, 4))
            if stem == IRQ:
                self.assertEqual(relative[0]["code_offset"], 153672)
                self.assertEqual(relative[-1]["code_offset"], 128798)
        for stem, sites in ((SETUP, (138895, 139106, 139136, 139187, 139381, 140347)),
                            (IRQ, (139136, 139215, 139976, 153675, 128798, 140403)),
                            (MIX, (139229, 139270, 140382, 139780, 139929))):
            for site in sites:
                self.blob[self.at+site] ^= 1
                with self.assertRaises(ValueError, msg=(stem, site)):
                    self.check(stem)
                self.blob[self.at+site] ^= 1

    def test_reject_duplicate_physical_fixup(self):
        page = self.pages[139114 // 4096]
        page.append(next(item for item in page if item[0] == 139114 % 4096))
        with self.assertRaises(ValueError):
            self.check(STOP)


if __name__ == "__main__":
    unittest.main()
