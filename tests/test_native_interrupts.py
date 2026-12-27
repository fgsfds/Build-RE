"""The same interrupt frames feed the exact NASM build and the WASM trial."""
import os
from pathlib import Path
import shutil
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_native
import omf_leaf as omf
import verify_native as native
from test_c_note_field import module

NASM = os.environ.get("LOT7P_TEST_NASM") or shutil.which("nasm")


class InterruptModuleTests(unittest.TestCase):
    @unittest.skipUnless(NASM, "set LOT7P_TEST_NASM to assemble the shared interrupt module")
    def test_complete_interrupt_member_and_omf(self):
        with TemporaryDirectory() as tmp:
            assembly = Path(tmp) / "frames.asm"
            body = assembly.with_suffix(".bin")
            includes = build_native.MODULE_INCLUDES["int386xa"]
            self.assertEqual(includes[-1], "intslot")
            assembly.write_text("bits 32\n%define ptr\n" + "".join(
                f'%include "{part}.inc"\n' for part in includes[:-1]) + '%include "interrupt_stubs.asm"\n')
            subprocess.run([NASM, "-f", "bin", "-I", (ROOT / "src/game").as_posix() + "/",
                            str(assembly), "-o", str(body)], check=True)
            code = body.read_bytes()
        omf.check_interrupt_module(code, 216)
        native.check_interrupt_slots(code[216:])
        for site in (5, 60, 99, 175, 225, 983):
            bad = bytearray(code)
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                omf.check_interrupt_module(bad, 216)

        exports = native.ASSEMBLY_SPANS["int386xa"][2]
        self.assertEqual(tuple(exports), build_native.ASSEMBLY["int386xa"])
        publics = b"\0\1" + b"".join(omf.named_record(k) + pack("<HB", v, 0) for k, v in exports.items())
        records = [
            (0x80, omf.named_record("int386xa.asm")), (0x96, b"\0\4FLAT\4CODE\5_TEXT\4DATA\5_DATA"),
            (0x99, b"\x69\xd8\3\0\0\4\3\1"), (0x99, b"\xa9\0\0\0\0\6\5\1"),
            (0x9a, b"\2"), (0x90, publics),
            (0xa0, b"\1\0\0" + code[:52]),
            (0xa0, b"\1\x34\0" + code[52:109]), (0x9d, b"\xe4\x08\x14\1\1"),
            (0xa0, b"\1\x6d\0" + code[109:155]),
            (0xa0, b"\1\x9b\0" + code[155:182]), (0x9d, b"\xe4\x14\x14\1\1"),
            (0xa0, b"\1\xb6\0" + code[182:]), (0x8a, b"\0"),
        ]
        self.assertEqual(native.wasm_code(module(records), "int386xa"), code)
        for index in (8, 11):
            tag, field = records[index]
            for bad in ([], [(tag, field)] * 2, [(tag, field[:-1] + b"\2")],
                        [(tag, b"\xa4" + field[1:])], [(tag, b"\xe4\1" + field[2:])]):
                with self.assertRaises(ValueError):
                    native.wasm_code(module(records[:index] + bad + records[index+1:]), "int386xa")

    def test_register_calls_and_ownership(self):
        entries = native.ASSEMBLY_SPANS["int386xa"][2]
        symbols = {"int386xa": {k: 32+n for k, n in entries.items()},
                   "int386x": {"lot7p_dos_interrupt_segments_": 1056},
                   "segread": {"lot7p_save_segment_registers_": 1088}}
        for name, start, expected in (("dos_interrupt_segments", 1056, [(16, 32)]),
                                      ("dos_interrupt", 1152, [(13, 1088), (23, 1056)])):
            fragment = omf.Rel32Fragment(*omf.SUPPORT_UNITS[name])
            fields, writes = native.runtime_operands(name, fragment, start, symbols)
            self.assertEqual(writes, [])
            self.assertEqual([(pos, start + pos + 4 + value) for pos, _, value in fields], expected)
            for _, public, _ in fields:
                owner = native.RUNTIME_OWNERS[public]
                bad = {**symbols, owner: {**symbols[owner], "unrelated": 44}}
                with self.assertRaises(ValueError):
                    native.runtime_operands(name, fragment, start, bad)

    def test_le_destination_and_crossing(self):
        # Real-mode interrupt tables are in object 1, even at offsets
        # that would also fit the WLINK DATA object.
        expected = native.loader_records([], 8192, 8192, code_fixups=[(4094, 312)])
        self.assertEqual(expected, pack("<III", 0, 7, 14) +
                         b"".join(pack("<BBhBH", 7, 0, p, 1, 312) for p in (4094, -2)))
        data = native.loader_records([(4094, 312)], 8192, 8192)
        with self.assertRaises(ValueError):
            native.check_loader_records(data, expected, 2)
        for writes in ([(4093, 11)], [(2, 8192)], [(8189, 10)]):
            with self.assertRaises(ValueError):
                native.loader_records([(4094, 20)], 8192, 9000, code_fixups=writes)
