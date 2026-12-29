"""Source-only keyboard declarations, named variant rules and strict data bounds."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import keyboard_data as keyboard
from build_powerslave import assemble, select_nasm
from source_modules import module_data_ranges


class KeyboardData(unittest.TestCase):
    def test_all_typed_parts_assemble_to_independent_pins(self):
        nasm = select_nasm()
        with TemporaryDirectory() as directory:
            for part, pin in enumerate(keyboard.EXPECTED):
                code = assemble(nasm, Path(directory), "keyboard_data.asm", CODE_ORG=0x1000, KEYBOARD_PART=part)
                self.assertEqual((len(code), sha256(code).hexdigest()), pin)

    def test_pause_far_pointer_and_keypad_character_rules(self):
        groups = [dict(group) for group in keyboard.fields()]
        self.assertEqual(groups[0]["_KeyboardStarted"], bytes(4))
        self.assertEqual(groups[0]["_PauseScanCode"], bytes((0xe1, 0x1d, 0x45, 0xe1, 0x9d, 0xc5)))
        self.assertEqual(groups[1]["_oldkeyboardisr"], bytes(6))
        for name in ("_ASCIINames", "_ShiftNames"):
            self.assertEqual(bytes(groups[1][name][i] for i in (0x53, 0x67, 0x68)), b"./\r")
        self.assertEqual(groups[1]["_ASCIINames"][0x10], ord("q"))
        self.assertEqual(groups[1]["_ShiftNames"][0x10], ord("Q"))
        extended = groups[2]["_ExtendedScanCodes"]
        self.assertEqual(bytes(extended[i] for i in (0x48, 0x50, 0x4b, 0x4d)), bytes((0x5a, 0x5b, 0x5c, 0x5d)))
        self.assertEqual(sum(bool(value) for value in extended), 15)

    def test_isolated_generation_and_source_pin_failure(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(keyboard.SOURCES.parent.parent / "keyboard_data.py", root / "keyboard_data.py")
            (root / "inputs").mkdir()
            shutil.copytree(keyboard.SOURCES, root / "inputs" / "apogee-keyboard")
            script = "import sys; sys.path.insert(0,'.'); import keyboard_data as k; assert [len(k.packed_part(i)) for i in range(3)] == [10,262,128]; print('source-only keyboard fields passed')"
            result = subprocess.run([sys.executable, "-B", "-I", "-c", script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("source-only keyboard fields passed", result.stdout)
            copied = root / "inputs" / "apogee-keyboard" / "rott_isr.c"
            copied.write_bytes(copied.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "source failed"):
                keyboard.fields(copied.parent)

    def test_fields_reject_mutation_fixup_overlap_and_bad_part(self):
        for part in range(3):
            body = keyboard.packed_part(part)
            span = dict(offset=0, size=len(body), relocations=[],
                        data_ranges=[dict(offset=0, size=len(body), kind="keyboard_fields", part=part)])
            module_data_ranges(span, body)
            with self.assertRaisesRegex(ValueError, "Keyboard fields differ"):
                module_data_ranges(span, bytes([body[0] ^ 1]) + body[1:])
            span["relocations"] = [[0, 2, 0, 3, 0, 0]]
            with self.assertRaisesRegex(ValueError, "intersects keyboard"):
                module_data_ranges(span)
        for bad in (-1, 3, True, "0"):
            with self.subTest(part=bad), self.assertRaises(ValueError):
                keyboard.nasm_source(bad)


if __name__ == "__main__":
    unittest.main()
