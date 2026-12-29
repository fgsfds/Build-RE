"""Check compiler orchestration, focused reuse and Markdown source ownership."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import build_c
import restoration_coverage as coverage
import restore


class ProgressTests(unittest.TestCase):
    def test_wall_return_is_part_of_the_compiled_square_root(self):
        from omf_leaf import ENGINE_MODULES, EngineFragment

        source = "src/game/angle_and_sqrt.asm"
        compiled = {source: EngineFragment(*ENGINE_MODULES["angle_and_sqrt"])}
        manifest = {"assemblies": [{"source": source}, {"source": "src/game/wall_vertex_return.asm"}]}
        root = dict(assembly=0, start=0, offset=64, size=352)
        alias = dict(assembly=1, start=0, offset=409, size=7)
        blob = bytes(64) + compiled[source].data
        asm = bytes([coverage.ASM]) * 7

        def check(pieces, data=blob, kinds=asm):
            return coverage.shared_return_kinds(manifest, {"pieces": pieces}, alias, data, compiled, kinds)

        for pieces in ([root, alias], [alias, root]):
            self.assertEqual(check(pieces), bytes([coverage.C]) * 7)
        for pieces in ([alias], [root, alias, alias], [root, alias, root],
                       [dict(root, offset=63), alias], [dict(root, size=351), alias]):
            with self.assertRaises(ValueError):
                check(pieces)
        with self.assertRaises(ValueError):
            check([root, alias], blob[:-1])
        with self.assertRaises(ValueError):
            check([root, alias], kinds=asm[:-1] + bytes([coverage.OTHER]))
        compiled.clear()
        self.assertEqual(check([alias]), asm)

    def test_audio_interrupt_enters_before_serial_pic_acknowledgement(self):
        from omf_leaf import ENGINE_MODULES, EngineExitFragment

        source = "src/game/communications_interrupts.asm"
        compiled = {source: EngineExitFragment(*ENGINE_MODULES["communications_interrupts"])}
        manifest = {"assemblies": [{"source": source}, {"source": "src/game/acknowledge_audio_interrupt.asm"}]}
        root = dict(assembly=0, start=0, offset=64, size=604)
        alias = dict(assembly=1, start=0, offset=652, size=16)
        blob = bytearray(64) + compiled[source].data
        asm = bytes([coverage.ASM]) * 16

        def check(pieces, tail=alias):
            return coverage.shared_return_kinds(manifest, {"pieces": pieces}, tail, blob, compiled, asm)

        expected = bytes([coverage.C] * 7 + [coverage.INLINE] + [coverage.C] * 8)
        for pieces in ([root, alias], [alias, root]):
            self.assertEqual(check(pieces), expected)
        for wrong in (dict(alias, start=1), dict(alias, offset=660), dict(alias, size=8)):
            with self.assertRaises(ValueError):
                check([root, wrong], wrong)
        for site in (652, 659, 660, 667):
            blob[site] ^= 1
            with self.assertRaises(ValueError):
                check([root, alias])
            blob[site] ^= 1

    def test_emitted_instructions_split_fields_and_constants(self):
        listing = """\
  1 00000000 8BC0                    start: mov eax, eax
  2 00000002 66891C45            <1>     db 0x66, 0x89, 0x1c, 0x45  ; mov [eax*2 + TABLE], bx
  3 00000006 12345678            <1>     dd TABLE
  4 0000000A FFFF                    dw -1 ; @code immediate
  5 0000000C BEEF                    dw 0xbeef
  6 0000000E 90<rep 3h>              times 3 nop
  7 00000011 66C400                  o16 les ax, [eax]
  8 00000014 0405                    db 4, 5 ; MIDI note 4
"""
        self.assertEqual(coverage.instruction_map(listing, 22),
                         bytes([coverage.ASM])*12 + bytes(5) + bytes([coverage.ASM])*3 + bytes(2))

    def test_macro_operand_comments_require_the_same_definition(self):
        listing = """\
  1                                  db 0x8b, 0xd0 ; mov edx, eax
  2                                  db 0x8b, 0xcd ; mov ecx, ebp
  1 00000000 8BD0               <1>  db 0x8b, 0xd0
  2 00000002 1122               <1>  db 0x11, 0x22
