"""Unit tests for C restoration OMF linking and verification (no DOSBox required)."""
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys
import unittest

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import c_restoration


def omf_record(kind, payload):
    body = bytes([kind]) + pack("<H", len(payload) + 1) + payload
    checksum = (-sum(body)) & 0xFF
    return body + bytes([checksum])


def omf_name(text):
    raw = text.encode("ascii")
    return bytes([len(raw)]) + raw


def build_synthetic_obj(code_bytes, externals=(), fixups=(), publics=()):
    lnames = omf_record(0x96, b"".join(omf_name(n) for n in ("_TEXT", "CODE")))
    segdef = omf_record(0x99, bytes([0x48]) + pack("<I", len(code_bytes)) + bytes([1, 2]))
    pubdef = b""
    if publics:
        pub_payload = bytearray([0, 1])
        for name, off in publics:
            pub_payload.extend(omf_name(name))
            pub_payload.extend(pack("<I", off))
            pub_payload.append(0)
        pubdef = omf_record(0x91, bytes(pub_payload))
    extdef = omf_record(0x8C, b"".join(omf_name(e) + b"\x00" for e in externals)) if externals else b""
    ledata = omf_record(0xA1, bytes([1]) + pack("<I", 0) + code_bytes)
    fixupp = b""
    if fixups:
        chunks = bytearray()
        for off, ext_idx, relative in fixups:
            op = 0x80 | (0x09 << 2) | ((off >> 8) & 3)
            if not relative:
                op |= 0x40
            # frame method 5 (target), target method 2 (extdef), displacement omitted (0)
            flags = 0x50 | 0x04 | 0x02
            chunks.extend(bytes([op, off & 0xFF, flags, ext_idx]))
        fixupp = omf_record(0x9D, bytes(chunks))
    modend = omf_record(0x8A, b"\x00")
    return lnames + segdef + pubdef + extdef + ledata + fixupp + modend


class FakeDebug:
    def __init__(self, globals_list=()):
        self.globals = globals_list


