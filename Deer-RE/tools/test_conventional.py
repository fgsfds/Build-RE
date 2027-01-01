"""Regression checks for the 1.1 audio objects and isolated DOS/4G link."""
from contextlib import redirect_stderr
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path, PureWindowsPath
import struct
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import audio_layout
import conventional
import omf_contributions
import game_layout
import link_libraries
from rdh import Image, LinkedImage
import restoration_coverage
import restore
import runtime_layout
import staging


class AudioTrialTests(TestCase):
    def test_incomplete_profile_fails_before_build(self):
        for args in (["batch", "--finish", "--apogee", "audio"],
                     ["batch", "kread", "--watcom110", "kit", "--apogee", "audio"]):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                restore.parse_args(args)
        full = restore.parse_args(["batch", "--finish", "--watcom110", "kit", "--apogee", "audio"])
        self.assertEqual(full.apogee, Path("audio"))

    def test_source_qualification_and_omf_changes(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        rows = conventional.audio_layout_rows()
        for name, row in rows.items():
            blob = objects[row["member"]]
            self.assertIs(audio_layout.qualify(name, blob, blob), blob)
        original = objects[rows["USER"]["member"]]
        for selector in ("instructions", "external", "fixup"):
            changed = bytearray(original)
            offset = 0
            while offset < len(original):
                kind, size = struct.unpack_from("<BH", original, offset)
                end = offset + 3 + size
                if ((selector == "instructions" and kind == 0xa1 and original[offset + 3] == 1)
                        or (selector == "external" and kind == 0x8c)
                        or (selector == "fixup" and kind == 0x9d)):
                    pos = offset + {"instructions": 8, "external": 4, "fixup": 3}[selector]
                    changed[pos] ^= 0x40 if selector == "fixup" else 1
                    changed[end - 1] = -sum(changed[offset:end - 1]) & 255
                    break
                offset = end
            self.assertNotEqual(changed, original)
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                audio_layout.qualify("USER", original, bytes(changed))

    def test_alignment_has_no_authority_over_instructions_or_fields(self):
        self.assertEqual(list(audio_layout.alignment("FX_MAN", "_TEXT", b"", {})), [])
        with self.assertRaisesRegex(ValueError, "string alignment"):
            list(audio_layout.alignment("FX_MAN", "CONST", b"x" * 187, {}))
        with self.assertRaisesRegex(ValueError, "field alignment"):
            list(audio_layout.alignment("IRQ", "_DATA", bytes(64),
                                        {"_rmregs": 0, "_IRQ_Callback": 53}))
        with self.assertRaisesRegex(ValueError, "complete Apogee"):
            link_libraries.verify(None, {}, {}, None, audio_objects={"IRQ": b""})

    def test_gf1_empty_segments_cannot_hide_storage_or_references(self):
        row = conventional.audio_layout_rows()["GF1ADDR"]
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        sections, labels = omf_contributions.read_object(original, include_static=True)
        field = omf_contributions.read_fixups(original)[0]
        suffix = (("gf1addr11_DATA", "FAR_DATA", 0x61),)

        def check(storage, names, refs):
            return omf_contributions.check_empty_suffix("GF1ADDR", storage, names, refs, 6, suffix)

        self.assertEqual(check(sections, labels, [field]), range(6, 7))
        with self.assertRaises(ValueError):
            check(sections[:-1], labels, [field])
        for change in ({"data": b"0"}, {"cls": "DATA"}, {"attributes": 0x69}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(sections[:-1] + [sections[-1] | change], labels, [field])
        with self.assertRaises(ValueError):
            check(sections, [*labels, (6, 0, "_used")], [field])
        for change in ({"segment": 6}, {"frame": (0, 6)}, {"target": (0, 6)}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(sections, labels, [replace(field, **change)])

    def test_gf1_config_pointer_and_voice_storage(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        rows = conventional.audio_layout_rows()
        cfg = objects[rows["GF1UTILS"]["member"]]
        payload, refs, pubs, sections = audio_layout.data_section(cfg, 4, "GF1UTILS")
        self.assertEqual(sections[2]["data"], b"ULTRASND\0")
        self.assertEqual(refs, [(0, False, "@segment:CONST", 0)])
        for changed in ([], [(0, False, "@segment:CONST", 1)], [(0, False, "_ustr", 0)]):
            with patch.object(audio_layout.link, "read_section",
                              return_value=(payload, changed, pubs, sections)):
                with self.assertRaises(ValueError):
                    audio_layout.data_section(cfg, 4, "GF1UTILS")
        voice = objects[rows["GF1VOICE"]["member"]]
        storage, labels = omf_contributions.read_object(voice, include_static=True)
        self.assertEqual(storage[5]["attributes"], 0x69)
        self.assertEqual(len(storage[5]["data"]), 388)
        self.assertEqual([row for row in labels if row[0] == 5],
                         [(5, 0, "_voice_array"), (5, 384, "_voice_mask")])

    def test_gf1_memory_storage_and_interrupts(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        rows = conventional.audio_layout_rows()
        memory = objects[rows["GF1MEM"]["member"]]
        storage, labels = omf_contributions.read_object(memory, include_static=True)
        self.assertEqual(storage[5]["attributes"], 0x69)
        self.assertEqual(len(storage[5]["data"]), 2)
        self.assertEqual([row for row in labels if row[0] == 5], [(5, 0, "_bank")])
        sites = json.loads(conventional.LEDGER.read_bytes())["modules"]
        for unit, saves, restores in (("GF1MEM", 6, 8), ("GF1DRAM", 3, 3)):
            helpers = [helper for _, helper in sites[unit]]
            self.assertCountEqual(helpers, ["save_flags"] * saves + ["restore_flags"] * restores)

    def test_gf1_dos_alignment_and_register_constraint(self):
        labels = {"_dma_page": 0, "_os_irq_table": 18}
        self.assertEqual(list(audio_layout.alignment("OS", "_DATA", bytes(146), labels)),
                         [(16, bytes.fromhex("6566"))])
        labels["_os_irq_table"] += 1
        with self.assertRaisesRegex(ValueError, "field alignment"):
            list(audio_layout.alignment("OS", "_DATA", bytes(146), labels))

        src = conventional.sources(mact=False)
        self.assertNotIn("dma_byte", conventional.helpers(src))
        for bad in ('"nop" parm nomemory [al]', "parm nomemory [dl]"):
            changed = src["AUDIO/OS.C"].replace("parm nomemory [al]", bad)
            with self.assertRaisesRegex(ValueError, "Unmeasured inline assembly"):
                conventional.helpers(src | {"AUDIO/OS.C": changed})
        sites = json.loads(conventional.LEDGER.read_bytes())["modules"]
        self.assertCountEqual([helper for _, helper in sites["OS"]],
                              ["save_flags"] * 4 + ["restore_flags"] * 4)

    def test_gf1_dma_state_and_interrupts(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        dma = objects[conventional.audio_layout_rows()["GF1DMA"]["member"]]
        storage, labels = omf_contributions.read_object(dma, include_static=True)
        self.assertEqual(bytes(storage[4]["data"]), struct.pack("<I", 1))
        self.assertEqual(len(storage[5]["data"]), 19)
        self.assertIn((5, 0, "_dma_parms"), labels)
        sites = json.loads(conventional.LEDGER.read_bytes())["modules"]["GF1DMA"]
        self.assertCountEqual([helper for _, helper in sites],
                              ["save_flags"] * 4 + ["restore_flags"] * 5 +
                              ["disable_interrupts"] * 2)

    def test_gf1_startup_vectors_and_exit_paths(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        init = objects[conventional.audio_layout_rows()["GF1INIT"]["member"]]
        storage, labels = omf_contributions.read_object(init)
        self.assertEqual(len(storage[5]["data"]), 12)
        self.assertEqual([label for label in labels if label[0] == 5],
                         [(5, 0, "_old_gf1_service"), (5, 6, "_old_midi_service")])
        latches = bytes(storage[4]["data"])[4:]
        self.assertEqual(len(latches), 16)
        self.assertEqual({i: n for i, n in enumerate(latches) if n},
                         {2: 1, 3: 3, 5: 2, 7: 4, 11: 5, 12: 6, 15: 7})
        sites = json.loads(conventional.LEDGER.read_bytes())["modules"]["GF1INIT"]
        self.assertCountEqual([helper for _, helper in sites],
                              ["save_flags"] * 6 + ["restore_flags"] * 11)

    def test_gf1_digital_voice_ring_and_callbacks(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        digital = objects[conventional.audio_layout_rows()["DIGITAL"]["member"]]
        storage, labels = omf_contributions.read_object(digital, include_static=True)
        end = 32 * 221
        self.assertEqual(len(storage[5]["data"]), end + 4)
        self.assertEqual([row for row in labels if row[0] == 5],
                         [(5, 0, "_dig_voice_status"), (5, end, "_last_dma_voice"),
                          (5, end + 2, "_stereo_dma"), (5, end + 3, "_dma_rate")])
        sites = json.loads(conventional.LEDGER.read_bytes())["modules"]["DIGITAL"]
        self.assertCountEqual([helper for _, helper in sites],
                              ["save_flags"] * 14 + ["restore_flags"] * 17
                              + ["save_ds", "restore_ds"] * 3)

        src = conventional.sources(mact=False)
        self.assertNotIn("in_ax", conventional.helpers(src))
        for bad in ('"nop" parm nomemory [ax]', "parm nomemory [dx]"):
            changed = src["AUDIO/DIGITAL.C"].replace("parm nomemory [ax]", bad)
            with self.assertRaisesRegex(ValueError, "Unmeasured inline assembly"):
                conventional.helpers(src | {"AUDIO/DIGITAL.C": changed})

    def test_gf1_irq_storage_debug_and_markers(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        row = conventional.audio_layout_rows()["GF1ISR"]
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        sections, names = omf_contributions.read_object(original, include_static=True)
        self.assertEqual([len(s["data"]) for s in sections[1:]], [1349, 0, 0, 48, 4, 0])
        self.assertIn((5, 0, "_gf1_adlib_control"), names)
        self.assertIn((1, 0x2b0, "process_interrupt_"), names)
        self.assertEqual(len([s for s, _, _ in names if s == 1]), 13)

        # Debug records may refer to loaded symbols, never the reverse.
        debug = [{"name": "$$SYMBOLS", "cls": "DEBSYM", "attributes": 0x20, "data": b"x"},
                 {"name": "$$TYPES", "cls": "DEBTYP", "attributes": 0x20, "data": b"y"}]
        tail = [*debug, debug[1]]
        suffix = (("gf1isr11_DATA", "FAR_DATA", 0x61),)
        field = omf_contributions.read_fixups(original)[0]

        def check(extra, ref):
            return omf_contributions.check_empty_suffix("GF1ISR", sections + extra,
                                                        names, [ref], 6, suffix)

        self.assertEqual(check(tail, replace(field, segment=7, target=(0, 1))), range(6, 7))
        with self.assertRaisesRegex(ValueError, "empty segment"):
            check(tail[:-1], field)
        with self.assertRaisesRegex(ValueError, "empty segment"):
            check([tail[0] | {"cls": "DATA"}, *tail[1:]], field)
        for ref in (replace(field, target=(0, 7)), replace(field, frame=(0, 9)),
                    replace(field, segment=7, target=(0, 6))):
            with self.assertRaisesRegex(ValueError, "empty segment"):
                check(tail, ref)

        sites = json.loads(conventional.LEDGER.read_bytes())["modules"]["GF1ISR"]
        self.assertCountEqual([helper for _, helper in sites],
                              ["save_flags", "restore_flags"] * 4 + ["disable_interrupts"] * 2)
        src = conventional.sources(mact=False)
        code = src["AUDIO/GF1ISR.C"]
        for bad in ('"nop" parm nomemory [al]', "parm nomemory [ah]"):
            changed = code.replace("parm nomemory [al]", bad)
            with self.assertRaisesRegex(ValueError, "Unmeasured inline assembly"):
                conventional.helpers(src | {"AUDIO/GF1ISR.C": changed})

    def test_gf1_data_in_code(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        rows = conventional.audio_layout_rows()
        for name, size in (("GF1ERROR", 76), ("GF1INIT2", 5)):
            blob = objects[rows[name]["member"]]
            code, fields, publics, _ = audio_layout.link.read_section(blob, 1)
            self.assertEqual(audio_layout.prefix_size(name, code, fields, publics), size)
            with self.assertRaises(ValueError):
                audio_layout.prefix_size(name, code, [(0, True, "bogus", 0), *fields], publics)
            with self.assertRaises(ValueError):
                audio_layout.prefix_size(name, code, fields, [(0, "moved")])

    @staticmethod
    def port_fragment(body, sites, externals, *, exports=(), width=None, group="FLAT", frame=1):
        # Build an OMF fixture to exercise placement without installing
        # TASM. The full trial independently assembles both sources.
        def record(kind, data):
            prefix = struct.pack("<BH", kind, len(data) + 1) + data
            return prefix + bytes([-sum(prefix) & 255])

        def name(text):
            return bytes([len(text)]) + text.encode("ascii")

        names = ("", "_TEXT", "CODE", "_DATA", "DATA", group, "DGROUP")
        parts = [record(0x80, name("test")), record(0x96, b"".join(map(name, names))),
                 record(0x98, struct.pack("<BHBBB", 0xa9, width or len(body), 2, 3, 1)),
                 record(0x98, struct.pack("<BHBBB", 0xa9, 0, 4, 5, 1)),
                 record(0x9a, b"\x06"), record(0x9a, b"\x07\xff\x02"),
                 record(0x8c, b"".join(name(sym) + b"\0" for sym in externals))]
        for off, key in exports:
            parts.append(record(0x90, b"\1\1" + name(key) + struct.pack("<HB", off, 0)))
        # FIXUPP has ten bits for an offset within the preceding LEDATA.
        # None and zero denote local _DATA and _TEXT. Positive targets are EXTDEFs.
        start = 0
        while start < len(body):
            # Never split a four-byte field across LEDATA records.
            stop = start + 0x320
            while any(at < stop < at + 4 for at, _, _ in sites):
                stop -= 1
            chunk = body[start:stop]
            parts.append(record(0xa0, struct.pack("<BH", 1, start) + chunk))
            fixes = bytearray()
            for at, rel, target in sites:
                if start <= at < start + len(chunk):
                    mode = 0xa400 if rel else 0xe400
                    fixes += struct.pack(">HBBB", mode | (at - start),
                                         0x16 if target else 0x14, frame,
                                         2 if target is None else target or 1)
            if fixes:
                parts.append(record(0x9d, fixes))
            start = stop
        return b"".join(parts) + record(0x8a, b"\0")

    def midieng_fixture(self):
        row = conventional.audio_layout_rows(partial=True)["MIDIENG"]
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        code, fields, labels, _ = audio_layout.link.read_section(original, 1)
        externals = ["_awe32SoundPad", "_awe32Scratch", "_awe32MIDIChannel",
                     "_awe32BaseAddx", "_awe32NumG", "_awe32GChannel", "_awe32SFont"]
        targets = {sym: i for i, sym in enumerate(externals, 1)}
        targets.update({"@segment:_DATA": None, "@segment:_TEXT": 0})
        sites = [(at, rel, targets[sym]) for at, rel, sym, _ in fields]
        options = dict(body=code, sites=sites, externals=externals, exports=labels[::-1])
        return original, code, fields, labels, options

    def test_creative_midi_section(self):
        self.assertNotIn("MIDIENG", conventional.TRIAL_MODULES)
        self.assertIn("MIDIENG", conventional.TRIAL_INPUTS)
        original, code, fields, labels, options = self.midieng_fixture()
        self.assertEqual(len(code), 7284)
        ranges = audio_layout.port_ranges("MIDIENG", code, fields, labels)
        self.assertEqual(ranges, ((0, 0x1729), (0x175c, 0x1771), (0x17f8, 0x1c74)))
        self.assertEqual(sum(end - start for start, end in ranges), 7098)
        self.assertEqual([at for at, _ in labels],
                         [0, 8, 0x17f8, 176, 280, 384, 504, 620, 0xee0, 0x1000, 0x14d8,
                          0x19b0, 0x19b8, 0x1a00, 0x1bec, 0x1c6c])
        self.assertEqual(len(options["sites"]), 227)
        self.assertEqual(sum(target == 0 for _, _, target in options["sites"]), 47)
        self.assertEqual(sum(target is None for _, _, target in options["sites"]), 23)
        self.assertEqual([at for at, _, target in options["sites"] if target == 4],
                         [195, 299, 403, 523])
        self.assertEqual([add for at, _, _, add in fields if 0x3f8 <= at < 0x45c], [0, 16, 8])
        obj = self.port_fragment(**options)
        placed = audio_layout.port_section("MIDIENG", original, obj)
        self.assertEqual(placed, (code, fields, labels))

    def test_creative_midi_rejects_changed_boundaries_and_calls(self):
        _, code, fields, labels, _ = self.midieng_fixture()
        for address, _ in labels:
            changed = [row for row in labels if row[0] != address]
            with self.subTest(address=address), self.assertRaisesRegex(ValueError, "entry points"):
                audio_layout.port_ranges("MIDIENG", code, fields, changed)
        for offset in (0x9d, 0x2dc, 0x30c, 0x3da, 0x718, 0x7ba, 0x93e, 0x966,
                       0x9dc, 0xb80, 0xc93, 0xdfe, 0xe62, 0xf76, 0xfc1, 0x1019, 0x1023,
                       0x1121, 0x11cf, 0x129c, 0x14bd, 0x1504, 0x154a, 0x15c8, 0x16d6,
                       0x19f8, 0x1abb, 0x1b00, 0x1b11, 0x1b23, 0x1b34, 0x1b43,
                       0x1b52, 0x1b5f, 0x1bd7):
            changed = bytearray(code)
            changed[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError, "internal call"):
                audio_layout.port_ranges("MIDIENG", changed, fields, labels)
        with self.assertRaisesRegex(ValueError, "internal call"):
            audio_layout.port_ranges("MIDIENG", code, fields + [(0x93e, True, "call", 0)], labels)

    def test_creative_midi_rejects_changed_operands_and_code(self):
        original, _, _, _, options = self.midieng_fixture()

        def reject(**change):
            obj = self.port_fragment(**(options | change))
            with self.assertRaisesRegex(ValueError, "MIDIENG"):
                audio_layout.port_section("MIDIENG", original, obj)

        sites = options["sites"]
        for i, (at, rel, target) in enumerate(sites):
            changed = sites[:]
            changed[i] = (at, rel, 1 if target != 1 else 2)
            with self.subTest(rebound=at):
                reject(sites=changed)
        for offset in (2, 23, 27, 65, 195, 0x2c7, 0x3ca, 0x427, 0x452, 0x45b,
                       0x45c, 0x6e4, 0x8f8, 0xedf, 0xee0, 0x1000, 0x14d8, 0x1725, 0x1730,
                       0x176d, 0x17f4, 0x17f8, 0x1828, 0x199e, 0x19b0, 0x1bec, 0x1c73):
            changed = bytearray(options["body"])
            changed[offset] ^= 1
            with self.subTest(code=offset):
                reject(body=changed)
        reject(frame=2)
        reject(group="OTHER")
        reject(width=7285)
        reject(exports=options["exports"][1:])
        reject(externals=options["externals"][::-1])
        reject(sites=sites[:-1])
        reject(sites=[sites[1], sites[0], *sites[2:]])
        reject(sites=sites[:-1] + [(0x1c6e, True, None)])
        for at in (0xee0, 0x1000, 0x14d8, 0x17f8, 0x1c6c):
            reject(exports=[(offset + (at == offset), name) for offset, name in options["exports"]])
        reject(body=options["body"][:0x45c], sites=sites[:30],
               exports=[row for row in options["exports"] if row[0] < 0x45c])

    def test_creative_midi_layers_notes_and_controllers(self):
        _, code, fields, labels, _ = self.midieng_fixture()
        notes = [row for row in fields if 0x45c <= row[0] < 0x1725]
        self.assertEqual(len(notes), 120)
        for at, _, symbol, add in notes:
            changed = bytearray(code)
            changed[at] ^= 1
            with self.subTest(symbol=symbol, at=at), self.assertRaisesRegex(ValueError, "port operands"):
                audio_layout.port_ranges("MIDIENG", changed, fields, labels)
        for at in (0x7ce, 0x1342, 0x13cc, 0x1467, 0x16f4, 0x170b, 0x1c5c):
            changed = bytearray(code)
            changed[at + 1] ^= 1
            with self.subTest(callback=at), self.assertRaisesRegex(ValueError, "indirect call"):
                audio_layout.port_ranges("MIDIENG", changed, fields, labels)

        # A valid code address in the wrong case must fail even if its
        # absolute operand and the corresponding relocation agree.
        for at in (0x172c, 0x1734, 0x1774, 0x17f4):
            changed = bytearray(code)
            struct.pack_into("<I", changed, at, 0x1540)
            rebound = [(i, rel, sym, 0x1540 if i == at else add) for i, rel, sym, add in fields]
            with self.subTest(case=at), self.assertRaisesRegex(ValueError, "controller operands"):
                audio_layout.port_ranges("MIDIENG", changed, rebound, labels)
        for at in (0x1725, 0x176d):
            index = next(i for i, row in enumerate(fields) if row[0] == at)
            swapped = fields[:]
            swapped[index:index + 2] = swapped[index:index + 2][::-1]
            with self.subTest(base=at), self.assertRaisesRegex(ValueError, "switch fixups"):
                audio_layout.port_ranges("MIDIENG", code, swapped, labels)

    def test_creative_midi_selector_fields_keep_their_order_and_extent(self):
        _, code, fields, labels, options = self.midieng_fixture()
        selector = [row for row in fields if 0x17f8 <= row[0] < 0x19b0]
        self.assertEqual([row[3] for row in selector], [20, 18, 16, 0, 292, 16, 0, 18, 292, 16, 0])
        self.assertEqual([at for at, _, _ in options["sites"][197:208]],
                         [0x1828, 0x1839, 0x1846, 0x184d, 0x187c, 0x18d2, 0x18d9,
                          0x192b, 0x1940, 0x1997, 0x199e])
        swapped = fields[:]
        first = swapped.index(selector[0])
        swapped[first:first + 2] = selector[1::-1]
        for bad in (swapped, fields + [(0x17f7, False, "_awe32Scratch", 0)],
                    fields + [(0x19af, False, "_awe32Scratch", 0)]):
            with self.assertRaisesRegex(ValueError, "selector operands"):
                audio_layout.port_ranges("MIDIENG", code, bad, labels)

    def test_creative_midi_event_operands_and_callbacks(self):
        original, code, fields, labels, options = self.midieng_fixture()
        events = [row for row in fields if row[0] >= 0x19b0]
        self.assertEqual([at for at, _, _ in options["sites"][208:]],
                         [0x19e0, 0x19e7, 0x1a2d, 0x1a65, 0x1a6d, 0x1a82, 0x1a9c, 0x1ac2,
                          0x1afa, 0x1b0c, 0x1b1e, 0x1b2f, 0x1b3f, 0x1bb2, 0x1bd1,
                          0x1c17, 0x1c53, 0x1c5e, 0x1c6e])
        for at, _, symbol, add in events:
            changed = bytearray(code)
            changed[at] ^= 1
            with self.subTest(addend=add, at=at), self.assertRaisesRegex(ValueError, "port operands"):
                audio_layout.port_ranges("MIDIENG", changed, fields, labels)
        swapped = fields[:]
        first = swapped.index(events[0])
        swapped[first:first + 2] = events[1::-1]
        for bad in (swapped, fields + [(0x1c73, False, "@segment:_DATA", 0)]):
            with self.assertRaisesRegex(ValueError, "event operands"):
                audio_layout.port_ranges("MIDIENG", code, bad, labels)
        data, refs, _, _ = audio_layout.link.read_section(original, 2)
        audio_layout.check_sysex_handlers(data, refs)
        for at in (0x570, 0x588):
            changed = bytearray(data)
            changed[at] ^= 1
            with self.subTest(callback=at), self.assertRaisesRegex(ValueError, "SysEx handlers"):
                audio_layout.check_sysex_handlers(changed, refs)
        for bad in (refs[:1], refs[::-1], refs + refs[:1]):
            with self.assertRaisesRegex(ValueError, "SysEx handlers"):
                audio_layout.check_sysex_handlers(data, bad)

    def hardware_fixture(self):
        row = conventional.audio_layout_rows(partial=True)["HARDWARE"]
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        code, fields, labels, _ = audio_layout.link.read_section(original, 1)
        externals = ["_awe32BaseAddx", "_awe32DramSize", "_awe32NumG", "_awe32GChannel",
                     "_awe32Scratch", "AWE32REGW", "AWE32REGDW", "AWE32REGRW"]
        sites = [(at, rel, None if sym == "@segment:_DATA" else externals.index(sym) + 1)
                 for at, rel, sym, _ in fields]
        options = dict(body=code, sites=sites, externals=externals, exports=labels[::-1])
        return original, code, fields, labels, options

    def test_creative_hardware_section(self):
        self.assertNotIn("HARDWARE", conventional.TRIAL_MODULES)
        self.assertIn("HARDWARE", conventional.TRIAL_INPUTS)
        original, code, fields, labels, options = self.hardware_fixture()
        self.assertEqual(audio_layout.port_ranges("HARDWARE", code, fields, labels), ((0, 2660),))
        self.assertEqual([at for at, _ in labels], [0, 8, 0x8a8, 0x9f0, 0xa5c])
        self.assertEqual(len(fields), 154)
        self.assertEqual(sum(rel for _, rel, _, _ in fields), 111)
        self.assertEqual([add for _, _, sym, add in fields if sym == "@segment:_DATA"],
                         [0] + [4] * 8 + [260] * 8 + [516])
        setup = [target for at, _, target in options["sites"] if 0x590 <= at < 0x6bc]
        self.assertEqual(setup, [6, 7, 7, 7, 7, 7] * 2 + [1, 7, 7])
        obj = self.port_fragment(**options)
        placed = audio_layout.port_section("HARDWARE", original, obj)
        self.assertEqual(placed, (code, fields, labels))

    def test_creative_hardware_rejects_changed_bindings_and_calls(self):
        original, code, fields, labels, options = self.hardware_fixture()
        for offset in (0x24, 0x333, 0x6bb, 0x791, 0x8e6, 0x8fa, 0xa50):
            changed = bytearray(code)
            changed[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError, "HARDWARE"):
                audio_layout.port_ranges("HARDWARE", changed, fields, labels)
        sites = options["sites"]
        for at, rel, target in ((2, False, 1), (0x65, True, 6), (0x2b8, True, None),
                                (0x5a1, False, 6), (0x63a, True, 1), (0x925, False, 4)):
            rebound = [(at, rel, target) if row[0] == at else row for row in sites]
            with self.subTest(at=at), self.assertRaisesRegex(ValueError, "HARDWARE"):
                audio_layout.port_section("HARDWARE", original, self.port_fragment(
                    **(options | dict(sites=rebound))))
        for offset in (0x355, 0x42d, 0x674, 0x95a, 0x9e6, 0xa5e):
            changed = bytearray(code)
            changed[offset] ^= 1
            with self.subTest(addend_or_code=offset), self.assertRaisesRegex(ValueError, "HARDWARE"):
                audio_layout.port_section("HARDWARE", original, self.port_fragment(
                    **(options | dict(body=changed))))
        for change in (dict(frame=2), dict(exports=labels[1:]), dict(sites=sites[:-1]),
                       dict(sites=sites[::-1]), dict(externals=options["externals"][::-1])):
            with self.subTest(change=next(iter(change))), self.assertRaisesRegex(ValueError, "HARDWARE"):
                audio_layout.port_section("HARDWARE", original, self.port_fragment(**(options | change)))

    def test_note_entry_and_vibrato_dispatch(self):
        self.assertIn("GF1NOTE", conventional.audio_layout_rows())
        self.assertIn("GF1NOTE", conventional.TRIAL_MODULES)
        self.assertIn("GF1NOTE", conventional.TRIAL_INPUTS)
        row = conventional.audio_layout_rows()["GF1NOTE"]
        self.assertIn("GF1NOTE", conventional.BASE_MODULES)
        self.assertNotIn("GF1NOTE", audio_layout.EXACT_ONLY)
        for mact in (False, True):
            with self.subTest(mact=mact):
                scope = conventional.expected_scope(mact=mact)["modules"]["GF1NOTE"]
                self.assertEqual(scope, dict(start=row["address"], bytes=9252, data_bytes=16,
                                             sites=282, wmake=True))
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        code, fields, labels, _ = audio_layout.link.read_section(original, 1)
        self.assertEqual(audio_layout.code_data("GF1NOTE", code, fields, labels), (0x854, 0x864))
        for offset in (0x858, 0x8c4, 0x8c8):
            changed = bytearray(code)
            changed[offset] ^= 1
            with self.assertRaisesRegex(ValueError, "vibrato dispatch"):
                audio_layout.code_data("GF1NOTE", changed, fields, labels)
        with self.assertRaisesRegex(ValueError, "vibrato dispatch"):
            audio_layout.code_data("GF1NOTE", code, [f for f in fields if f[0] != 0x854], labels)
        self.assertIn((0x10c4, "gf1_midi_note_on_"), labels)
        self.assertEqual(len(fields), 522)

    def test_note_qualifies_the_complete_compiler_object(self):
        name = "GF1NOTE"
        row = conventional.audio_layout_rows()[name]
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        self.assertIs(audio_layout.qualify(name, original, original), original)
        expected = omf_contributions.contributions(
            name, original, empty_suffix=audio_layout.far_suffix(name))
        fields = expected[-1]
        self.assertEqual(len(fields), 522)
        self.assertEqual(sum(0x10c4 <= f.offset < 0x174c for f in fields), 93)
        for altered in ([replace(fields[0], offset=fields[0].offset + 1), *fields[1:]],
                        [*reversed(fields)]):
            with patch.object(omf_contributions, "contributions",
                              side_effect=[expected, (*expected[:-1], altered)]):
                with self.assertRaisesRegex(ValueError, "GF1NOTE fixups differ"):
                    audio_layout.qualify(name, original, original)
        # Even one reversed stack slot in note-on now fails full qualification.
        parts = expected[0]
        code = bytearray(parts[0]["data"])
        code[0x10c4 + 0x71] ^= 0x20
        changed = ([parts[0] | {"data": code}, *parts[1:]], *expected[1:])
        with patch.object(omf_contributions, "contributions", side_effect=[expected, changed]):
            with self.assertRaisesRegex(ValueError, "GF1NOTE sections differ"):
                audio_layout.qualify(name, original, original)

    def test_note_inline_charges(self):
        src = conventional.sources()
        self.assertNotIn("entry_rate", conventional.helpers(src))
        code = src["AUDIO/GF1NOTE.C"].replace("entry_rate = value [ebx]", "entry_rate = value [eax]")
        with self.assertRaisesRegex(ValueError, "Unmeasured inline assembly"):
            conventional.helpers(src | {"AUDIO/GF1NOTE.C": code})
        ledger = json.loads(conventional.LEDGER.read_bytes())
        sites = ledger["modules"]["GF1NOTE"]
        self.assertEqual(len(sites), 38)
        self.assertEqual(sum(key == "save_flags" for _, key in sites), 18)
        self.assertEqual([s for s in sites if 0x10c4 <= s[0] < 0x174c],
                         [[0x111b, "save_flags"], [0x1740, "restore_flags"]])
        self.assertEqual(conventional.read_measurements(ledger, src)["GF1NOTE"],
                         dict(bytes=9252, compiler=9158, assembly=0,
                              data_bytes=16, inline=94, expansions=38))
        sites.remove([0x111b, "save_flags"])
        with self.assertRaisesRegex(ValueError, "helper in gf1_midi_note_on_"):
            conventional.read_measurements(ledger, src)

    def test_patch_loader_is_present_only_in_the_exact_source_profile(self):
        self.assertNotIn("GF1PATCH", conventional.audio_layout_rows())
        for name in ("GF1FRAME", "GF1PATCH"):
            self.assertNotIn(name, conventional.TRIAL_MODULES)
            self.assertIn(name, conventional.TRIAL_INPUTS)
            self.assertIn(name, conventional.BASE_INPUTS)
        ledger = json.loads(conventional.LEDGER.read_bytes())
        self.assertEqual(ledger["modules"]["GF1PATCH"],
                         [[0x58a, "save_flags"], [0x5fa, "restore_flags"]])
        result = conventional.read_measurements(ledger)
        self.assertNotIn("GF1FRAME", result)
        self.assertEqual(result["GF1PATCH"],
                         dict(bytes=1555, compiler=1505, guarded=45, assembly=0,
                              data_bytes=0, inline=5, expansions=2))

    def test_gravis_frame_object_requires_matching_mov_pairs(self):
        # Test the OMF contract without TASM. The full build independently
        # assembles the real register sequences and checks all 15 accesses.
        def loads(slot, count):
            return struct.pack("BBb", 0x8b, 0x45, -slot) * count

        raw = loads(0x3c, 15) + loads(0x34, 15)
        exports = [(0, "patch_compiled"), (45, "patch_original")]
        fixture = dict(body=raw, sites=[], externals=[], exports=exports)

        def read(**changes):
            return audio_layout.frame_pairs(self.port_fragment(**(fixture | changes)))

        rows = read()
        self.assertEqual({k: len(v) for k, v in rows.items()}, {"GF1PATCH": 15})
        for offset in range(len(raw)):
            changed = bytearray(raw)
            changed[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError, "frame pair"):
                read(body=changed)
        for change in (dict(exports=exports[1:]), dict(body=raw + b" "),
                       dict(body=raw[:-1]), dict(externals=["spurious"]),
                       dict(sites=[(2, False, 0)])):
            with self.subTest(change=next(iter(change))), self.assertRaises(ValueError):
                read(**change)

    def test_gravis_checks_all_fields_before_accepting_frame_instructions(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        members = dict(link_libraries.members(archive.read_bytes()))
        rows = conventional.audio_layout_rows(partial=True)
        name, count = "GF1PATCH", 23
        layout = audio_layout.FRAMES[name]
        original = members[rows[name]["member"]]
        expected = omf_contributions.contributions(
            name, original, empty_suffix=audio_layout.far_suffix(name))
        fields = expected[-1]
        self.assertEqual(len(fields), layout.fields)
        self.assertEqual(sum(layout.start <= f.offset < layout.end for f in fields), count)
        self.assertTrue(all(f.offset + f.width <= at or f.offset >= at + 3
                            for f in fields for at in layout.sites))
        for altered in ([replace(fields[0], offset=fields[0].offset + 1), *fields[1:]],
                        [*reversed(fields)]):
            with patch.object(omf_contributions, "contributions",
                              side_effect=[expected, (*expected[:-1], altered)]):
                with self.assertRaisesRegex(ValueError, "ordered fields differ"):
                    audio_layout.guarded_section(name, original, original, b"")
        # A raw original is never a substitute for the paired compiler form.
        with patch.object(audio_layout, "frame_pairs",
                          return_value={name: [(layout.sites[0], b"", b"")]}):
            with self.assertRaisesRegex(ValueError, "compiler instruction"):
                audio_layout.guarded_section(name, original, original, b"")

    def creative_port_fixture(self, name, externals):
        row = conventional.audio_layout_rows(partial=True)[name]
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        original = dict(link_libraries.members(archive.read_bytes()))[row["member"]]
        code, fields, labels, _ = audio_layout.link.read_section(original, 1)
        targets = {sym: i for i, sym in enumerate(externals, 1)}
        targets.update({"@segment:_DATA": None, "@segment:_TEXT": 0})
        sites = [(at, rel, targets[sym]) for at, rel, sym, _ in fields]
        options = dict(body=code, sites=sites, externals=externals, exports=labels[::-1])
        return original, code, fields, labels, options

    def nrpn_fixture(self):
        externals = ["_awe32Scratch", "_awe32NRPNChannel", "_awe32SFont",
                     "_awe32MIDIChannel", "_awe32NumG", "_awe32GChannel",
                     "AWE32REGW", "AWE32REGRW"]
        return self.creative_port_fixture("NRPN", externals)

    def test_creative_nrpn_complete_code_and_dispatch(self):
        self.assertNotIn("NRPN", conventional.TRIAL_MODULES)
        self.assertIn("NRPN", conventional.TRIAL_INPUTS)
        original, code, fields, labels, options = self.nrpn_fixture()
        self.assertEqual(len(code), 2808)
        ranges = audio_layout.port_ranges("NRPN", code, fields, labels)
        self.assertEqual(ranges, ((0, 0x1fb), (0x284, 0x464), (0x4b8, 0xaf8)))
        self.assertEqual(sum(end - start for start, end in ranges), 2587)
        self.assertEqual(len(fields), 149)
        self.assertEqual(sum(relative for _, relative, _, _ in fields), 19)
        self.assertEqual(sum(sym == "@segment:_TEXT" for _, _, sym, _ in fields), 60)
        obj = self.port_fragment(**options)
        self.assertEqual(audio_layout.port_section("NRPN", original, obj), (code, fields, labels))

    def test_creative_nrpn_rejects_changed_callbacks_branches_and_operands(self):
        original, code, fields, labels, options = self.nrpn_fixture()
        for offset in (8, 14, 24, 34, 0x347, 0x38f, 0x391, 0x5d0, 0x9be, 0x9c0, 0xae7):
            changed = bytearray(code)
            changed[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError, "NRPN"):
                audio_layout.port_ranges("NRPN", changed, fields, labels)
        sites = options["sites"]
        for target in (None, 0, *range(1, 9)):
            index = next(i for i, site in enumerate(sites) if site[2] == target)
            at, rel, _ = sites[index]
            rebound = sites.copy()
            rebound[index] = (at, rel, None if target is not None else 0)
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "NRPN"):
                audio_layout.port_section("NRPN", original, self.port_fragment(
                    **(options | dict(sites=rebound))))
        for change in (dict(frame=2), dict(exports=labels[:-1]), dict(sites=sites[::-1]),
                       dict(externals=options["externals"][::-1])):
            with self.subTest(change=next(iter(change))), self.assertRaisesRegex(ValueError, "NRPN"):
                audio_layout.port_section("NRPN", original, self.port_fragment(**(options | change)))

    def sbkload_fixture(self):
        externals = ["_awe32DramSize", "_awe32Scratch", "_awe32GChannel", "_awe32NumG",
                     "AWE32REGRDW", "AWE32REGW", "___awe32AllocGChannel", "AWE32REGDW"]
        return self.creative_port_fixture("SBKLOAD", externals)

    def test_creative_sbkload_complete_code_and_dispatch(self):
        self.assertNotIn("SBKLOAD", conventional.TRIAL_MODULES)
        self.assertIn("SBKLOAD", conventional.TRIAL_INPUTS)
        original, code, fields, labels, options = self.sbkload_fixture()
        self.assertEqual((len(code), len(fields), len(labels)), (4884, 149, 15))
        ranges = audio_layout.port_ranges("SBKLOAD", code, fields, labels)
        self.assertEqual(ranges, ((0, 0x32b), (0x3b4, 0x1314)))
        self.assertEqual(sum(end - start for start, end in ranges), 4747)
        self.assertEqual(sum(relative for _, relative, _, _ in fields), 26)
        self.assertEqual(sum(sym == "@segment:_TEXT" for _, _, sym, _ in fields), 35)
        obj = self.port_fragment(**options)
        self.assertEqual(audio_layout.port_section("SBKLOAD", original, obj), (code, fields, labels))

    def test_creative_sbkload_rejects_changed_calls_bindings_and_storage(self):
        original, code, fields, labels, options = self.sbkload_fixture()
        calls = (0x185, 0x56e, 0x57c, 0x613, 0x641, 0x8dd, 0x9d0, 0xced, 0xf68, 0xf84,
                 0x100b, 0x1029, 0x114b)
        for offset in calls:
            changed = bytearray(code)
            changed[offset + 1] ^= 1
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError, "SBKLOAD"):
                audio_layout.port_ranges("SBKLOAD", changed, fields, labels)
        sites = options["sites"]
        for target in (None, 0, *range(1, 9)):
            index = next(i for i, site in enumerate(sites) if site[2] == target)
            at, rel, _ = sites[index]
            rebound = sites.copy()
            rebound[index] = (at, rel, None if target is not None else 0)
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "SBKLOAD"):
                audio_layout.port_section("SBKLOAD", original, self.port_fragment(
                    **(options | dict(sites=rebound))))
        # Move the bank directory store and its encoded addend together.
        changed = bytearray(code)
        moved = fields.copy()
        index = next(i for i, item in enumerate(moved) if item[3] == 0x124)
        at, rel, symbol, add = moved[index]
        struct.pack_into("<I", changed, at, add + 4)
        moved[index] = at, rel, symbol, add + 4
        with self.assertRaisesRegex(ValueError, "SBKLOAD operands"):
            audio_layout.port_ranges("SBKLOAD", changed, moved, labels)
        for change in (dict(frame=2), dict(exports=labels[:-1]), dict(sites=sites[::-1]),
                       dict(externals=options["externals"][::-1])):
            with self.subTest(change=next(iter(change))), self.assertRaisesRegex(ValueError, "SBKLOAD"):
                audio_layout.port_section("SBKLOAD", original, self.port_fragment(**(options | change)))

    def test_creative_switch_tables_are_data(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        members = dict(link_libraries.members(archive.read_bytes()))
        for name, size in (("midieng.c", 186), ("nrpn.c", 221), ("sbkload.c", 137)):
            code, fields, labels, _ = audio_layout.link.read_section(members[name], 1)
            self.assertEqual(audio_layout.awe_switch_data(name, code, fields, labels), size)
            for operand, compare, _ in audio_layout.AWE_SWITCHES[name]:
                start = operand + 4
                table = (start + 3) & ~3
                for pos in (compare + 3, compare + 4, operand - 1, operand, start, table):
                    changed = bytearray(code)
                    changed[pos] ^= 1
                    with self.subTest(name=name, pos=pos), self.assertRaises(ValueError):
                        audio_layout.awe_switch_data(name, changed, fields, labels)
                for bad in ([r for r in fields if r[0] != table],
                            [*fields, (table - 1, False, "@segment:_TEXT", 0)]):
                    with self.assertRaisesRegex(ValueError, "switch fixups"):
                        audio_layout.awe_switch_data(name, code, bad, labels)
                with self.assertRaisesRegex(ValueError, "dispatch"):
                    audio_layout.awe_switch_data(name, code, fields, [*labels, (table, "entry")])
                changed = bytearray(code)
                struct.pack_into("<I", changed, table, table)
                refs = [(i, rel, sym, table if i == table else value)
                        for i, rel, sym, value in fields]
                with self.assertRaisesRegex(ValueError, "target in data"):
                    audio_layout.awe_switch_data(name, changed, refs, labels)

    def test_marker_ledger_and_disjoint_coverage(self):
        ledger = json.loads(conventional.LEDGER.read_bytes())
        result = conventional.read_measurements(ledger)
        self.assertEqual(sum(r["expansions"] for r in result.values()), 287)
        self.assertEqual(sum(r["data_bytes"] for r in result.values()), 97)
        self.assertEqual(result["MIDIENG"], {"bytes": 7098, "compiler": 0, "assembly": 7098,
                                             "data_bytes": 0, "inline": 0, "expansions": 0})
        self.assertEqual(result["HARDWARE"], {"bytes": 2660, "compiler": 0, "assembly": 2660,
                                              "data_bytes": 0, "inline": 0, "expansions": 0})
        self.assertEqual(result["NRPN"], {"bytes": 2587, "compiler": 0, "assembly": 2587,
                                          "data_bytes": 0, "inline": 0, "expansions": 0})
        self.assertEqual(result["SBKLOAD"], {"bytes": 4747, "compiler": 0, "assembly": 4747,
                                             "data_bytes": 0, "inline": 0, "expansions": 0})
        old = {key: 0 for _, key in restoration_coverage.LABELS}
        scale = {"0x82aa4": {"member": "scale", "bytes": 350, "data_bytes": 0,
                            "compiler": 350, "inline": 0, "assembly": 0}}
        old.update(whole_code_bearing_bytes=113094, standalone_code_bearing_bytes=0,
                   pinned_object_code_bytes_unattributed=113094, runtime_sections={},
                   watcom100b_runtime_sections=scale)
        new = conventional.coverage(old, result)
        self.assertEqual(restoration_coverage.counts(new), (92658, 45, 963, 19428, 0, 0))
        self.assertEqual(new["runtime_sections"], scale)
        self.assertNotIn("watcom100b_runtime_sections", new)
        self.assertEqual(old["pinned_object_code_bytes_unattributed"], 113094)
        self.assertEqual(old["runtime_sections"], {})
        loader = result["GF1PATCH"]
        overstated = loader | {"guarded": 0, "compiler": loader["compiler"] + loader["guarded"]}
        with self.assertRaisesRegex(ValueError, "Inconsistent library counts"):
            conventional.coverage(old, result | {"GF1PATCH": overstated})
        for invalid in ({"watcom100b_runtime_sections": {}}, {"runtime_sections": scale}):
            with self.assertRaisesRegex(ValueError, "Watcom 10.0b"):
                conventional.coverage(old | invalid, result)
        with self.assertRaises(ValueError):
            conventional.coverage(new, result)
        ledger["modules"]["IRQ"][0][0] += 1
        with self.assertRaisesRegex(ValueError, "bytes differ"):
            conventional.read_measurements(ledger)

    def test_deny_overlapping_or_relocated_helpers(self):
        insn = b"\x9c\x58\xfa"
        for sites, refs in (([(0, "d"), (1, "d")], []), ([(0, "d")], [(1,)])):
            with self.assertRaises(ValueError):
                conventional.inline_total(insn * 2, refs, sites, {"d": insn})

    def test_map_symbols_are_scoped_to_provider(self):
        text = """|   Memory Map   |
Module: x.obj(X.C)
0001:00000010s _state
0001:00000011  load_
Module: y.obj(Y.C)
0001:00000012s _state
|   Module Segments   |
X.C         _TEXT CODE 0001:00000010  ! 00000002
Y.C         _TEXT CODE 0001:00000012  ! 00000001
"""
        spans, names, exported = conventional.parse_map(text)
        self.assertEqual(names["x.obj"]["_state"], [1, 16])
        self.assertEqual(names["y.obj"]["_state"], [1, 18])
        self.assertEqual(spans["y.obj"]["_TEXT"], ("CODE", 1, 18, 1))
        self.assertEqual(exported, {"load_": [1, 17]})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            conventional.parse_map(text.replace("12s _state", "12  load_"))

    def test_linker_startup_symbols_exclude_stack_alignment(self):
        text = r"""|   Segments   |
_BSS     BSS       DGROUP   0003:0000de60   001d676c
BSS32    BSS       DGROUP   0003:001e45cc   00000000
STACK    STACK     DGROUP   0003:001e45d0   00001000
|   Memory Map   |
Module: crt\cstrt386.obj(CSTRT386.ASM)
0001:0003ba84  _cstart_
|   Module Segments   |
"""
        _, _, names = conventional.parse_map(text)
        self.assertEqual(names["_edata"], [3, 0xde60])
        self.assertEqual(names["_end"], [3, 0x1e45cc])
        with self.assertRaisesRegex(ValueError, "DGROUP _BSS"):
            conventional.parse_map(text.replace("_BSS", "OTHER"))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            conventional.parse_map(text.replace("_cstart_", "_cstart_\n0003:001e45d0  _end"))

    def test_runtime_symbols_have_one_native_provider(self):
        rows = conventional.runtime_rows()
        self.assertEqual(set(rows), {name.upper() for name in runtime_layout.MEMBERS})
        self.assertEqual(len(conventional.TRIAL_MODULES), len(set(conventional.TRIAL_MODULES)))
        self.assertEqual(rows["FMEMCPY"]["address"], "0x61987")
        self.assertEqual(rows["STRCPY"]["address"], "0x61e18")
        self.assertEqual(rows["CSTRT386"]["section"], 1)
        native = conventional.expected_scope()["modules"]
        for second in ("0x62a66", "0x62682"):
            self.assertNotIn(second, [row["start"] for row in native.values()])
        self.assertEqual(native["CSTRT386"], {"start": "0x5fe60", "wmake": True,
                                             "begtext_size": 16, "bytes": 607,
                                             "data_bytes": 136, "sites": 31})
        recipe = conventional.sources()["TRIAL.RSP"].splitlines()
        self.assertFalse(set(conventional.RUNTIME_DATA) & set(native))
        self.assertIn("IOB", conventional.RUNTIME_DATA)
        self.assertEqual(native["ENTERDB"], {"start": "0x88d5d", "wmake": True,
                                            "bytes": 32, "data_bytes": 6, "sites": 1})
        for name, size, sites in (("GROWNEAR", 1448, 33), ("SBRK386", 403, 12)):
            self.assertTrue(native[name]["wmake"])
            self.assertEqual((native[name]["bytes"], native[name]["sites"]), (size, sites))
        for name in ("ITOA", "LTOA"):
            self.assertEqual((native[name]["bytes"], native[name]["data_bytes"]), (101, 37))
            self.assertTrue(native[name]["wmake"])
        self.assertTrue(set(conventional.RUNTIME_DATA) <= set(conventional.BASE_INPUTS))
        self.assertTrue(set(conventional.RUNTIME_DATA) <= set(conventional.TRIAL_INPUTS))
        self.assertFalse(set(conventional.RUNTIME_SUPPORT) & set(native))
        self.assertEqual(set(conventional.RUNTIME_INPUTS), {n.upper() for n in runtime_layout.SOURCES})
        self.assertTrue(set(conventional.RUNTIME_INPUTS) <= set(conventional.BASE_INPUTS))
        self.assertTrue(set(conventional.RUNTIME_INPUTS) <= set(conventional.TRIAL_INPUTS))
        for name in (*rows, *conventional.RUNTIME_DATA, *conventional.RUNTIME_SUPPORT):
            option = "file " + str(PureWindowsPath(conventional.object_path(name))).lower()
            self.assertEqual(recipe.count(option), 1)
        aliases = {"alias " + alias + "=" + canonical
                   for pairs in runtime_layout.ALIASES.values() for canonical, alias in pairs}
        aliases.update("alias " + a + "=" + b for a, b in game_layout.ALIASES.items())
        self.assertEqual({s for s in recipe if s.startswith("alias ")}, aliases)
        with self.assertRaisesRegex(ValueError, "diagnostic"):
            conventional.parse_map("Warning! W1027: redefinition of _nmsize_ ignored")

    def test_shared_runtime_instructions_with_or_without_wasm(self):
        base = conventional.sources(mact=False)
        full = conventional.sources()
        self.assertNotIn("CRT/RTSEG.INC", base)
        self.assertIn("CRT/RTSEG.INC", full)
        host = conventional.expected_scope(mact=False)["modules"]
        native = conventional.expected_scope()["modules"]
        recipe = full["CRT/MAKEFILE"]
        self.assertIn("$(WASM) -zq -3r -fo=$@ $*.asm", recipe)
        for member, bodies in conventional.WASM_SHARED.items():
            file = "CRT/" + member.upper() + ".ASM"
            for body in bodies:
                shared = "CRT/" + body.upper()
                self.assertEqual(base[shared], full[shared])
                self.assertIn(f'%include "{body}"', base[file])
                self.assertIn(f"include {body}", full[file])
            deps = " ".join(bodies)
            if member in ("inirt386", "stk386", "clockxib"):
                deps += " rtseg.inc"
            self.assertIn(f"{member}.obj : {member}.asm {deps}", recipe.splitlines())
            self.assertIn(member, conventional.host_assembly(False))
            self.assertNotIn(member, conventional.host_assembly(True))
            self.assertTrue(native[member.upper()]["wmake"])
            self.assertEqual(host[member.upper()], dict(native[member.upper()], wmake=False))

    def test_rasterizer_uses_wasm_only_with_the_full_kit(self):
        full, base = conventional.sources(), conventional.sources(mact=False)
        self.assertIn("A.ASM", full)
        self.assertNotIn("RASTER.ASM", full)
        self.assertIn("RASTER.ASM", base)
        self.assertNotIn("A.ASM", base)
        self.assertIn(r"$(WASM) -zq -nm=D:\BLDRA\a.asm -fo=$@ a.asm", full["MAKEFILE"])
        for mact in (True, False):
            row = conventional.expected_scope(mact=mact)["modules"]["RASTER"]
            self.assertEqual(row, {"start": "0x300000", "bytes": 6995, "sites": 483, "wmake": mact})

    def test_watcom_runtime_objects_require_complete_archive_identity(self):
        directory = conventional.INPUTS / "watcom/LIB386"
        members = dict(link_libraries.members((directory / "DOS/CLIB3R.LIB").read_bytes()))
        members.update({k: b for k, b in link_libraries.members((directory / "MATH387R.LIB").read_bytes())
                        if k in runtime_layout.MATH_MEMBERS or k in runtime_layout.MATH_DATA})
        self.assertEqual(len(conventional.WCC_RUNTIME), 131)
        self.assertTrue({"enable", "disable", "inp", "inpw", "outp", "outpw", "istable"}
                        <= conventional.WCC_RUNTIME)
        for name in (*conventional.WASM_RUNTIME, *sorted(conventional.WCC_RUNTIME)):
            with self.subTest(member=name):
                obj = members[name]
                conventional.qualify_runtime(name, obj, obj, wasm=True)
                # Change only the module name and its checksum. A comparison
                # limited to sections, symbols and fixups would accept this.
                renamed = bytearray(obj)
                renamed[4] ^= 32
                end = 3 + int.from_bytes(renamed[1:3], "little")
                renamed[end - 1] = -sum(renamed[:end - 1]) & 255
                with self.assertRaisesRegex(ValueError, "complete runtime member"):
                    conventional.qualify_runtime(name, obj, bytes(renamed), wasm=True)

    def test_wasm_preserves_dosinite_gate_selector_record(self):
        path = conventional.INPUTS / "watcom/LIB386/MATH387R.LIB"
        obj = dict(link_libraries.members(path.read_bytes()))["dosinite"]
        # The library marks MOV CX, CS as data. Dropping this comment
        # leaves the code, declarations and ordered relocations unchanged.
        marker = bytes.fromhex("88 09 00 80 fd 73 01 0a 01 0d 01")
        self.assertEqual(obj.count(marker), 1)
        start = obj.index(marker)
        stripped = obj[:start] + obj[start + len(marker) + 1:]
        conventional.qualify_runtime("dosinite", obj, stripped, wasm=False)
        with self.assertRaisesRegex(ValueError, "WASM dosinite"):
            conventional.qualify_runtime("dosinite", obj, stripped, wasm=True)

    def test_runtime_assembly_credit_follows_the_actual_producer(self):
        sources = conventional.sources()
        native = conventional.expected_scope()["modules"]
        for member in runtime_layout.ASSEMBLY_MEMBERS:
            name = member.upper()
            self.assertIn("CRT/" + name + ".ASM", sources)
            self.assertNotIn("CRT/" + name + ".C", sources)
            self.assertEqual(native[name]["wmake"], member in conventional.WASM_RUNTIME)
        self.assertEqual(set(conventional.host_assembly(True)), {"386inite", "emu387"})
        self.assertEqual(native["CHIPD32"], {"start": "0x892b8", "wmake": True,
                                            "bytes": 1820, "sites": 7})
        self.assertEqual(native["DOSINITE"], {"start": "0x759de", "wmake": True,
                                             "bytes": 603, "sites": 36})
        self.assertTrue(native["DOSRET"]["wmake"])
        self.assertEqual(native["I64TS386"], {"start": "0x890f0", "wmake": True,
                                               "bytes": 278, "data_bytes": 176, "sites": 0})
        self.assertIn("FPOW10", conventional.RUNTIME_DATA)
        for member in runtime_layout.MATH_C:
            self.assertTrue(native[member.upper()]["wmake"])
        self.assertEqual(native["INTXA386"]["sites"], 2)
        self.assertEqual(native["EMU387"], {"start": "0x82dc4", "wmake": False,
                                           "bytes": 11138, "data_bytes": 1700, "sites": 400})
        self.assertEqual(native["386INITE"], {"start": "0x635c0", "wmake": False,
                                             "bytes": 10, "sites": 0})
        self.assertIn("option nodefaultlibs", sources["TRIAL.RSP"])
        for library in ("clib3r.lib", "emu387.lib", "math387r.lib"):
            self.assertNotIn(library, sources["TRIAL.RSP"].lower())
        for member in (*runtime_layout.DATA_ASSEMBLY, "seg386", "crwd386"):
            self.assertIn(member, conventional.host_assembly(False))
            self.assertNotIn(member, conventional.host_assembly(True))
            self.assertIn(f"{member}.obj : {member}.asm", sources["CRT/MAKEFILE"])
            if member in runtime_layout.DATA_ASSEMBLY:
                self.assertIn(member.upper(), conventional.RUNTIME_DATA)
            if member != "crwd386":
                self.assertNotIn(member.upper(), native)
        self.assertTrue(native["CRWD386"]["wmake"])
        self.assertEqual(native["CRWD386"]["bytes"], 1)
        self.assertEqual(native["HEAPEN"], {"start": "0x88860", "wmake": True,
                                            "bytes": 16, "sites": 2})
        self.assertEqual(native["TIMEUTIL"], {"start": "0x8b35e", "wmake": True,
                                              "bytes": 1095, "sites": 17})
        self.assertIn(r"C:\AUDIO\WCC386.EXE scale.c", sources["CRT/MAKEFILE"])
        self.assertEqual(native["SCALE"], {"start": "0x82aa4", "wmake": True,
                                           "bytes": 350, "sites": 13})

    def test_runtime_change_invalidates_link_only(self):
        src = conventional.sources()
        trial = json.loads(conventional.TRIAL.read_bytes())
        conventional.read_trial(trial, src)
        changed = {**src, "CRT/RTSTREAM.H": src["CRT/RTSTREAM.H"] + "\n"}
        self.assertEqual(conventional.audio_source_id(changed), conventional.audio_source_id(src))
        with self.assertRaisesRegex(ValueError, "Stale WLINK"):
            conventional.read_trial(trial, changed)
        trial["modules"]["FMEMCPY"]["start"] = "0x62a66"
        with self.assertRaisesRegex(ValueError, "extent"):
            conventional.read_trial(trial, src)
        with self.assertRaisesRegex(ValueError, "Stale Apogee"):
            conventional.read_measurements(src={**src, "AUDIO/MAKEFILE": ""})

    def test_original_sites_must_be_unambiguous(self):
        count, rows = conventional.site_counts({"a": (0x10000, 9)}, [0x10004, 0x10004])
        self.assertEqual((count, rows), (1, {"a": 1}))
        with self.assertRaisesRegex(ValueError, "splits"):
            conventional.site_counts({"a": (0x10000, 6)}, [0x10004])
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            conventional.check_disjoint([(0, 7), (6, 20)])
        with self.assertRaisesRegex(ValueError, "pinned"):
            Image(bytes(128))
        with self.assertRaisesRegex(ValueError, "LE image"):
            LinkedImage(bytes(128))

    def test_no_pass_marker_or_process_failure_rejects_build(self):
        with TemporaryDirectory() as temp:
            path = Path(temp).resolve()
            runner = path / "test.exe"
            runner.touch()
            for status in (0, 1):
                (path / "RESULT.TXT").write_text("PASS")
                environment = {"DEER_STAGE_TIMEOUT": "900"} if status else {}

                def invoke(command, **kwargs):
                    self.assertEqual(kwargs["timeout"], 900 if status else 240)
                    self.assertIn("-noconsole", command)
                    self.assertTrue(Path(command[2]).is_absolute())
                    self.assertEqual(kwargs["env"]["SDL_VIDEODRIVER"], "dummy")
                    self.assertFalse((path / "RESULT.TXT").exists())
                    if status:
                        (path / "RESULT.TXT").write_text("PASS")
                    return staging.subprocess.CompletedProcess(command, status)
                with patch.dict(staging.os.environ, environment, clear=True), \
                        patch.object(staging, "compiler_slot", TemporaryDirectory), \
                        patch.object(staging.subprocess, "run", invoke), \
                        self.assertRaisesRegex(ValueError, "Compiler job failed"):
                    staging.run(path, runner, [("TEST", "wmake -h")])
