"""The three FLI helpers have one C source and two independently pinned objects."""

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


def entries():
    for stem in ("read_fli_frame", "decode_fli_byte_runs", "upload_fli_palette"):
        for suffix in (".asm", "_update.asm"):
            key = "src/game/" + stem + suffix
            yield key, build_c.REPLACEMENTS[key]


def layout(stem):
    return next(row for row in qc.ENGINE_HELPER_LAYOUTS if row["source"] == stem)


class FliTests(unittest.TestCase):
    def test_profiles_and_relative_calls(self):
        for stem, size, offsets in (
                ("read_fli_frame", 149, [45, 60, 83, 106, 127, 134]),
                ("decode_fli_byte_runs", 200, []),
                ("upload_fli_palette", 148, [24, 48, 63, 78, 97, 112, 124, 139])):
            path = "src/game/" + stem
            retail = build_c.REPLACEMENTS[path + ".asm"]
            update = build_c.REPLACEMENTS[path + "_update.asm"]
            self.assertEqual(retail["source"], update["source"])
            self.assertEqual((retail["size"], update["size"]), (size, size - 10))
            self.assertEqual(build_c.LEGACY_PROFILES[retail["profile"]], ("-3r", "-mf"))
            self.assertEqual(build_c.LEGACY_PROFILES[update["profile"]], ("-3r", "-mf", "-s"))
            self.assertEqual([c["offset"] for c in retail["rel32"]], [6] + offsets)
            self.assertEqual(retail["rel32"][0]["symbol"], "__CHK")
            self.assertEqual(update.get("rel32", []),
                             [dict(c, offset=c["offset"]-10) for c in retail["rel32"][1:]])

    def test_edition_ownership_and_stack_check(self):
        for source, entry in entries():
            stem = Path(entry["source"]).stem
            row = layout(stem)
            code = bytes(entry["size"])
            if "rel32" in entry:
                code = omf.Rel32Fragment(code, omf.rel32_bindings(entry["rel32"]))
            selected = qc.fli_layout(row, source, code)
            self.assertEqual([e["name"] for e in selected["editions"]], ["LAART000.DAT", "LTART000.DAT"])
            for kind in ("source", "size", "calls", "version"):
                bad = deepcopy(row)
                ed = bad["editions"][2 if source.endswith("_update.asm") else 0]
                ed[kind] = {"source": "other", "size": 1, "calls": {"BAD": 1}, "version": "other"}[kind]
                with self.subTest(source=source, kind=kind), self.assertRaises(ValueError):
                    qc.fli_layout(bad, source, code)

    def test_watcom_records(self):
        for source, entry in entries():
            stem = Path(entry["source"]).stem
            updated = source.endswith("_update.asm")
            records = omf.fli_records(stem, updated, bytes(entry["size"]))
            payloads = [d for tag, d in records if tag == 0xa1]
            if stem == "decode_fli_byte_runs":
                self.assertEqual([len(d)-5 for d in payloads], [173, 17] if updated else [172, 28])
                self.assertEqual(int.from_bytes(payloads[1][1:5], "little"), len(payloads[0])-5)
            self.assertEqual([t for t, _ in records].count(0x9d), int("rel32" in entry))
            self.assertEqual([d for t, d in records if t == 0x91],
                             [b"\2\1" + omf.named_record(entry["symbol"]) + bytes(5)])
            names = omf.fli_sources(stem)
            omf.check_legacy_flat_records(module(records), records, names)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(records), entry)
            for i, (tag, payload) in enumerate(records):
                if tag not in (0x8c, 0x91, 0x9d, 0xa1):
                    continue
                changed = records.copy()
                changed[i] = tag, payload[:-1] + bytes([payload[-1] ^ 1])
                with self.assertRaises(ValueError):
                    omf.check_legacy_flat_records(module(changed), records, names)

    def test_shared_return_and_two_player_calls(self):
        for updated in (False, True):
            version = "patched-1994-11-04" if updated else "retail-1.00"
            shift = 10 if updated else 0
            size = 149 - shift
            name = "LAART000.DAT"
            source = "src/game/read_fli_frame" + ("_update" if updated else "") + ".asm"
            start, table, delta = 300, 300 + size, 900
            body = bytearray(1500)
            tail = start + size - 6
            body[tail:tail+6] = bytes.fromhex("5d5f5e595bc3")
            a, b = (117, 227) if updated else (127, 214)
            calls = {a: start, b: start, start+126-shift: table+24, delta+285-shift: tail}
            for site, to in calls.items():
                body[site] = 0xe9 if to == tail else 0xe8
                body[site+1:site+5] = (to-site-5).to_bytes(4, "little", signed=True)
            manifest = {"images": [{"version": version, "program": name}]}
            positions = {source: start, "src/game/play_fli.asm": 0, "src/game/dispatch_fli_chunks.asm": table,
                         "src/game/decode_fli_delta.asm": delta}
            with patch.object(qc, "game_manifest", return_value=manifest), patch.object(
                    qc, "complete_placement", side_effect=lambda image, m, s, n: positions[s]):
                args = ([[]], 0, version, name, source, start, size)
                qc.check_fli_entries(body, *args)
                for at in [tail, *(site+1 for site in calls)]:
                    bad = body.copy()
                    bad[at] ^= 1
                    with self.assertRaises(ValueError):
                        qc.check_fli_entries(bad, *args)