class CRestorationTests(unittest.TestCase):
    def test_manifest_loads(self):
        manifest = c_restoration.load_manifest()
        self.assertIn("compiler", manifest)
        self.assertGreaterEqual(len(manifest["units"]), 1)
        for unit in manifest["units"]:
            self.assertTrue((c_restoration.C_SRC / unit["source"]).is_file())

    def test_link_code_section_resolves_external_and_verifies_reloc(self):
        # mov eax, _sym ; ret -> b8 <addr> c3
        raw_code = b"\xb8\x00\x00\x00\x00\xc3"
        expected = b"\xb8\x78\x56\x34\x12\xc3"
        obj = build_synthetic_obj(raw_code, externals=("_sym",), fixups=((1, 1, False),))
        unit = {"name": "demo", "span": "demo.s"}
        spans = {
            "extra_sources": [
                {
                    "source": "demo.s",
                    "offset": 0x100,
                    "size": len(expected),
                    "sha256": sha256(expected).hexdigest(),
                    "bindings": {"_sym": 0x12345678},
                    "relocations": [[1, 3, 0x12345678]],
                }
            ]
        }
        linked, size = c_restoration.link_code_section(
            obj, unit, "powerslave-us-retail", {}, spans, FakeDebug()
        )
        self.assertEqual(linked, expected)
        self.assertEqual(size, 6)

    def test_link_code_section_rejects_sha_mismatch(self):
        raw_code = b"\xb8\x00\x00\x00\x00\xc3"
        obj = build_synthetic_obj(raw_code, externals=("_sym",), fixups=((1, 1, False),))
        unit = {"name": "demo", "span": "demo.s"}
        spans = {
            "extra_sources": [
                {
                    "source": "demo.s",
                    "offset": 0x100,
                    "size": 6,
                    "sha256": "0" * 64,
                    "bindings": {"_sym": 0x12345678},
                }
            ]
        }
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, FakeDebug())

    def test_link_code_section_rejects_relocation_site_mismatch(self):
        raw_code = b"\xb8\x00\x00\x00\x00\xc3"
        expected = b"\xb8\x78\x56\x34\x12\xc3"
        obj = build_synthetic_obj(raw_code, externals=("_sym",), fixups=((1, 1, False),))
        unit = {"name": "demo", "span": "demo.s"}
        spans = {
            "extra_sources": [
                {
                    "source": "demo.s",
                    "offset": 0x100,
                    "size": 6,
                    "sha256": sha256(expected).hexdigest(),
                    "bindings": {"_sym": 0x12345678},
                    "relocations": [[2, 3, 0x12345678]],
                }
            ]
        }
        with self.assertRaisesRegex(ValueError, "relocation sites"):
            c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, FakeDebug())

    def test_per_release_span_and_coverage_accounting(self):
        unit = {
            "name": "aistuff",
            "span": {
                "powerslave-us-retail": "aistuff.s",
                "exhumed-eu-retail": "aistuff.s",
                "powerslave-1996-09-24-modified": "aistuff_early.s",
            },
        }
        self.assertEqual(c_restoration.resolve_span_name(unit, "powerslave-us-retail"), "aistuff.s")
        self.assertEqual(
            c_restoration.resolve_span_name(unit, "powerslave-1996-09-24-modified"),
            "aistuff_early.s",
        )
        self.assertFalse(c_restoration.has_inline_asm("int f(int x) { return x + 1; }"))
        self.assertTrue(c_restoration.has_inline_asm("void f(void) { __asm { nop } }"))
        row = c_restoration.release_coverage_row([(370, False), (80, False), (20, True)], 1000)
        self.assertEqual(row["c_bytes"], 450)
        self.assertEqual(row["inline_asm_bytes"], 20)
        self.assertEqual(row["remaining_asm_bytes"], 550)
        self.assertAlmostEqual(row["remaining_asm_percent"], 55.0)

    def test_per_function_verification_pass_and_failures(self):
        # fn_a (2 bytes, unmatched) + fn_b (6 bytes: mov eax, _sym; ret)
        raw_code = b"\x90\xc3\xb8\x00\x00\x00\x00\xc3"
        ref_code = b"\xcc\xc3\xb8\x78\x56\x34\x12\xc3"
        obj = build_synthetic_obj(
            raw_code,
            externals=("_sym",),
            fixups=((3, 1, False),),
            publics=(("fn_a_", 0), ("fn_b_", 2)),
        )
        debug = FakeDebug([
            (0x100, 1, 0, 0, b"fn_a_"),
            (0x102, 1, 0, 0, b"fn_b_"),
        ])
        unit = {
            "name": "demo",
            "span": "demo.s",
            "functions": {
                "powerslave-us-retail": ["fn_b_"],
                "exhumed-eu-retail": None,
            },
        }
        self.assertEqual(c_restoration.resolve_functions_for_release(unit, "powerslave-us-retail"), ["fn_b_"])
        self.assertIsNone(c_restoration.resolve_functions_for_release(unit, "exhumed-eu-retail"))
        spans = {
            "extra_sources": [
                {
                    "source": "demo.s",
                    "offset": 0x100,
                    "size": len(ref_code),
                    "sha256": sha256(ref_code).hexdigest(),
                    "bindings": {"_sym": 0x12345678},
                    "relocations": [[3, 3, 0x12345678]],
                }
            ]
        }
        orig_assemble = c_restoration.assemble
        orig_nasm = c_restoration.select_nasm
        try:
            c_restoration.select_nasm = lambda: Path("nasm")
            c_restoration.assemble = lambda *args, **kwargs: ref_code
            matched, sz = c_restoration.link_code_section(
                obj, unit, "powerslave-us-retail", {}, spans, debug
            )
            self.assertEqual(sz, 6)
            self.assertEqual(matched, ref_code[2:])

            spans["extra_sources"][0]["relocations"] = [[4, 3, 0x12345678]]
            with self.assertRaisesRegex(ValueError, "relocation sites"):
                c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, debug)

            c_restoration.assemble = lambda *args, **kwargs: b"\xcc\xc3\xb8\x78\x56\x34\x12\x90"
            spans["extra_sources"][0]["relocations"] = [[3, 3, 0x12345678]]
            with self.assertRaisesRegex(ValueError, "byte mismatch"):
                c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, debug)
        finally:
            c_restoration.assemble = orig_assemble
            c_restoration.select_nasm = orig_nasm

    def test_watcom_align_pad_trimming(self):
        # fn_a (c3 + 3B lea eax,[eax+0] pad) + fn_b (c3) vs ref with 1B nop pad and 2B zero tail
        raw_code = b"\xc3\x8d\x40\x00\xc3"
        ref_code = b"\xc3\x90\xc3\x00\x00"
        obj = build_synthetic_obj(raw_code, publics=(("fn_a_", 0), ("fn_b_", 4)))
        debug = FakeDebug([(0x100, 1, 0, 0, b"fn_a_"), (0x102, 1, 0, 0, b"fn_b_")])
        unit = {"name": "demo", "span": "demo.s", "functions": ["fn_a_", "fn_b_"]}
        spans = {
            "extra_sources": [
                {
                    "source": "demo.s",
                    "offset": 0x100,
                    "size": len(ref_code),
                    "sha256": sha256(ref_code).hexdigest(),
                }
            ]
        }
        orig_assemble = c_restoration.assemble
        orig_nasm = c_restoration.select_nasm
        try:
            c_restoration.select_nasm = lambda: Path("nasm")
            c_restoration.assemble = lambda *args, **kwargs: ref_code
            matched, sz = c_restoration.link_code_section(
                obj, unit, "powerslave-us-retail", {}, spans, debug
            )
            self.assertEqual(sz, 2)
            self.assertEqual(matched, b"\xc3\xc3")

            # Non-NOP trailing byte must not be stripped
            c_restoration.assemble = lambda *args, **kwargs: b"\xc3\xcc\xc3\x00\x00"
            with self.assertRaisesRegex(ValueError, "size 4 != expected 2"):
                c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, debug)
        finally:
            c_restoration.assemble = orig_assemble
            c_restoration.select_nasm = orig_nasm

    def test_watcom_multi_nop_align_pad_trimming(self):
        self.assertEqual(
            c_restoration._strip_watcom_align_pad(b"\xc3\x8d\x80\x00\x00\x00\x00\x90"),
            b"\xc3",
        )
        self.assertEqual(
            c_restoration._strip_watcom_align_pad(
                b"\xc3\x8d\x80\x00\x00\x00\x00\x8d\x92\x00\x00\x00\x00\x8d\x40\x00"
            ),
            b"\xc3",
        )


if __name__ == "__main__":
    unittest.main()
