"""Check typed runtime data, source assembly, and the exact implicit-zero suffix."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audio_random_data as audio
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from runtime_initializers import records
from source_modules import module_data_ranges, verify_module_relocations


class RuntimeTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest = json.loads((INPUTS / "source-spans.json").read_text())
        cls.spans = {release: {span["source"]: span for span in object_source_spans(registration)
                              if span["source"] in ("runtime_initializers.asm", "chipd32_data.asm", "mact_random_data.asm", "game_prng_state.asm")}
                     for release, registration in manifest.items()}

    def test_all_assembled_data_matches_independent_pins(self):
        expected = {
            "powerslave-us-retail": (59, "ba2ab5d31871503224ebff0a8deb2a183c3a959c895be07f75687dc530b0e15e"),
            "exhumed-eu-retail": (68, "a22bd45695e0676f0003d7ba96cfe8947bc9fbcbe97f0696c1b5d5c448589947"),
            "powerslave-1996-09-24-modified": (59, "2c28fd23ed5809001cc41e1cec82969fc0f57719f430e16433f581a638b46c6b"),
        }
        nasm = select_nasm()
        with TemporaryDirectory() as directory:
            for release, rows in self.spans.items():
                self.assertEqual(len(rows), 4 if release == "exhumed-eu-retail" else 3)
                for source, span in rows.items():
                    body = assemble(nasm, Path(directory), source, **span["bindings"])
                    verify_module_relocations(body, span)
                    pins = {"runtime_initializers.asm": expected[release],
                            "chipd32_data.asm": (283, "dad083a53323388fba322530d8d1fb64f11e9330367e81c381e2c2f37dda94e4"),
                            "game_prng_state.asm": (12, "3b6bb01142ef960bbc3ec109c209769a7915a12b5b3f286d3ba228969d8deb98"),
                            "mact_random_data.asm": (2052, audio.DATA_SHA256)}
                    pin = pins[source]
                    self.assertEqual((len(body), sha256(body).hexdigest()), pin)

    def test_record_order_priority_state_and_eu_extra_initializer(self):
        for release, rows in self.spans.items():
            span = rows["runtime_initializers.asm"]
            body, pointers = records(span["bindings"])
            self.assertEqual(len(pointers), 11 if release == "exhumed-eu-retail" else 10)
            rec_bytes = body[:6 * len(pointers)]
            self.assertEqual(list(rec_bytes[::6]), [0] * len(pointers))
            priorities = [32, 32, 32, 1, 2, 32, 32, 32]
            if release == "exhumed-eu-retail":
                priorities.append(3)
                self.assertEqual(body[66:], b"\0\0")
            else:
                self.assertEqual(len(body), 59)
            self.assertEqual(list(rec_bytes[1::6]), priorities + [1, 32])
            for site in (0, 1):
                changed = bytearray(body)
                changed[site] ^= 1
                with self.assertRaisesRegex(ValueError, "initializer fields"):
                    module_data_ranges(span, changed)
            missing = deepcopy(span)
            missing["relocations"].pop()
            with self.assertRaisesRegex(ValueError, "missing"):
                module_data_ranges(missing, body)
            wrong = deepcopy(span)
            wrong["relocations"][0][0] -= 1
            with self.assertRaisesRegex(ValueError, "exact code-pointer"):
                module_data_ranges(wrong, body)

    def test_audio_declarations_generate_without_executables_or_assembler(self):
        with TemporaryDirectory() as directory:
            target = Path(directory)
            shutil.copyfile(audio.SOURCES.parent.parent / "audio_random_data.py", target / "audio_random_data.py")
            (target / "inputs").mkdir()
            shutil.copytree(audio.SOURCES, target / "inputs" / "apogee-random")
            script = "import sys; sys.path.insert(0,'.'); import audio_random_data as a; assert len(a.packed_data()) == 2052; print(a.DATA_SHA256)"
            result = subprocess.run([sys.executable, "-B", "-I", "-c", script], cwd=target, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(audio.DATA_SHA256, result.stdout)
            header = target / "inputs" / "apogee-random" / "_rt_rand.h"
            header.write_bytes(header.read_bytes().replace(b"107,", b"106,", 1))
            with self.assertRaisesRegex(ValueError, "source failed"):
                audio.source_initializers(header.parent)

    def test_audio_fields_reject_fixups_and_changes(self):
        span = self.spans["powerslave-us-retail"]["mact_random_data.asm"]
        body = audio.packed_data()
        self.assertEqual(body[-4:], bytes(4))
        for site in (0, 2047, 2048, 2051):
            changed = bytearray(body)
            changed[site] ^= 1
            with self.assertRaisesRegex(ValueError, "published Apogee"):
                module_data_ranges(span, changed)
        bad = dict(span, relocations=[[2048, 7, 0, 1, 0, 11]])
        with self.assertRaisesRegex(ValueError, "intersects Apogee"):
            module_data_ranges(bad)


if __name__ == "__main__":
    unittest.main()
