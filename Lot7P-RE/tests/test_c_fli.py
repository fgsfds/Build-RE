"""Keep both editions of the complete FLI player and their independent assembly oracles."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


STEMS = ("play_fli", "read_fli_frame", "dispatch_fli_chunks", "decode_fli_byte_runs",
         "decode_fli_delta", "upload_fli_palette")
SIZES = ((247, 149, 152, 200, 290, 148), (285, 139, 142, 190, 280, 138))
OFFSETS = ((0, 247, 396, 548, 748, 1038), (0, 285, 424, 566, 756, 1036))


def layout(stem):
    return next(row for row in qc.ENGINE_HELPER_LAYOUTS if row["source"] == stem)


def synthetic_code(update):
    # Supply just the internal addends. No executable instructions are needed.
    code = bytearray(sum(SIZES[update]))
    start = OFFSETS[update][2]
    shift = 10 * update
    for i, target in enumerate((84, 99, 138, 138, 110, 126)):
        struct.pack_into("<I", code, start+4*i, start+target-shift)
    struct.pack_into("<I", code, start+80-shift, start)
    return bytes(code)


def sample_module(update):
    code = synthetic_code(update)
    records = omf.fli_records(update, code)
    # These test-only hashes let the actual extractor exercise all sections
    # and demonstrate that even an unselected companion is checked.
    pins = {}
    for name, offset, size in zip(STEMS, OFFSETS[update], SIZES[update]):
        entries = list(omf.FLI_UNITS[name])
        entries[update] = size, sha256(code[offset:offset+size]).hexdigest()
        pins[name] = tuple(entries)
    return records, pins


def sample_parts(update):
    records, pins = sample_module(update)
    with patch.dict(omf.FLI_UNITS, pins):
        return {name: omf.extract_fli(module(records), f"lot7p_{name}_", omf.fli_bindings(name, update))
                for name in STEMS}


class FliTests(unittest.TestCase):
    def test_whole_module_and_table_attribution(self):
        self.assertEqual(tuple(omf.FLI_UNITS), STEMS)
        for update in (False, True):
            flags = ("-3r", "-mf", "-s", "-dLOT7P_UPDATE") if update else ("-3r", "-mf")
            for stem, size in zip(STEMS, SIZES[update]):
                source = omf.fli_source(stem, update)
                entry = build_c.REPLACEMENTS[source]
                self.assertEqual(entry["source"], "src/c/fli_player.c")
                self.assertEqual(entry["headers"], ["src/c/stream.h", "src/c/voiceio.h"])
                self.assertEqual(entry["symbol"], f"lot7p_{stem}_")
                self.assertEqual(entry["size"], size)
                self.assertEqual(build_c.LEGACY_PROFILES[entry["profile"]], flags)
                data = 24 if stem == "dispatch_fli_chunks" else 0
                self.assertEqual(entry.get("entry_offset", 0), data)
                self.assertEqual(build_c.c_byte_kinds(entry), b"\2"*data + b"\1"*(size-data))
                bindings = entry.get("mixed32", entry.get("rel32", []))
                if update:
                    self.assertNotIn("__CHK", [b["symbol"] for b in bindings])
                else:
                    self.assertEqual((bindings[0]["symbol"], bindings[0]["offset"]), ("__CHK", data+6))
            player = build_c.REPLACEMENTS[omf.fli_source("play_fli", update)]["mixed32"]
            self.assertEqual([b["offset"] for b in player if b["kind"] == "abs32"],
                             [20, 111, 221] if update else [30, 121, 208])
            self.assertEqual([b["offset"] for b in player if b["define"] == "FUNCTION_INPUT_STATUS"],
                             [192, 237] if update else [])
            for stem in ("play_fli", "dispatch_fli_chunks"):
                declarations = build_c.REPLACEMENTS[omf.fli_source(stem, update)]["mixed32"]
                for field in ("symbol", "define", "target_source", "kind", "offset"):
                    bad = deepcopy(declarations)
                    bad[1][field] = 0 if field == "offset" else "other"
                    with self.subTest(stem=stem, field=field), self.assertRaises(ValueError):
                        omf.mixed32_bindings(bad)

    def test_edition_ownership_and_companions(self):
        for update in (False, True):
            samples = sample_parts(update)
            for stem, fragment in samples.items():
                source = omf.fli_source(stem, update)
                row = layout(stem)
                selected = qc.fli_layout(row, source, fragment)
                self.assertEqual([e["name"] for e in selected["editions"]], ["LAART000.DAT", "LTART000.DAT"])
                for field in ("source", "size", "calls", "version", "defines"):
                    bad = deepcopy(row)
                    ed = bad["editions"][2 * update]
                    ed[field] = {"source": "other", "size": 1, "calls": {"BAD": 1}, "version": "other",
                                 "defines": {"PATCHED": int(not update)}}[field]
                    with self.subTest(source=source, field=field), self.assertRaises(ValueError):
                        qc.fli_layout(bad, source, fragment)
                with self.assertRaises(ValueError):
                    qc.fli_layout(row, omf.fli_source(stem, not update), fragment)

    def test_watcom_record_order_and_addends(self):
        for update in (False, True):
            code = synthetic_code(update)
            records = omf.fli_records(update, code)
            self.assertEqual([int.from_bytes(d[1:5], "little") for t, d in records if t == 0xa1],
                             [0, 175, 348, 522, 694, 868, 1040] if update else
                             [0, 174, 347, 520, 694, 866, 1038])
            self.assertEqual(sum(len(d)//5 for t, d in records if t == 0x9d), 42 if update else 44)
            publics = b"".join(omf.named_record(f"lot7p_{s}_") + struct.pack("<IB", start+(24 if i == 2 else 0), 0)
                               for i, (s, start) in enumerate(zip(STEMS, OFFSETS[update])))
            self.assertEqual([d for t, d in records if t == 0x91], [b"\2\1"+publics])
            entry = build_c.REPLACEMENTS[omf.fli_source("play_fli", update)]
            with self.assertRaisesRegex(ValueError, "compiler bytes"):
                build_c.extract_compiled(module(records), entry)
            for i, (tag, payload) in enumerate(records):
                if tag not in (0x8c, 0x91, 0x9d, 0xa1):
                    continue
                changed = records.copy()
                changed[i] = tag, payload[:-1] + bytes([payload[-1] ^ 1])
                with self.assertRaises(ValueError):
                    omf.check_legacy_flat_records(module(changed), records, omf.FLI_SOURCES)
            for off in (0, 4, 8, 12, 16, 20, 80 - 10*update):
                changed = bytearray(code)
                changed[OFFSETS[update][2]+off] ^= 1
                with self.assertRaisesRegex(ValueError, "switch target"):
                    omf.fli_records(update, changed)

    def test_reject_changed_companion_and_fixup_order(self):
        for update in (False, True):
            records, pins = sample_module(update)
            bindings = omf.fli_bindings("play_fli", update)
            with patch.dict(omf.FLI_UNITS, pins):
                omf.extract_fli(module(records), "lot7p_play_fli_", bindings)
                last = max(i for i, (tag, _) in enumerate(records) if tag == 0xa1)
                changed = records.copy()
                payload = records[last][1]
                changed[last] = 0xa1, payload[:-1] + bytes([payload[-1] ^ 1])
                with self.assertRaisesRegex(ValueError, "upload_fli_palette"):
                    omf.extract_fli(module(changed), "lot7p_play_fli_", bindings)
                first = next(i for i, (tag, _) in enumerate(records) if tag == 0x9d)
                changed = records.copy()
                fields = records[first][1]
                changed[first] = 0x9d, fields[5:10] + fields[:5] + fields[10:]
                with self.assertRaisesRegex(ValueError, "OMF records"):
                    omf.extract_fli(module(changed), "lot7p_play_fli_", bindings)

    def test_switch_rebase_and_shared_exit(self):
        for update in (False, True):
            dispatch = sample_parts(update)["dispatch_fli_chunks"]
            defines = dict.fromkeys((b.define for b in dispatch.bindings), 0x2000)
            bound = dispatch.bind(dict(defines, CODE_BASE=0x3000))
            shift = 10 * update
            self.assertEqual(struct.unpack_from("<6I", bound),
                             tuple(0x3000 + dest - shift for dest in (84, 99, 138, 138, 110, 126)))
            self.assertEqual(struct.unpack_from("<I", bound, 80-shift), (0x3000,))
            with self.assertRaises(ValueError):
                dispatch.bind(defines)
            with self.assertRaises(ValueError):
                dispatch.bind(dict(defines, CODE_BASE=0xffffffff))

            version = "patched-1994-11-04" if update else "retail-1.00"
            name = "LAART000.DAT"
            source = omf.fli_source("read_fli_frame", update)
            player = 5500
            slots = [player + pos for pos in OFFSETS[update]]
            _, reader, table, runs, delta, palette = slots
            body = bytearray(7000)
            tail = table - 6
            body[tail:tail+6] = bytes.fromhex("5d5f5e595bc3")
            body[table+114-shift:table+119-shift] = bytes.fromhex("bbc8000000")
            a, b = (117, 227) if update else (127, 214)
            calls = {player+a: reader, player+b: reader, reader+126-shift: table+24,
                     table+92-shift: palette, table+103-shift: delta, table+119-shift: runs,
                     delta+285-shift: tail}
            for site in ((0x2e7, 0x2f8, 0x31a) if update else (0x128, 0x139, 0x23d)):
                calls[site] = player
            for site, to in calls.items():
                body[site] = 0xe9 if to == tail else 0xe8
                body[site+1:site+5] = (to-site-5).to_bytes(4, "little", signed=True)
            manifest = {"images": [{"version": version, "program": name}]}
            positions = {omf.fli_source(s, update): p for s, p in zip(STEMS, slots)}
            positions["src/game/early_interface_controls.asm"] = 0
            with patch.object(qc, "game_manifest", return_value=manifest), patch.object(
                    qc, "complete_placement", side_effect=lambda image, m, s, n: positions[s]):
                args = ([[], []], 0, version, name, source, reader, SIZES[update][1])
                self.assertEqual(qc.check_fli_entries(body, *args), tail)
                for at in [tail, table+115-shift, *(site+1 for site in calls)]:
                    bad = body.copy()
                    bad[at] ^= 1
                    with self.assertRaises(ValueError):
                        qc.check_fli_entries(bad, *args)
                with self.assertRaises(ValueError):
                    qc.check_fli_entries(body, [[], [(player+a+1-4096, 2, 0, 2)]], *args[1:])
                positions[omf.fli_source("decode_fli_delta", update)] += 1
                with self.assertRaises(ValueError):
                    qc.check_fli_entries(body, *args)