"""
        self.assertEqual(coverage.instruction_map(listing, 4), bytes([coverage.ASM])*2 + bytes(2))

    def test_annotated_word_fill_includes_both_prefixes(self):
        listing = " 16 00000000 F266AB        db 0xf2, 0x66, 0xab ; repne stosw, with the original prefix order"
        self.assertEqual(coverage.instruction_map(listing, 3),
                         bytes([coverage.ASM])*3)

    def test_listing_continuation_uses_original_directive(self):
        listing = " 1 00000000 123456-  db 1,2,3,4\n 1 00000003 04  \n 2 00000004 C3   ret\n"
        self.assertEqual(coverage.instruction_map(listing, 5), bytes(4) + bytes([coverage.ASM]))

    def test_incomplete_unknown_and_oversize_fail(self):
        for line, size in (("", 2), ("1 00000001 C3  ret", 2), ("1 00000000 C3  surprise", 1),
                           ("1 00000000 90  nop", 16)):
            with self.subTest(line=line), self.assertRaises(ValueError):
                coverage.instruction_map(line, size)

    @staticmethod
    def edition_report():
        def image(version, program, c, asm, hand=0, inline=0, wlink=0, precompiled=0):
            return dict(version=version, program=program, c=c, asm=asm, hand=hand, inline=inline,
                        wlink=wlink, precompiled=precompiled, c_data=120, other=80)

        rows = [
            image(coverage.PATCH, "LTART000.DAT", 120, 100, inline=5, wlink=40),
            image(coverage.RETAIL, "LAART000.DAT", 500, 30, 100, 25, 130, 100),
            image("shared", "75.EXE", 0, 100),
            image(coverage.RETAIL, "LTART000.DAT", 100, 30, 15, wlink=100),
            image(coverage.PATCH, "LAART000.DAT", 80, 80, 10, 5, 60),
        ]
        return dict(images=rows, totals=coverage.coverage_totals(rows))

    def test_edition_columns_sum_bytes_and_include_the_launcher_once_each(self):
        report = self.edition_report()
        self.assertEqual(report["totals"]["code"], 1400)  # 1000 + 500 minus the shared 100
        lines = coverage.progress_table(report).splitlines()
        self.assertEqual(lines[0], "| Measure | Retail 1.00 | Update (1994-11-04) |")
        expected = [("Restored C", 60, 40), ("ASM to reconstruct", 16, 56),
                    ("ASM to keep", 14, 4), ("WMAKE / WLINK", 23, 20), ("Precompiled code", 10, 0)]
        for line, (measure, retail, update) in zip(lines[2:], expected, strict=True):
            label, left, right = line.strip("|").split("|")
            self.assertEqual(label.strip(), measure)
            for cell, percentage in ((left, retail), (right, update)):
                self.assertRegex(cell.strip(), rf"^\*\*{percentage}\.000%\*\* `[█▏▎▍▌▋▊▉░]{{24}}`$")

    def test_readme_refresh_is_idempotent_and_requires_one_block(self):
        report = self.edition_report()
        text = "heading\n" + coverage.START + "\n" + coverage.END + "\nend\n"
        updated = coverage.readme_text(text, report)
        self.assertEqual(updated, coverage.readme_text(updated, report))
        self.assertTrue(updated.endswith("\nend\n"))
        with self.assertRaises(ValueError):
            coverage.readme_text(text + text, report)

    def test_progress_rejects_incomplete_duplicate_or_inconsistent_coverage(self):
        report = self.edition_report()
        rows = report["images"]
        for images in (rows[:-1], rows + [rows[2]], rows[1:] + [rows[1]], rows[:2] + rows[3:]):
            with self.subTest(images=images), self.assertRaises(ValueError):
                coverage.progress_table(dict(images=images, totals=coverage.coverage_totals(images)))
        report["totals"]["c"] += 1
        with self.assertRaises(ValueError):
            coverage.progress_table(report)

    def test_progress_bars_reserve_empty_and_full_for_exact_endpoints(self):
        for count, bar in ((0, "░" * 24), (1, "▏" + "░" * 23),
                           (999, "█" * 23 + "▉"), (1000, "█" * 24)):
            self.assertIn(f"`{bar}`", coverage.progress_cell(count, 1000))
        for count, total in ((0, 0), (-1, 10), (11, 10)):
            with self.assertRaises(ValueError):
                coverage.progress_cell(count, total)


class BatchTests(unittest.TestCase):
    def test_index_preserves_shared_aliases_and_all_placements(self):
        with patch.object(restore, "load", wraps=restore.load) as load:
            lookup = restore.context_lookup()
            row = lookup("available_stack_bytes")
            self.assertEqual(lookup(row["replacement"]["symbol"]), row)
            with self.assertRaisesRegex(ValueError, "Expected one source"):
                lookup("buffer_emit_byte")
            self.assertEqual(len(lookup("src/game/buffer_emit_byte.asm")["placements"]), 2)
            load.assert_called_once_with(restore.MANIFEST)
        text = restore.brief_context(row)
        for placement in row["placements"]:
            self.assertIn(placement["version"] + "/" + placement["program"], text)
            self.assertIn(hex(placement["file_offset"]), text)

    def test_manifest_path_resolves_shared_buffer_callback(self):
        with self.assertRaises(ValueError):
            restore.context("buffer_emit_byte")
        for stem in ("buffer_emit_byte", "campaign_buffer_emit_byte"):
            path = f"src/game/{stem}.asm"
            ctx = restore.context(path)
            self.assertEqual(ctx["assembly"], path)
            self.assertEqual(ctx["replacement"]["source"], "src/c/buffer_emit_byte.c")
            self.assertEqual([p["size"] for p in ctx["placements"]], [14, 14])

    def test_context_reports_real_four_edition_bindings(self):
        ctx = restore.context("available_stack_bytes")
        self.assertEqual(ctx["replacement"]["symbol"], "lot7p_available_stack_bytes_")
        self.assertEqual(len(ctx["placements"]), 4)
        self.assertEqual({item["size"] for item in ctx["placements"]}, {9})

    def test_focused_reuse_observes_source_headers_and_verifier(self):
        name = "src/game/leaf.asm"
        entry = dict(source="src/c/leaf.c", headers=["src/c/key.h"])
        inputs = {"src/c/leaf.c": "1", "src/c/key.h": "2", name: "3", "tools/verify.py": "4"}
        with patch.dict(build_c.REPLACEMENTS, {name: entry}):
            key = restore.focused_signature(name, inputs)
            for path in inputs:
                self.assertNotEqual(key, restore.focused_signature(name, {**inputs, path: "new"}))
            self.assertEqual(key, restore.focused_signature(name, {**inputs, "src/c/other.c": "x"}))

    def test_missing_duplicate_or_shifted_qualification_fails(self):
        manifest = dict(assemblies=[dict(source="leaf")], images=[dict(version="r", program="p",
                        pieces=[dict(assembly=0, offset=10, size=4)])])
        row = dict(source="leaf", version="r", program="p", file_offset=10, size=4)
        restore.check_placements(manifest, {"leaf"}, [row])
        for rows in ([], [row, row], [dict(row, file_offset=11)]):
            with self.assertRaises(ValueError):
                restore.check_placements(manifest, {"leaf"}, rows)

    def test_compiler_slot_closes_on_failure(self):
        with TemporaryDirectory() as tmp:
            exe = Path(tmp) / "dosbox.exe"
            with self.assertRaisesRegex(ValueError, "stop"):
                with build_c.compiler_slot(exe):
                    with self.assertRaises(RuntimeError), build_c.compiler_slot(exe):
                        self.fail("Concurrent emulator acquired the slot")
                    raise ValueError("stop")
            with build_c.compiler_slot(exe):
                pass

    def test_multi_job_drive_and_termination(self):
        with TemporaryDirectory() as tmp, patch("build_c.subprocess.run") as run:
            root = Path(tmp)
            build_c.run_compiler(root / "dosbox.exe", root, root,
                                 [("c000", ("-4r",)), ("c012", ("-3r",))])
            batch = (root / "BUILD.BAT").read_text()
            self.assertEqual(batch.count("subst c: /d"), 2)
            self.assertLess(batch.index("subst c: /d"), batch.index("subst c: d:\\c012"))
            self.assertIn("LEAF.C -4r -fo=LEAF.OBJ", batch)
            self.assertIn("LEAF.C -3r -fo=LEAF.OBJ", batch)
            self.assertEqual(batch.count("echo OK>STATUS.TXT"), 2)
            self.assertTrue(batch.endswith("exit\n"))
            run.assert_called_once()
            self.assertEqual(run.call_args.kwargs["env"]["SDL_VIDEODRIVER"], "dummy")
            self.assertTrue(run.call_args.kwargs["check"])
            with self.assertRaises(ValueError):
                build_c.run_compiler("dosbox", root, root, [("../bad", ())])

    def test_acceptance_cannot_use_focused_cache(self):
        with patch.object(sys, "argv", ["restore", "batch", "--finish", "--reuse-checks"]), \
                patch("sys.stderr"), self.assertRaises(SystemExit):
            restore.main()


if __name__ == "__main__":
    unittest.main()
