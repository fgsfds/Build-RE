"""Check encoding selection and linking without any game reference input."""
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gnu_assembly import assemble_gnu, module_bounds


class GnuAssembly(unittest.TestCase):
    def test_redundant_string_and_register_prefixes(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    data16
    rep movsb
    ds
    mov esi, OFFSET FLAT:DATA_ADDRESS
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-redundant-prefix-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "fixture.s"
            path.write_text(source, encoding="ascii")
            code = assemble_gnu(path,scratch,dict(CODE_ORG=0x123,DATA_ADDRESS=0x12345678))
        self.assertEqual(code,bytes.fromhex("66f3a43ebe78563412"))

    def test_word_flags_and_memory_segment_store_prefix(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    pushfw
    popfw
    data16 mov word ptr [ebp - 2], ds
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-word-abi-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "fixture.s"
            path.write_text(source, encoding="ascii")
            code = assemble_gnu(path, scratch, dict(CODE_ORG=0x123))
        self.assertEqual(code, bytes.fromhex("669c669d668c5dfe"))

    def test_symbolic_moves_and_external_call_at_unaligned_origins(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    {load} mov cl, al
    {store} mov cl, al
    mov eax, OFFSET FLAT:DATA_ADDRESS
    call CALLEE
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-gnu-test-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "fixture.s"
            path.write_text(source, encoding="ascii")
            for origin in (1, 0x12345):
                with self.subTest(origin=origin):
                    code = assemble_gnu(path, scratch, dict(CODE_ORG=origin, DATA_ADDRESS=0x45678, CALLEE=0x23456))
                    # Independent ISA oracle: two MOV direction forms, a
                    # symbolic immediate, then the linked PC-relative call.
                    expected = b"\x8a\xc8\x88\xc1\xb8" + struct.pack("<I", 0x45678)
                    expected += b"\xe8" + struct.pack("<i", 0x23456 - origin - 14)
                    self.assertEqual(code, expected)

    def test_reject_invalid_boundaries(self):
        cases = (
            "ps_module_start T 10\n",  # Missing end.
            "ps_module_start T 11\nps_module_end T 20\n",  # Shifted start.
            "ps_module_start T 10\nps_module_end T 10\n",  # Empty source.
            "ps_module_start T 10\nps_module_start T 10\nps_module_end T 20\n",
            "ps_module_start A 10\nps_module_end T 20\n",  # Not text.
        )
        for listing in cases:
            with self.subTest(listing=listing), self.assertRaises(ValueError):
                module_bounds(listing, 0x10)

    def test_explicit_general_accumulator_form(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    {load} sub eax, 900
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-gnu-accumulator-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "accumulator.s"
            path.write_text(source, encoding="ascii")
            code = assemble_gnu(path, scratch, dict(CODE_ORG=0x12345))
        self.assertEqual(code, b"\x81\xe8" + struct.pack("<I", 900))

    def test_explicit_operand_prefix_before_segment(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    # Together these lines encode MOV AX, word ptr GS:[EAX].
    data16
    mov eax, dword ptr gs:[eax]
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-gnu-prefix-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "prefix.s"
            path.write_text(source, encoding="ascii")
            code = assemble_gnu(path, scratch, dict(CODE_ORG=0x12345))
        self.assertEqual(code, b"\x66\x65\x8b\x00")

    def test_legacy_alignment_lea_encodings(self):
        source = """.intel_syntax noprefix
.allow_index_reg
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-gnu-lea-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "lea.s"
            path.write_text(source, encoding="ascii")
            code = assemble_gnu(path, scratch, dict(CODE_ORG=0x12345))
        self.assertEqual(code, b"\x8d\x80" + bytes(4) + b"\x8d\x54\x22\x00")

    def test_zero_alignment_uses_absolute_code_origin(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    ret
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-gnu-zero-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "zero.s"
            path.write_text(source, encoding="ascii")
            for origin, padding in ((1, 14), (0x12345, 10)):
                with self.subTest(origin=origin):
                    code = assemble_gnu(path, scratch, dict(CODE_ORG=origin))
                    self.assertEqual(code, b"\xc3" + bytes(padding))


if __name__ == "__main__":
    unittest.main()
