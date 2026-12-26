"""Verify the Watcom voice ABI, IRQ instruction accounting and all edition bindings."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module
from verify import ENGINE_HELPER_LAYOUTS


def fixtures():
    for stem, (delta, size, symbol) in qc.VOICE_MEMORY.items():
        entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
        row = next(row for row in ENGINE_HELPER_LAYOUTS if row["source"] == stem)
        yield entry, row, symbol


def extract(raw, entry):
    for kind, read in (("abs32", omf.extract_absolute_leaf), ("rel32", omf.extract_relocatable_leaf),
                       ("mixed32", omf.extract_mixed_leaf)):
        if kind in entry:
            return read(raw, entry["symbol"], entry[kind])
    raise AssertionError("Missing voice operand declarations")


class VoiceTransferTests(unittest.TestCase):
    def test_companion_public_data_chunks_and_external_ordinals_are_exact(self):
        for entry, row, symbol in fixtures():
            with self.subTest(symbol=symbol):
                shape = omf.voice_memory_record_shape(symbol)
                blob = module(shape)
                fragment = extract(blob, entry)
                self.assertEqual(len(fragment), row["size"])
                self.assertEqual(hashlib.sha256(fragment.data).hexdigest(), entry["sha256"])
                with self.assertRaises(ValueError):
                    extract(blob, dict(entry, symbol="lot7p_another_public_"))
                for i, (tag, payload) in enumerate(shape):
                    if tag not in {0x91, 0x8c, 0x9d, 0xa1}:
                        continue
                    changed = payload[:-1] + bytes([payload[-1] ^ 1])
                    with self.assertRaises(ValueError):
                        extract(module([*shape[:i], (tag, changed), *shape[i+1:]]), entry)
                for kind in ("abs32", "rel32", "mixed32"):
                    for i in range(len(entry.get(kind, []))):
                        for k, value in (("target_source", "src/game/other.asm"), ("offset", 1.5),
                                         ("define", "WRONG"), ("symbol", "_unrelated")):
                            bad = deepcopy(entry)
                            bad[kind][i][k] = value
                            with self.assertRaises(ValueError):
                                extract(blob, bad)

    def test_inline_credit_covers_only_flag_save_disable_and_restore(self):
        for entry, row, symbol in fixtures():
            headers = [data for _, _, data in build_c.header_inputs(entry)]
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source, headers)
            code = omf.VOICE_MEMORY_MODULES[symbol][0]
            if not entry.get("inline_ranges"):
                self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code))
                continue
            self.assertEqual([code[p:p+n] for p, n in entry["inline_ranges"]], [b"\x66\x9c\xfa", b"\x66\x9d"])
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(code) - 5)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source, [h.replace(b'"cli"', b'"sti"') for h in headers])
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(entry, headers=[]))
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(entry, inline_ranges=[[7, 3]]))
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(entry, abs32=[]))

    def test_four_complete_editions(self):
        for entry, row, symbol in fixtures():
            qc.require_voice_editions(row)
            for bad in (row["editions"][:3], [row["editions"][0]]*4,
                        [dict(e, size=row["size"]-1) for e in row["editions"]]):
                with self.assertRaises(ValueError):
                    qc.require_voice_editions(dict(row, editions=bad))

    def test_priority_is_the_second_dword_of_a_full_slot(self):
        entry = build_c.REPLACEMENTS["src/game/voice_support_36334.asm"]
        self.assertEqual(entry["mixed32"][1]["symbol_addend"], 4)
        raw = module(omf.voice_memory_record_shape(entry["symbol"]))
        for off in (0, 4.0, 8):
            bad = deepcopy(entry)
            bad["mixed32"][1]["symbol_addend"] = off
            with self.assertRaises(ValueError):
                extract(raw, bad)

    def test_independent_port_busy_and_pool_anchors(self):
        images = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        depth_row = next(row for row in ENGINE_HELPER_LAYOUTS if row["source"] == "voice_support_35bfb")
        for entry, row, symbol in fixtures():
            fragment = extract(module(omf.voice_memory_record_shape(symbol)), entry)
            for edition in row["editions"]:
                version, name = key = edition["version"], edition["name"]
                base = qc.VOICE_BASE[key]
                start = base + qc.VOICE_MEMORY[row["source"]][0]
                data, extent, _ = qc.VOICE_INIT_DATA_ANCHORS[key]
                parent = bytearray(extent)
                parent[66:74] = bytes.fromhex("2303240325032703")
                parent[200] = 1
                code_pages = 61 if name == "LAART000.DAT" else 53
                data_base = 4096 * code_pages
                blob = bytearray(data_base + data) + parent
                layout = SimpleNamespace(code_pages=code_pages, code_size=data_base,
                                         data_pages=16, data_size=0x100000, final_page_size=4096)
                pages = [[] for _ in range(code_pages)]
                for off in (29, 55):
                    site = base + qc.VOICE_HELPERS["voice_support_35dcc"][0] + off
                    pages[site//4096].append((site%4096, 2, data+200, 2))
                depth = next(e["values"]["VOICE_CRITICAL_DEPTH"] for e in depth_row["editions"]
                             if (e["version"], e["name"]) == key)
                # Synthesize initialization, allocation and DMA users independently of the tested fields.
                for anchor, sites in ((0x36140, {17: 456, 44: 72, 52: 76}),
                                      (0x3618c, {58: 456, 98: 76, 105: 72, 113: 80}),
                                      (0x36b20, {14: 472})):
                    for off, delta in sites.items():
                        site = base + anchor - 0x309f0 + off
                        blob[site:site+4] = (depth + delta).to_bytes(4, "little")
                        for page in range(site//4096, (site+3)//4096+1):
                            pages[page].append((site-page*4096, 2, depth+delta, 4))
                image = next(im for im in images["images"] if (im["version"], im["program"]) == key)
                origin = qc.complete_placement(image, images, "src/game/voice_operation_309f0.asm", 60) - base
                with patch.object(qc, "voice_critical_context", return_value=({"VOICE_CRITICAL_DEPTH": depth}, {})), \
                        patch.object(qc, "pinned_image", return_value=(images, image)), \
                        patch.object(qc, "parse", return_value=(layout, pages, origin)), \
                        patch.dict(qc.VOICE_INIT_DATA_ANCHORS, {key: (data, extent, hashlib.sha256(parent).hexdigest())}):
                    def check(ed):
                        return qc.voice_memory_targets(fragment, row, ed, start, version, name,
                                                       dict(ed["calls"]), bytes(origin) + blob)
                    fixups, _ = check(edition)
                    self.assertEqual(sorted(fixups), sorted(site for f in row["fields"] for site in f["sites"]))
                    for category in ("values", "calls"):
                        for field in edition[category]:
                            bad = deepcopy(edition)
                            bad[category][field] += 1
                            with self.assertRaises(ValueError):
                                check(bad)
                    if symbol in omf.VOICE_STATE_MODULES:
                        blob[base + 0x36140 - 0x309f0 + 52] ^= 4
                        with self.assertRaises(ValueError):
                            check(edition)


if __name__ == "__main__":
    unittest.main()
