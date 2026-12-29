"""Watcom DMA port functions share one object and the existing CODE table."""

from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


# Unlinked Watcom output. The second LEDATA spans parts of all three entries.
CODE = bytes.fromhex(
    "5156575583ec1089c189dee80000000089c785c00f85b100000089cb83e103c1e305894c240c89d1"
    "81c300000000c1f9108b6b0481e1ff00000083fd01752689d0894c2408c1f809d1fa8d0c2e25ff00"
    "000081e2ff000000d1f98944240489142429e9eb1e89d0894c2408c1f80881e2ff0000008d4eff25"
    "ff000000891424894424048b44240c8b53080c04ee8b531030c0ee8b44240c8b530c0c58ee8a0424"
    "8b5318ee8a4424048b5318ee8a4424088b5314ee88c88b531cee89c88b531cc1f808ee8a44240c8b"
    "5308ee89f883c4105d5f5e59c38d400053515289c1e80000000031db85c07545c1e10581c1000000"
    "008379040175188b511829c0ec8b51188d1c450000000029c0ecc1e009eb118b511829c0ec8b5118"
    "89c329c0ecc1e0088b511409c329c0ecc1e01009c389d85a595bc390535152565789c231c931c085"
    "d27c0583fa077e07b901000000eb1389d3c1e30583bb00000000007505b90200000085c9752dbb00"
    "000000c1e20501d330c08b5310ee8b531c29c0ec8b531c89c629c0ecc1e0088b7b0401f083ff0175"
    "0201c0890d000000005f5e5a595bc3"
)
FUNCTIONS = {"dma_program_transfer": (0, 216), "dma_current_address": (216, 92),
             "dma_remaining_count": (308, 107)}


class DmaPorts(unittest.TestCase):
    def test_shared_object(self):
        records = omf.dma_port_records(CODE)
        self.assertEqual([len(d)-5 for t, d in records if t == 0xa1], [172, 175, 68])
        obj = module(records)
        for stem, (start, size) in FUNCTIONS.items():
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            with self.subTest(stem=stem):
                fragment = build_c.extract_compiled(obj, entry)
                self.assertEqual(fragment.data, CODE[start:start+size])
                for i, (tag, data) in enumerate(records):
                    if tag not in (0x8c, 0x91, 0xa1, 0x9d):
                        continue
                    wrong = records.copy()
                    wrong[i] = (tag, data[:-1] + bytes([data[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(wrong), entry)
                for index in range(len(entry["mixed32"])):
                    wrong = deepcopy(entry)
                    wrong["mixed32"][index]["symbol"] = "_another"
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(obj, wrong)
        swapped = records.copy()
        first, second, _ = (i for i, (tag, _) in enumerate(records) if tag == 0x9d)
        swapped[first], swapped[second] = swapped[second], swapped[first]
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(swapped), entry)

    def test_table_validator_and_error_slot(self):
        entry_points = {stem: 388 + first for stem, (first, _) in FUNCTIONS.items()}
        entry_points["dma_validate_channel"] = 332
        for stem in FUNCTIONS:
            start = entry_points[stem]
            row = next(r for r in qc.ENGINE_HELPER_LAYOUTS if r["source"] == stem)
            edition = row["editions"][0]
            state = {"DMA_CHANNELS": 0, "DMA_ERROR": 10212}
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            fragment = build_c.extract_compiled(module(omf.dma_port_records(CODE)), entry)
            image = bytearray(1024)
            image[start:start+len(fragment)] = fragment.bind(dict(state, **edition["calls"]))

            def check():
                with patch.object(qc, "pinned_image", return_value=({}, {})), \
                        patch.object(qc, "parse", return_value=(None, [[]], 0)), \
                        patch.object(qc, "dma_validator_targets", return_value=state), \
                        patch.object(qc, "complete_placement",
                                     side_effect=lambda im, m, s, n: entry_points[Path(s).stem]):
                    definitions = dict(edition["calls"], CODE_BASE=start)
                    return qc.dma_port_targets(fragment, row, edition, start, edition["version"],
                                               edition["name"], definitions, bytes(image))

            with self.subTest(stem=stem):
                expected, _, calls = check()
                if stem == "dma_remaining_count":
                    self.assertEqual(expected, {34: (1, 0, 4), 51: (1, 0, 4), 97: (2, 10212, 2)})
                    self.assertEqual(calls, [])
                    state["DMA_ERROR"] += 4
                else:
                    site = 42 if stem == "dma_program_transfer" else 21
                    self.assertEqual(expected, {site: (1, 0, 4)})
                    self.assertEqual([c["code_offset"] for c in calls], [332])
                    image[start+calls[0]["offset"]] ^= 1
                with self.assertRaises(ValueError):
                    check()
