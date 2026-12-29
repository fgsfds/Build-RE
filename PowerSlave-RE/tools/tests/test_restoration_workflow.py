"""Exercise release-specific lookups and focused checks without a compiler."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import restore


class FocusedRestoration(unittest.TestCase):
    def test_catalog_is_loaded_once_and_preserves_release_selections(self):
        with patch.object(restore.cr, "load_manifest", wraps=restore.cr.load_manifest) as load:
            index = restore.ContextIndex()
            lookup = index.context
            entry = lookup("input")
            self.assertEqual(entry, lookup("src/c/input.c"))
            self.assertEqual(entry, lookup("input_early.asm"))
            self.assertEqual(lookup("InitBubbles_")["source"], "src/c/bubbles.c")
            self.assertEqual(lookup("timer")["targets"]["exhumed-eu-retail"]["span"]["source"], "timer_eu.s")
            self.assertIsNone(entry["targets"]["powerslave-us-retail"]["functions"])
            self.assertIn("PushInput_", entry["targets"]["powerslave-1996-09-24-modified"]["functions"])
            self.assertEqual(len(entry["objects"]), 3)
            self.assertIn("/dRELEASE_SEPT", restore.brief_context(entry))
            self.assertIn("whole", restore.brief_context(lookup("random")))
            load.assert_called_once_with()
        for unit in index.manifest["units"]:
            with self.subTest(unit=unit["name"]):
                row = lookup(unit["name"])
                self.assertEqual(set(row["targets"]), set(unit.get("verified_releases", restore.cr.RELEASE_DEFINES)))
        with self.assertRaisesRegex(ValueError, "Expected one"):
            lookup("unregistered")
        index.aliases["duplicate"] = [entry["unit"], entry["unit"]]
        with self.assertRaisesRegex(ValueError, "Expected one"):
            lookup("duplicate")

    def test_public_lookup_indexes_complete_units_once_and_preserves_ambiguity(self):
        with patch.object(restore.cr, "restored_debug", wraps=restore.cr.restored_debug) as debug:
            index = restore.ContextIndex()
            whole = index.resolve("bubbles")
            self.assertIs(index.resolve("src/c/bubbles.c"), whole)
            debug.assert_not_called()
            self.assertIs(index.resolve("FuncBubble_"), whole)
            self.assertIs(index.resolve("BuildBubble_"), whole)
            self.assertIs(index.resolve("_hmiNETBIOSSendData"), index.resolve("netbios"))
            self.assertIs(index.resolve("PushInput_"), index.resolve("input"))
            # sprintf and vsprintf both export mem_putc_. A whole registration
            # must not be hidden by a selected-public registration.
            with self.assertRaisesRegex(ValueError, "got 2"):
                index.resolve("mem_putc_")
            self.assertEqual(debug.call_count, len(restore.cr.TARGETS))

    def test_probe_deduplicates_units_and_never_runs_the_whole_gate(self):
        index = restore.ContextIndex()
        with TemporaryDirectory() as tmp, patch.object(restore.cr, "select_nasm"), \
                patch.object(restore.cr, "compile_units") as compile_units, \
                patch.object(restore.cr, "linked_units", return_value=[]) as links, \
                patch.object(restore.cr, "verify_c_restoration") as full:
            args = SimpleNamespace(units=["timer", "timer.c", "input"], jobs=1,
                                   build=Path(tmp), watcom="kit", dosbox="runner")
            restore.probe(args, index)
            self.assertEqual([u["name"] for u in compile_units.call_args.args[0]], ["timer", "input"])
            self.assertEqual([c.args[2] for c in links.call_args_list], [t[0] for t in restore.cr.TARGETS])
            args.units.append("bad-name")
            with self.assertRaises(ValueError):
                restore.probe(args, index)
            args.build = restore.ROOT / "work/c-build"
            with self.assertRaisesRegex(ValueError, "separate probe"):
                restore.probe(args, index)
            self.assertEqual(compile_units.call_count, 1)
            full.assert_not_called()

    def test_explicit_release_coverage_cannot_silently_drop_a_span(self):
        us, eu, sept = restore.cr.RELEASE_DEFINES
        unit = dict(name="early", verified_releases=[sept], span={sept: "early.s"}, per_release=True)
        self.assertEqual(restore.cr.compile_targets_for_unit(unit), [(sept, "early_s", "/dRELEASE_SEPT")])
        # Omitting the list still requires every binding, even for a one-entry span map.
        self.assertEqual(restore.cr.unit_releases({"span": unit["span"]}), (us, eu, sept))
        with self.assertRaisesRegex(ValueError, "missing span"):
            restore.cr.resolve_span_name(unit, eu)
        for change in (dict(verified_releases=[]), dict(verified_releases=[sept, sept]),
                       dict(verified_releases=[us]), dict(verified_releases="early"),
                       dict(verified_releases=["unknown"], span={"unknown": "early.s"}),
                       dict(span={sept: "early.s", eu: "other.s"}), dict(span="early.s"),
                       dict(functions={eu: ["foo_"]})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                restore.cr.compile_targets_for_unit(dict(unit, **change))
        with patch.object(restore.cr, "loader_context") as loader:
            self.assertEqual(list(restore.cr.linked_units([unit], {}, eu, {}, None, None, 1)), [])
            loader.assert_not_called()

    def test_linker_propagates_a_late_binding_failure(self):
        release = restore.cr.TARGETS[0][0]
        objects = {("a", None): Mock(), ("b", release): Mock()}
        objects[("a", None)].read_bytes.return_value = b"common"
        objects[("b", release)].read_bytes.return_value = b"specific"
        with patch.object(restore.cr, "loader_context", return_value={}), \
                patch.object(restore.cr, "assemble_references"), patch.object(restore.cr, "restored_debug"), \
                patch.object(restore.cr, "link_code_section", side_effect=[None, ValueError("fixup")]) as bind:
            rows = restore.cr.linked_units([{"name": "a"}, {"name": "b"}], objects,
                                           release, {}, "nasm", "temp", 1)
            self.assertEqual(next(rows)[2], b"common")
            with self.assertRaisesRegex(ValueError, "fixup"):
                next(rows)
            self.assertEqual(bind.call_args.args[0], b"specific")
