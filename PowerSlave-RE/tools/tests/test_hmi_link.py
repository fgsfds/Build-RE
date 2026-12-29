"""Reject native link errors without needing the DOS toolchain."""
from pathlib import Path
from struct import pack
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from omf_fixups import Fixup
from wlink_verification import (
    compare_operands, debug_only, initialized_data, local_symbols,
)


class HMILinkTests(unittest.TestCase):
    def test_debug_records_are_never_code_or_data(self):
        for name, cls in (("$$SYMBOLS", "DEBSYM"), ("$$TYPES", "DEBTYP")):
            self.assertTrue(debug_only(dict(name=name, cls=cls)))
            self.assertFalse(debug_only(dict(name=name, cls="DATA")))
            self.assertFalse(debug_only(dict(name="_TEXT", cls=cls)))

    def test_module_storage_is_scoped_to_its_own_object(self):
        symbols = {"_glob": (2, 4)}
        names = {1: "_BSS"}
        for start in (40, 2080):
            parts = {"_BSS": (2, start, 16)}
            scoped = local_symbols(symbols, parts, names, [(1, 4, "_state")])
            self.assertEqual(scoped["_state"], (2, start + 4))
            self.assertNotIn("_state", symbols)
        for local in ([(1, 16, "_state")], [(1, 0, "_glob")], [(1, 0, "_s"), (1, 4, "_s")]):
            with self.assertRaises(ValueError):
                local_symbols(symbols, parts, names, local)

    def test_native_initialized_pointer_and_constants(self):
        parts = {"CONST": (2, 256, 17)}
        raw = bytes(4) + b"data"
        native = pack("<I", 256) + b"data"
        fix = Fixup(3, 0, 4, 9, False, (1, 2), (0, 2), 0)
        pages = [[], [(7, 0, 16, 2)]]

        def compare(data=native, records=pages, fixes=(fix,)):
            image = SimpleNamespace(payload=bytes(4112) + data, fixup_pages=records)
            initialized_data(image, parts, 4112, raw, fixes, {2: "CONST"})

        compare()
        for pos in range(len(native)):
            bad = bytearray(native)
            bad[pos] ^= 1
            with self.assertRaises(ValueError):
                compare(data=bad)
        for records in ([[], []], [[], [(7, 0, 16, 1)]], [[], pages[1] * 2]):
            with self.assertRaises(ValueError):
                compare(records=records)
        with self.assertRaises(ValueError):
            compare(fixes=(fix, fix))

    def test_table_and_function_pointer_target_code(self):
        parts = {"_TEXT": (1, 40, 9)}
        raw = pack("<II", 8, 0) + b"\xc3"
        linked = pack("<II", 48, 134) + b"\xc3"
        fixes = [Fixup(1, 0, 4, 9, False, (1, 2), (0, 1), 0),
                 Fixup(1, 4, 4, 9, False, (1, 2), (2, 1), 0)]
        records = [(7, 0, 40, 1), (7, 0, 44, 1)]

        def compare(data=linked, rows=records, original=raw):
            image = SimpleNamespace(payload=bytes(40) + data, fixup_pages=[rows])
            return compare_operands(image, {"_send": (1, 134)}, parts, original, original,
                                    fixes, [None, "_send"], {1: "_TEXT"})

        self.assertEqual(compare(), (0, 2))
        with self.assertRaises(ValueError):
            compare(rows=[records[0], (7, 0, 44, 2)])
        with self.assertRaises(ValueError):
            compare(data=pack("<II", 48, 135) + b"\xc3")
        with self.assertRaises(ValueError):
            compare(original=pack("<II", 9, 0) + b"\xc3", data=pack("<II", 49, 134) + b"\xc3")
