"""Negative tests for full-width RGB labels, standalone images and DOS file contents."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_color_link import verify_tables
from check_controls_link import check_state
from check_replay_link import expected_recording, expected_save, verify_outputs
from check_calendar_link import PROFILES as CALENDAR
from check_texts_link import MEMBERS as TEXT
from check_files_link import MEMBERS as FILES, check_output as check_files, check_providers
from check_streams_link import MEMBERS as STREAMS, check_output
from omf_fixups import Fixup
from wlink_program import check_alignment, check_archive, run_test
from wlink_verification import compare_operands, contributions, verify_layout


class SubsystemTests(unittest.TestCase):
    def test_control_state_requires_only_minimal_scan_byte_alignment(self):
        keyboard = {"_BSS": (2, 1024, 405), "_DATA": (2, 4, 828)}
        control = {"_BSS": (2, 1432, 700), "_DATA": (2, 832, 16)}
        check_state(keyboard, control)
        for name, value in (("_BSS", (2, 1431, 700)), ("_BSS", (2, 1436, 700)),
                            ("_BSS", (2, 1432, 699)), ("_DATA", (2, 836, 16)),
                            ("_DATA", (1, 832, 16))):
            with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                check_state(keyboard, {**control, name: value})

    def test_mact_paragraph_boundary_excludes_fixups_and_hidden_code(self):
        library = {"_TEXT": (1, 16, 22)}
        driver = {"_TEXT": (1, 48, 12)}
        image = SimpleNamespace(payload=bytes(64), fixup_pages=[[]])
        check_alignment(image, library, driver, 16)
        for obj, start in ((2, 48), (1, 47), (1, 64)):
            with self.subTest(obj=obj, start=start), self.assertRaises(ValueError):
                check_alignment(image, library, {"_TEXT": (obj, start, 12)}, 16)
        image.payload = bytes(47) + b"\x90" + bytes(16)
        with self.assertRaises(ValueError):
            check_alignment(image, library, driver, 16)
        image.payload = bytes(64)
        image.fixup_pages = [[(7, 0, 41, 2)]]
        with self.assertRaises(ValueError):
            check_alignment(image, library, driver, 16)

    def test_archives_require_every_restored_member_in_link_order(self):
        for library, members, names in (
            ("rtfd.lib", FILES,
             ("iomode", "accss", "isatt", "lseek", "filelen", "tell", "qread", "close", "_clse",
              "remove", "unlnk", "ioalloc", "ftell", "fgets", "vprintf")),
            ("rttext.lib", TEXT,
             ("atoi", "atol", "itoa", "ltoa", "stricmp", "strlen", "strncmp", "strncpy", "bits", "strtok")),
            ("rtio.lib", STREAMS, ("fopen", "flushall", "fclose", "ioexit", "allocfp")),
            ("rtcal.lib", CALENDAR["calendar"],
             ("localtim", "tzset", "time", "timeutil", "gmtime", "asctime")),
            ("rtcal_e.lib", CALENDAR["calend_e"],
             ("localtim", "tzset", "time", "gtctm", "mktime", "timeutil", "gmtime", "asctime")),
        ):
            rows = [f"Module: {library}(C:\\{name}.c)" for name in names]
            text = "\nModule: clib3r.lib(fgetc)\n".join(rows)
            check_archive(text, library, members)
            for invalid in (text.replace(library, "clib3r.lib", 1), "\n".join(rows[::-1]),
                            text + "\n" + rows[0], text.replace(".c)", ".obj)", 1),
                            "\n".join(rows[:3] + rows[4:])):
                with self.subTest(text=invalid), self.assertRaises(ValueError):
                    check_archive(invalid, library, members)

    def test_file_providers_detect_runtime_substitution_and_order_changes(self):
        rows = [r"Module: fdtest.obj(C:\fdtest.c)"]
        after = {"accss": "open", "isatt": "write", "unlnk": "fopen",
                 "fgets": "fclose", "vprintf": "cstrt386"}
        for name in FILES:
            rows.append(f"Module: rtfd_e.lib(C:\\{name}.c)")
            if name in after:
                rows.append(f"Module: clib3r.lib({after[name]})")
        text = "\n".join(rows)
        check_providers(text, "rtfd_e.lib")
        for bad in (text.replace("(open)", "(close)"), text.replace("clib3r.lib", "other.lib"),
                    "\n".join(rows[:3] + rows[4:5] + rows[3:4] + rows[5:])):
            with self.subTest(text=bad), self.assertRaises(ValueError):
                check_providers(bad, "rtfd_e.lib")

    def test_descriptor_output_preserves_binary_data_and_removes_scratch(self):
        with TemporaryDirectory() as folder:
            run = Path(folder)
            data = run / "FDTEST.DAT"
            data.write_bytes(b"ab\nc\x1a\xff")
            check_files(run)
            data.write_bytes(b"ab\r\nc\x1a\xff")
            with self.assertRaises(ValueError):
                check_files(run)
            data.write_bytes(b"ab\nc\x1a\xff")
            (run / "FDTEST.TMP").touch()
            with self.assertRaises(ValueError):
                check_files(run)

    def test_stream_contents_include_eof_marker_nul_and_ff(self):
        with TemporaryDirectory() as directory:
            run = Path(directory)
            data = run / "STREAM.DAT"
            data.write_bytes(b"\x1a\0\xff")
            check_output(run)
            for contents in (b"", b"\x1a\0", b"\x1a\0\xff\0"):
                data.write_bytes(contents)
                with self.assertRaises(ValueError):
                    check_output(run)

    def test_tail_jump_requires_the_exact_declared_public(self):
        raw = b"\xe9" + bytes(4)
        fix = Fixup(1, 1, 4, 9, True, (5, 0), (2, 1), 0)
        target = "UpdateInputs_"

        def check(tails, *, opcode=b"\xe9", dest=41, section=1, addend=0, local=False):
            image = SimpleNamespace(payload=opcode + pack("<i", dest - 5), fixup_pages=[[]])
            symbols = {target: (section, 41)}
            data = opcode + pack("<i", addend)
            return compare_operands(image, symbols, {"_TEXT": (1, 0, len(raw))}, data, data,
                                    [fix], [None, target], {1: "_TEXT"}, tail_targets=tails,
                                    local_indices={1} if local else set(), private=symbols)

        self.assertEqual(check((target,)), (0, 0))
        self.assertEqual(check((), opcode=b"\xe8"), (1, 0))
        for tails in ((), (target, target), ("Other_",)):
            with self.subTest(tails=tails), self.assertRaisesRegex(ValueError, "tail"):
                check(tails)
        for kwargs in (dict(dest=42), dict(section=2), dict(dest=42, addend=1),
                       dict(local=True), dict(opcode=b"\xe8"), dict(opcode=b"\xeb")):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                check((target,), **kwargs)

    def test_relative_opcode_cannot_be_part_of_a_fixup(self):
        # A second adjacent displacement has no opcode of its own.
        raw = b"\xe8" + bytes(8)
        linked = b"\xe8" + pack("<ii", -5, -9)
        image = SimpleNamespace(payload=linked, fixup_pages=[[]])
        fixups = [Fixup(1, off, 4, 9, True, (5, 0), (2, 1), 0) for off in (1, 5)]
        with self.assertRaisesRegex(ValueError, "relative target"):
            compare_operands(image, {"back_": (1, 0)}, {"_TEXT": (1, 0, len(raw))},
                             raw, raw, fixups, [None, "back_"], {1: "_TEXT"})

    def test_rgb_offsets_are_not_truncated_to_16_bits(self):
        text = "C:\\rgb.c _BSS BSS 0002:000006a4 ! 00040c10\n"
        storage = contributions(text, "rgb.c", required={"_BSS"})["_BSS"]
        offsets = {"_RGB_Lookup": 0, "_RGB_EGATable": 262144, "_WeightBlue": 262160,
                   "_WeightGreen": 263184, "_WeightRed": 264208}
        debug = SimpleNamespace(symbol=lambda source, name, obj: 0x200000 + offsets[name])
        symbols = {name: (2, 0x6a4 + pos) for name, pos in offsets.items()}
        verify_tables(debug, symbols, storage)
        for name in offsets:
            bad = dict(symbols)
            bad[name] = (2, symbols[name][1] ^ 0x40000)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "layout"):
                verify_tables(debug, bad, storage)
        for part in ((1, 0x6a4, 265232), (2, 0x6a4, 3088), (2, 0x6a4, 265236)):
            with self.assertRaisesRegex(ValueError, "extent"):
                verify_tables(debug, symbols, part)

    def test_recording_state_must_match_release_and_linker(self):
        offsets = {"_mode": 0, "_limit": 2, "_index": 6}
        fields = (("_mode", 2), ("_limit", 4), ("_index", 4))
        debug = SimpleNamespace(symbol=lambda source, name, obj: 42 + offsets[name])
        symbols = {name: (2, 100 + pos) for name, pos in offsets.items()}
        verify_layout(debug, symbols, "record.c", (2, 100, 10), fields)
        for part in ((1, 100, 10), (2, 100, 12), (2, 104, 10)):
            with self.assertRaises(ValueError):
                verify_layout(debug, symbols, "record.c", part, fields)
        offsets["_limit"] += 2
        with self.assertRaisesRegex(ValueError, "layout"):
            verify_layout(debug, symbols, "record.c", (2, 100, 10), fields)

    def test_native_module_gaps_use_the_requested_alignment(self):
        image = SimpleNamespace(payload=bytes(96), fixup_pages=[[]])
        for gap in (0, 7, 10, 13):
            before = {"_TEXT": (1, 16, 32 - gap)}
            following = {"_TEXT": (1, 48, 8)}
            check_alignment(image, before, following, 16)
            if gap:
                with self.assertRaises(ValueError):
                    check_alignment(image, before, following, 1)
            with self.assertRaises(ValueError):
                check_alignment(image, before, {"_TEXT": (1, 64, 8)}, 16)
        with self.assertRaises(ValueError):
            check_alignment(image, before, following, 0)

    def test_private_data_targets_stay_inside_their_own_contribution(self):
        for section in ("CONST", "CONST2", "_DATA", "_BSS"):
            def check(addend=4, obj=2, target=104, relative=False):
                raw = b"\xa1" + pack("<i", addend)
                image = SimpleNamespace(payload=b"\xa1" + pack("<I", target),
                                        fixup_pages=[[(7, 0, 1, 2)]])
                fix = Fixup(1, 1, 4, 9, relative, (5, 0), (0, 2), 0)
                parts = {"_TEXT": (1, 0, 5), section: (obj, 100, 8)}
                return compare_operands(image, {}, parts, raw, raw, [fix], [None],
                                        {1: "_TEXT", 2: section})

            self.assertEqual(check(), (0, 1))
            for change in (dict(addend=-1, target=99), dict(addend=8, target=108),
                           dict(obj=1), dict(target=103), dict(relative=True)):
                with self.subTest(section=section, change=change), self.assertRaises(ValueError):
                    check(**change)

    def test_native_target_width_at_64k(self):
        raw = b"\xa1" + bytes(4)
        fix = Fixup(1, 1, 4, 9, False, (5, 0), (2, 1), 0)
        for target, width in ((65535, 0), (65536, 16)):
            image = SimpleNamespace(payload=b"\xa1" + pack("<I", target))
            args = (image, {"_field": (2, target)}, {"_TEXT": (1, 0, 5)}, raw, raw,
                    [fix], [None, "_field"], {1: "_TEXT"})
            image.fixup_pages = [[(7, width, 1, 2)]]
            self.assertEqual(compare_operands(*args), (0, 1))
            image.fixup_pages = [[(7, width ^ 16, 1, 2)]]
            with self.assertRaisesRegex(ValueError, "widths"):
                compare_operands(*args)

    def test_replay_files_include_all_bytes_and_both_slots(self):
        recording = expected_recording()
        save = expected_save()
        self.assertEqual((len(recording), len(save)), (16427, 220012))
        self.assertEqual(recording[:6], b"OBOL\x03\x00")
        self.assertEqual(save[18:22], pack("<i", 8192))
        with TemporaryDirectory() as folder, redirect_stdout(StringIO()):
            root = Path(folder)
            files = {"test.rec": recording, "save0.gam": save, "save1.gam": save}
            for name, data in files.items():
                (root / name).write_bytes(data)
            verify_outputs(root)
            for name, data in files.items():
                for bad in (data[:-1], data + b"\0", data[:16384] + b"\xff" + data[16385:]):
                    (root / name).write_bytes(bad)
                    with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                        verify_outputs(root)
                (root / name).write_bytes(data)

    def test_reject_unverified_program_before_starting_dosbox(self):
        with TemporaryDirectory() as folder, patch("wlink_program.run_dosbox_batch") as run:
            root = Path(folder)
            with self.assertRaises(KeyError):
                run_test(root, None, "numerics")
            (root / "color.exe").write_bytes(b"unverified")
            with self.assertRaisesRegex(ValueError, "Unexpected color.exe"):
                run_test(root, None, "color")
            run.assert_not_called()
