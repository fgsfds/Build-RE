"""Unit tests for C restoration OMF linking and verification (no DOSBox required)."""
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import c_inline
import c_restoration
from wlink_coverage import verify_module


def omf_record(kind, payload):
    body = bytes([kind]) + pack("<H", len(payload) + 1) + payload
    checksum = (-sum(body)) & 0xFF
    return body + bytes([checksum])


def omf_name(text):
    raw = text.encode("ascii")
    return bytes([len(raw)]) + raw


def build_synthetic_obj(code_bytes, externals=(), fixups=(), publics=(), *, local=False):
    lnames = omf_record(0x96, b"".join(omf_name(n) for n in ("_TEXT", "CODE")))
    segdef = omf_record(0x99, bytes([0x48]) + pack("<I", len(code_bytes)) + bytes([1, 2]))
    pubdef = b""
    if publics:
        pub_payload = bytearray([0, 1])
        for name, off in publics:
            pub_payload.extend(omf_name(name))
            pub_payload.extend(pack("<I", off))
            pub_payload.append(0)
        pubdef = omf_record(0xB7 if local else 0x91, bytes(pub_payload))
    names = b"".join(omf_name(e) + b"\x00" for e in externals)
    extdef = omf_record(0xB4 if local else 0x8C, names) if externals else b""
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
    def test_storage_queries_reuse_one_verified_release_layout(self):
        release = "powerslave-us-retail"
        with patch.object(c_restoration, "restored_layout", wraps=c_restoration.restored_layout) as read:
            context = c_restoration.loader_context(release)
            query = c_restoration.storage_records(release, context["loader"], context["data_start"])
            rows = query(0, 65536)
            self.assertTrue(rows)
            self.assertEqual(query(0, 65536), rows)
            self.assertEqual(read.call_count, 1)
        standalone = c_restoration.storage_records(release, context["loader"])
        self.assertEqual(standalone(0, 65536), rows)

    def test_published_header_digest_is_checked_before_compiling(self):
        audio = c_restoration.audio_random_data
        unit = {"published_headers": ["_rt_rand.h"]}
        header = audio.SOURCES / "_rt_rand.h"
        self.assertEqual(c_restoration.published_headers([unit]), {"_rt_rand.h": header})
        with tempfile.TemporaryDirectory() as tmp, patch.object(audio, "SOURCES", Path(tmp)):
            (Path(tmp) / header.name).write_bytes(header.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "Altered published header"):
                c_restoration.published_headers([unit])
        with self.assertRaisesRegex(ValueError, "Unknown published header"):
            c_restoration.published_headers([{"published_headers": ["../_rt_rand.h"]}])

    def test_header_batch_digest_preserves_keys_and_detects_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "x.c").write_bytes(b"int x;")
            header = root / "y.h"
            header.write_bytes(b"int y;")
            unit = {"source": "x.c"}
            key = c_restoration.unit_cache_key(unit, {}, source_dir=root)
            headers = c_restoration.header_digests(root)
            self.assertEqual(key, c_restoration.unit_cache_key(unit, {}, source_dir=root, headers=headers))
            header.write_bytes(b"int z;")
            self.assertNotEqual(key, c_restoration.unit_cache_key(unit, {}, source_dir=root))

    def test_division_compiler_is_scoped_to_explicit_release_objects(self):
        us, eu, sept = c_restoration.RELEASE_DEFINES
        unit = dict(name="scale", per_release=True, compiler_profiles={eu: "10.0b-fpd"})
        self.assertEqual(c_restoration.compiler_profile(unit, eu), ("wcc100b", "/fpd"))
        for r in (us, sept):
            self.assertEqual(c_restoration.compiler_profile(unit, r), ("wcc386", ""))
        for invalid in (dict(per_release=False), dict(compiler_profiles={eu: "unrecognized"}),
                        dict(compiler_profiles={"unknown": "10.0b-fpd"}),
                        dict(verified_releases=[us], span={us: "scale.s"}), dict(compiler_profiles=[eu])):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                c_restoration.compiler_profile(dict(unit, **invalid), eu)

    def test_division_compiler_rechecked_before_cache_hits(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(c_restoration, "ROOT", Path(temp)):
            root = Path(temp)
            path = root / "work" / "toolchain" / "wcc100b.exe"
            path.parent.mkdir(parents=True)
            manifest = dict(wcc100b_sha256=sha256(b"compiler").hexdigest(), compiler={})
            with self.assertRaises(FileNotFoundError):
                c_restoration.checked_wcc100b(manifest)
            path.write_bytes(b"compiler")
            self.assertEqual(c_restoration.checked_wcc100b(manifest), path)
            eu = "exhumed-eu-retail"
            unit = dict(name="scale", source="scale.c", per_release=True, verified_releases=[eu],
                        span={eu: "scale_eu.s"}, compiler_profiles={eu: "10.0b-fpd"})
            (root / "scale.c").write_text("int scale;")
            (root / "H").mkdir()
            (root / "H" / "malloc.h").write_bytes(b"header")
            header = sha256(b"header").hexdigest()
            build = root / "work" / "cached"
            build.mkdir()
            obj = build / "scale_e.obj"
            obj.write_bytes(b"object")
            pin = dict(name="Watcom C32 10.0b", wcc386_sha256=manifest["wcc100b_sha256"],
                       headers={"malloc.h": header})
            key = c_restoration.unit_cache_key(unit, pin, "/fpd /dRELEASE_EU", source_dir=root)
            (build / "c-provenance.json").write_text(json.dumps({"scale_e": [key, c_restoration.digest(obj)]}))

            def cached():
                return c_restoration._compile_units([unit], build, root, None, manifest, False, root)

            with (patch.object(c_restoration, "SYSTEM_HEADERS", ["malloc.h"]),
                  patch.object(c_inline, "MALLOC_HEADER_SHA256", header),
                  patch.object(c_restoration, "verify_toolchain", return_value=(None, None, None)),
                  patch.object(c_restoration, "run_dosbox_batch") as runner):
                self.assertEqual(cached(), {("scale", eu): obj})
                path.write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "10.0b"):
                    cached()
                runner.assert_not_called()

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

    def test_local_code_references_follow_the_owning_module(self):
        # One callback, one absolute pointer and one relative call into it.
        raw = b"\xc3\xb8\0\0\0\0\xe8\0\0\0\0\xc3"
        obj = build_synthetic_obj(raw, externals=("emit_",), publics=(("emit_", 0),),
                                  fixups=((2, 1, False), (7, 1, True)), local=True)
        debug = FakeDebug([(0x100, 1, 7, 5, b"emit_"), (0x200, 1, 8, 5, b"emit_")])
        debug.segments = [(base, 1, None, [(len(raw), owner)])
                          for base, owner in ((0x100, 7), (0x200, 8))]
        for base in (0x100, 0x200):
            expected = b"\xc3\xb8" + pack("<I", base) + b"\xe8" + pack("<i", -11) + b"\xc3"
            span = dict(source="writer.s", offset=base, size=len(raw),
                        sha256=sha256(expected).hexdigest(), bindings={"emit_": 0x777})
            loader = [(base + 2, 7, 0, 1, base, 0)]
            args = (obj, dict(name="writer", span="writer.s"), "test",
                    {"loader": loader}, {"extra_sources": [span]}, debug)
            self.assertEqual(c_restoration.link_code_section(*args), (expected, len(raw)))
        debug.globals.pop()
        with self.assertRaisesRegex(ValueError, "module-local"):
            c_restoration.link_code_section(*args)

    def test_private_references_reject_invalid_scope_and_offsets(self):
        debug = FakeDebug([(100, 1, 7, 5, b"callback_")])
        sections = [None, {"data": b"\xc3"}]
        public = (1, 0, "callback_")
        for defs, indices in (([], {1}), ([public], set()), ([public, public], {1}),
                              ([(1, 1, "callback_")], {1})):
            with self.subTest(defs=defs, indices=indices), self.assertRaises(ValueError):
                c_restoration.local_targets(debug, 7, sections, 1, defs, [None, "callback_"], indices, {})

    def test_native_original_layout_can_have_partial_credit(self):
        code = b"\x31\xc0\xc3\xc3"
        blob = build_synthetic_obj(code, publics=(("start_", 0), ("other_", 3)))
        unit = dict(name="test", span="test.s", functions=["start_"])
        span = dict(source="test.s", offset=16, size=4, sha256=sha256(code).hexdigest(), relocations=[])
        image = SimpleNamespace(payload=code, fixup_pages=[[]])
        debug = FakeDebug([(16, 1, 0, 0, b"start_"), (19, 1, 0, 0, b"other_")])

        def check(size=4):
            info = {"references": {"test.s": code}}
            return verify_module(image, {}, blob, {"_TEXT": (1, 0, size)}, unit, "test",
                                 info, {"extra_sources": [span]}, debug)

        self.assertEqual(check(), (3, 0, 0, 0))
        with self.assertRaisesRegex(ValueError, "extent"):
            check(3)
        image.payload = code[:3] + b"\x90"
        with self.assertRaisesRegex(ValueError, "tail"):
            check()

    def test_native_private_entry_ends_before_linker_alignment(self):
        code = b"\x31\xc0\xc3"
        blob = build_synthetic_obj(code, publics=(("helper_", 0),), local=True)
        unit = dict(name="test", span="test.s")
        span = dict(source="test.s", offset=16, size=4, sha256=sha256(code + b"\0").hexdigest(),
                    data_ranges=[dict(kind="zero_alignment", offset=3, size=1, boundary=4)],
                    relocations=[])
        image = SimpleNamespace(payload=code + b"\x90", fixup_pages=[[]])

        def check(size=3, entry=16):
            debug = FakeDebug([(entry, 1, 7, 5, b"helper_")])
            debug.segments = [(16, 1, None, [(4, 7)])]
            return verify_module(image, {}, blob, {"_TEXT": (1, 0, size)}, unit, "test",
                                 {}, {"extra_sources": [span]}, debug)

        self.assertEqual(check(), (3, 0, 0, 0))
        for size in (2, 4):
            with self.subTest(size=size), self.assertRaises(ValueError):
                check(size)
        with self.assertRaisesRegex(ValueError, "public CODE entries"):
            check(entry=17)
        span["data_ranges"] = []
        with self.assertRaises(ValueError):
            check()

    def test_whole_module_excludes_only_declared_terminal_alignment(self):
        code = b"\x31\xc0\xc3"
        obj = build_synthetic_obj(code, publics=(("start_", 0),))
        unit = dict(name="test", span="test.s")
        tail = dict(kind="zero_alignment", offset=3, size=1, boundary=4)
        span = dict(source="test.s", offset=16, size=4, sha256=sha256(code + b"\0").hexdigest(),
                    data_ranges=[tail], relocations=[])
        ranges = []

        def link(entry=16, **changes):
            debug = FakeDebug([(entry, 1, 0, 0, b"start_")])
            return c_restoration.link_code_section(
                obj, unit, "test", {}, {"extra_sources": [dict(span, **changes)]}, debug,
                matched_ranges=ranges,
            )

        self.assertEqual(link(), (code, len(code)))
        self.assertEqual(ranges, [(16, 3)])
        with self.assertRaisesRegex(ValueError, "public CODE entries"):
            link(entry=17)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            link(sha256=sha256(code + b"\x90").hexdigest())
        for rows in ([], [dict(tail, kind="alignment")], [dict(tail, boundary=16)],
                     [dict(tail, offset=2, size=2)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                link(data_ranges=rows)
        self.assertEqual(ranges, [(16, 3)])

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
        row = c_restoration.release_coverage_row(3, 480, 470, 20, 1000)
        self.assertEqual(row["span_bytes"], 480)
        self.assertEqual(row["instruction_bytes"], 450)
        with self.assertRaises(ValueError):
            c_restoration.release_coverage_row(3, 480, 470, 471, 1000)
        self.assertEqual(row["c_bytes"], 450)
        self.assertEqual(row["inline_asm_bytes"], 20)
        self.assertEqual(row["remaining_asm_bytes"], 550)
        self.assertAlmostEqual(row["remaining_asm_percent"], 55.0)

    def test_inline_measurement_translates_only_selected_code(self):
        # One helper in each of two functions. Aliases must not double count.
        code = b"\xcd\x05\xc3\x90\x66\xef\xc3"
        obj = build_synthetic_obj(code, publics=(("first_", 0), ("second_", 3), ("alias_", 3)))
        proof = c_inline.certificate("source", obj, [[0, 2], [4, 6]])
        whole = c_inline.measured_sites("source", obj, proof, None, [(100, 7)])
        self.assertEqual(whole, {100, 101, 104, 105})
        part = c_inline.measured_sites("source", obj, proof, ["second_", "alias_"],
                                       [(900, 4), (900, 4)])
        self.assertEqual(part, {901, 902})
        with self.assertRaisesRegex(ValueError, "boundary"):
            c_inline.measured_sites("source", obj, proof, ["first_"], [(100, 1)])
        with self.assertRaises(ValueError):
            c_inline.measured_sites("source", obj, proof, ["first_", "second_"], [(100, 3)])

    def test_inline_measurement_rejects_stale_or_overlapping_evidence(self):
        obj = build_synthetic_obj(b"\xcd\x05\xc3", publics=(("entry_", 0),))
        proof = c_inline.certificate("original", obj, [[0, 2]])
        changed = build_synthetic_obj(b"\xcd\x06\xc3", publics=(("entry_", 0),))
        renamed = build_synthetic_obj(b"\xcd\x05\xc3", publics=(("other_", 0),))
        for source, blob, evidence in (
            ("changed", obj, proof), ("original", changed, proof), ("original", renamed, proof),
            ("original", obj, dict(proof, ranges=[[0, 1]])), ("original", obj, None),
        ):
            with self.assertRaisesRegex(ValueError, "stale"):
                c_inline.measured_sites(source, blob, evidence, None, [(500, 3)])
        for ranges in ([], [[0, 2], [1, 3]], [[1, 1]], [[-1, 2]], [[0, 4]], [[False, 1]]):
            with self.assertRaises(ValueError):
                c_inline.certificate("original", obj, ranges)

    def test_single_diagnostic_preserves_c_and_marks_each_helper_once(self):
        first = '#pragma aux readpixel = "mov al,[edi]"\n'
        second = '#pragma aux setvmode = "int 10h"\n'
        body = 'void example(void) { setvmode(0x10); }\n'

        def instrument(source, *, unique_ends):
            self.assertTrue(unique_ends)
            return source.replace("aux ", "marked "), source.count("aux ")

        source = first + second + body
        for name in ("engine.c", "other.c"):
            self.assertEqual(c_inline.diagnostic_source(name, source, instrument),
                             (first + second).replace("aux ", "marked ") + body)
            with self.assertRaisesRegex(ValueError, "No measurable"):
                c_inline.diagnostic_source(name, body, instrument)

    def test_diagnostic_branch_widths_are_scoped_and_complete(self):
        rows = [dict(public=name, original_size=2, marked_size=size)
                for name, size in (("initksqrt_", 6), ("squarerotatetile_", 5))]
        report = dict(widened_branches=rows, mismatches=[], inline=dict(ranges=[[2, 5]], split_prefixes=[]))
        self.assertEqual(c_inline.measured_ranges("engine.c", report), [[2, 5]])
        with self.assertRaises(ValueError):
            c_inline.measured_ranges("other.c", report)
        for bad in ([], rows[:1], rows[::-1], rows + rows, [dict(rows[0], marked_size=5), rows[1]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                c_inline.measured_ranges("engine.c", dict(report, widened_branches=bad))
        with self.assertRaises(ValueError):
            c_inline.measured_ranges("engine.c", dict(report, mismatches=[{}]))

    def test_inline_audit_keeps_port_intrinsics_separate_from_explicit_io(self):
        contract = ('#pragma aux port_word "outpw_";\n'
                    '#pragma intrinsic(outpw);\n'
                    'void select(unsigned p, unsigned v) { outpw(p, v); }\n')
        self.assertFalse(c_inline.has_inline_asm(contract))
        self.assertTrue(c_inline.has_inline_asm(contract + '#pragma aux koutp = "out dx,al"'))

    def test_inline_audit_distinguishes_register_contracts_from_code(self):
        identity = '#pragma aux flag = "" parm nomemory [ch] value [ch] modify exact [];'
        far_call = ("#pragma aux convert parm [eax] [edx] [ebx] value [dx eax] "
                    "modify exact [eax edx ebx ecx];")
        self.assertFalse(c_inline.has_inline_asm(identity + "\n" + far_call))
        self.assertFalse(c_inline.has_inline_asm(identity.replace("exact", "exact nomemory")))
        for change in (identity.replace("value [ch]", "value [cl]"),
                       identity.replace("= ", '= "nop" '),
                       identity.replace("= ", "= 0x90 "),
                       identity.replace("= ", "= \\\n  "),
                       identity.replace("exact []", "exact [eax]"),
                       far_call.replace("parm", '= "mov eax,edx" parm'),
                       identity + '\n#pragma aux more = "nop";',
                       far_call + "\nvoid f(void) { _asm nop }"):
            with self.subTest(change=change):
                self.assertTrue(c_inline.has_inline_asm(change))

    def test_calendar_register_contracts_cannot_hide_instructions(self):
        for suffix in ("modify exact [eax]", "= parm [ch] value [ch] modify exact []",
                       "= parm [edi] value [edi] modify exact []",
                       "= parm [edx] value [edx] modify exact [edx]",
                       "= parm nomemory [dl] value [edx] modify exact []"):
            line = "#pragma aux state " + suffix + ";"
            self.assertFalse(c_inline.has_inline_asm(line))
            for bad in (line.replace("state ", 'state = "ret" '), line.replace("modify", "0x90 modify"),
                        line.replace(";", ' "nop";'), line.replace("modify", "\\\nmodify"),
                        line + "\n#pragma aux body = 0x90;"):
                with self.subTest(bad=bad):
                    self.assertTrue(c_inline.has_inline_asm(bad))
        self.assertTrue(c_inline.has_inline_asm("#pragma aux state = parm [eax] value [ebx] modify exact [];"))

    def test_empty_runtime_constraints_do_not_admit_code(self):
        for suffix in ("modify exact [eax edx ebx]", "modify exact [eax edx]",
                       '"strlen_" modify exact [eax]', "= parm [eax] [edx] modify exact []",
                       "= parm [ebx] [eax] value [ebx] modify exact []",
                       "= value [edi] modify exact []", "= parm [edx] modify exact []",
                       '"*" parm [eax] [edx] value [eax] modify exact [eax edx]',
                       '"*" parm [eax] [edx] modify exact [eax edx]',
                       "= parm nomemory [edx] value [edx] modify exact nomemory []",
                       "= parm [8087] value [8087] modify exact []",
                       "= parm [bx] value [bx] modify exact []",
                       "= parm [cl] value [ecx] modify exact []",
                       "= parm [dl] value [edx] modify exact []",
                       "= parm nomemory [al] value [al] modify exact []",
                       "= parm [cl] value [cl] modify exact []",
                       "= parm [bl] value [bl] modify exact []"):
            line = "#pragma aux binding " + suffix + ";"
            with self.subTest(line=line):
                self.assertFalse(c_inline.has_inline_asm(line))
                for body in ('"nop" ', "0x90 ", "\\\n", '"mov eax,ebx" '):
                    self.assertTrue(c_inline.has_inline_asm(line.replace("modify", body + "modify")))
        for binding in ("[cl] value [ch]", "[cl] value [edx]", "[dl] value [ecx]", "[eax] [edx] value [edx]"):
            self.assertTrue(c_inline.has_inline_asm(f"#pragma aux f = parm {binding} modify exact [];"))

    def test_external_name_only_is_not_an_inline_body(self):
        alias = '#pragma aux cinema "track_";'
        self.assertFalse(c_inline.has_inline_asm(alias))
        self.assertFalse(c_inline.has_inline_asm('#pragma aux decimal "*";'))
        self.assertTrue(c_inline.has_inline_asm('#pragma aux decimal "*" = "fchs";'))
        for change in ('#pragma aux cinema = "nop";', '#pragma aux cinema "track_" = 0x90;',
                       alias + '\n#pragma aux extra = "ret";', alias + '\n_asm nop'):
            with self.subTest(change=change):
                self.assertTrue(c_inline.has_inline_asm(change))

    def test_only_simple_inactive_release_helpers_are_omitted(self):
        helper = '#pragma aux video = "int 10h" parm [eax]'
        source = '#ifdef RELEASE_EU\n' + helper + '\n#endif\n'
        for define in ("", "/dRELEASE_EU", "/dUNKNOWN"):
            self.assertTrue(c_inline.has_inline_asm(source, define))
        for define in ("/dRELEASE_US", "/dRELEASE_SEPT"):
            self.assertFalse(c_inline.has_inline_asm(source, define))
            for changed in (source + helper, source + '__asm nop',
                            '#define RELEASE_EU 1\n' + source,
                            source.replace("#ifdef RELEASE_EU", "#if defined(RELEASE_EU)"),
                            source.replace("#endif", "#else\n" + helper + "\n#endif"),
                            source.replace(" parm", " \\\n parm")):
                with self.subTest(define=define, changed=changed):
                    self.assertTrue(c_inline.has_inline_asm(changed, define))

    def test_joystick_contract_has_no_inline_instructions(self):
        decl = "#pragma aux JoyStick_Vals modify exact [eax ebx ecx edx esi edi];"
        self.assertFalse(c_inline.has_inline_asm(decl))
        for changed in (decl.replace("modify", '= "in al,dx" modify'),
                        decl.replace("modify", "= 0xec modify"),
                        decl.replace("esi edi", "esi ebp"),
                        decl.replace(";", ' "nop";'), decl + "\n__asm nop"):
            with self.subTest(changed=changed):
                self.assertTrue(c_inline.has_inline_asm(changed))

    def test_sound_cache_declaration_cannot_hide_code(self):
        decl = ('#pragma aux reserveSound "allocache_" parm [ebx] [eax] [edx] '
                'value [ebx] modify exact [eax ebx edx];')
        self.assertFalse(c_inline.has_inline_asm(decl))
        for changed in (decl.replace("parm", '= "nop" parm'), decl.replace("parm", "= 0x90 parm"),
                        decl.replace("value [ebx]", "value [eax]"), decl.replace("eax ebx edx", "eax edx"),
                        decl.replace(";", ' "nop";'), decl + "\n__asm nop"):
            with self.subTest(changed=changed):
                self.assertTrue(c_inline.has_inline_asm(changed))

    def test_serial_silence_counter_contract_cannot_hide_code(self):
        decl = "#pragma aux InitSerial parm [ecx] value [eax] modify exact [eax gs];"
        self.assertFalse(c_inline.has_inline_asm(decl))
        for changed in (decl.replace("parm", '= "nop" parm'), decl.replace("parm", "= 0x90 parm"),
                        decl.replace("[ecx]", "[edx]"), decl.replace("eax gs", "eax fs"),
                        decl.replace(";", ' "nop";'), decl + "\n__asm nop"):
            with self.subTest(changed=changed):
                self.assertTrue(c_inline.has_inline_asm(changed))

    def test_edx_clobber_does_not_hide_an_inline_body(self):
        decl = "#pragma aux tzset modify [edx];"
        self.assertFalse(c_inline.has_inline_asm(decl))
        for changed in (decl.replace("modify", '= "nop" modify'),
                        decl.replace("modify", "= 0x90 modify"),
                        decl.replace(";", ' "nop";'), decl + "\n__asm nop",
                        decl + "\n#pragma aux other = 0x90;"):
            with self.subTest(changed=changed):
                self.assertTrue(c_inline.has_inline_asm(changed))

    def test_nonreturning_declaration_has_no_inline_instructions(self):
        self.assertFalse(c_inline.has_inline_asm("#pragma aux __exit aborts;"))
        for directive in ('= "int 21h" aborts;', '= 0xcc aborts;', 'aborts = "nop";',
                          'aborts;\n#pragma aux other = 0x90;', 'aborts; _asm nop'):
            with self.subTest(directive=directive):
                self.assertTrue(c_inline.has_inline_asm("#pragma aux __exit " + directive))

    def test_dos_stack_header_is_required_and_part_of_the_inline_proof(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            src = root / "module.c"
            src.write_text('#include <malloc.h>\n')
            with self.assertRaisesRegex(ValueError, "requires Watcom"):
                c_inline.expanded_source(src)
            (root / "H").mkdir()
            header = root / "H" / "malloc.h"
            header.write_bytes(b'#pragma aux helper = "nop";\r\n')
            with self.assertRaisesRegex(ValueError, "Unexpected Watcom"):
                c_inline.expanded_source(src, watcom=root)
            with patch.object(c_inline, "MALLOC_HEADER_SHA256", c_restoration.digest(header)):
                source = c_inline.expanded_source(src, watcom=root)
                self.assertIn('helper = "nop"', source)
                self.assertTrue(c_inline.has_inline_asm(source))
                header.write_bytes(header.read_bytes() + b" ")
                with self.assertRaisesRegex(ValueError, "Unexpected Watcom"):
                    c_inline.expanded_source(src, watcom=root)

    def test_inline_audit_includes_local_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            src = Path(directory) / "module.c"
            hdr = src.with_name("helper.h")
            src.write_text('#include "helper.h"\n// __asm\n')
            hdr.write_text('/* #pragma aux foo = "nop" */\n')
            self.assertFalse(c_inline.has_inline_asm(c_inline.expanded_source(src)))
            hdr.write_text('#pragma aux fn = "int 5"\n')
            self.assertTrue(c_inline.has_inline_asm(c_inline.expanded_source(src)))
            hdr.write_text('#include "helper.h"\n')
            with self.assertRaisesRegex(ValueError, "Recursive"):
                c_inline.expanded_source(src)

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
            # Changing a different function must invalidate the whole assembled reference.
            with self.assertRaisesRegex(ValueError, "reference size or SHA-256"):
                c_restoration.link_code_section(
                    obj, unit, "powerslave-us-retail",
                    {"references": {"demo.s": bytes([ref_code[0] ^ 1]) + ref_code[1:]}}, spans, debug
                )

            spans["extra_sources"][0]["relocations"] = [[4, 3, 0x12345678]]
            with self.assertRaisesRegex(ValueError, "relocation sites"):
                c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, debug)

            c_restoration.assemble = lambda *args, **kwargs: b"\xcc\xc3\xb8\x78\x56\x34\x12\x90"
            spans["extra_sources"][0]["relocations"] = [[3, 3, 0x12345678]]
            spans["extra_sources"][0]["sha256"] = sha256(c_restoration.assemble()).hexdigest()
            with self.assertRaisesRegex(ValueError, "byte mismatch"):
                c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, debug)
        finally:
            c_restoration.assemble = orig_assemble
            c_restoration.select_nasm = orig_nasm

    def test_batch_assembles_only_partial_units_once_with_release_bindings(self):
        release = "test"
        units = [
            {"name": "a", "span": {release: "a.s"}, "functions": ["A_"]},
            {"name": "other", "span": "a.s", "functions": ["B_"]},
            {"name": "whole", "span": "b.s", "functions": {release: None}},
            {"name": "named", "span": "c.asm", "functions": ["C_"]},
        ]
        a = dict(source="a.s", bindings={"CODE_ORG": 12}, size=1, offset=12, sha256="a")
        spans = {"extra_sources": [a], "c.asm": [19, 2, "c"]}
        with patch.object(c_restoration, "assemble_spans", return_value=[(a, b"a")]) as run:
            refs = c_restoration.assemble_references(units, release, spans, "nasm", "tmp", 4)
        self.assertEqual(refs, {"a.s": b"a"})
        self.assertEqual(list(run.call_args.args[2]), [
            a, dict(source="c.asm", bindings={}, size=2, offset=19, sha256="c")
        ])
        self.assertEqual(run.call_args.args[3], 4)
        with self.assertRaisesRegex(ValueError, "worker"):
            c_restoration.verify_c_restoration(jobs=0)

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
            spans["extra_sources"][0]["sha256"] = sha256(c_restoration.assemble()).hexdigest()
            with self.assertRaisesRegex(ValueError, "size 4 != expected 2"):
                c_restoration.link_code_section(obj, unit, "powerslave-us-retail", {}, spans, debug)
        finally:
            c_restoration.assemble = orig_assemble
            c_restoration.select_nasm = orig_nasm

    def test_only_the_next_public_can_own_a_trailing_dispatch_table(self):
        unit = {"name": "demo", "span": "demo.s", "functions": ["prior_"]}
        # Leave a three-byte LEA before two pointers. The CODE contribution
        # itself need not be aligned, even though the table is at offset 4.
        base = 0x10003

        def check(*, body=b"\xc3", padding=b"\x8d\x40\0", opcode=b"\x2e\xff\x24\x85",
                  target=20, table=4, loader=True, mutate=None, marked=True, bound=22, prior=b"\xc3"):
            obj = build_synthetic_obj(body, publics=(("prior_", 0),))
            code = (prior + padding + pack("<II", base + target, base + 21)
                    + opcode + pack("<I", base + table) + b"\xc3\xc3\xc3")
            debug = FakeDebug([(base + off, 1, 0, 0, name) for off, name in
                               ((0, b"prior_"), (12, b"switch_"), (bound, b"after_"))])
            rows = [[site, 7, 16, 1, base + value, base // 4096]
                    for site, value in ((4, target), (8, 21), (16, table))]
            if mutate:
                mutate(rows)
            span = dict(source="demo.s", offset=base, size=len(code),
                        sha256=sha256(code).hexdigest(), relocations=rows)
            if marked:
                span["data_ranges"] = [dict(offset=len(prior), size=len(padding), kind="alignment"),
                                       dict(offset=4, size=8, kind="dispatch_targets")]
            info = {"references": {"demo.s": code}}
            if loader:
                info["loader"] = [(base + site, *fields) for site, *fields in rows]
            ranges = []
            result = c_restoration.link_code_section(obj, unit, "demo", info, {"extra_sources": [span]},
                                                     debug, matched_ranges=ranges)
            return result, ranges

        for index in (0x85, 0x95):
            self.assertEqual(check(opcode=b"\x2e\xff\x24" + bytes([index])), ((b"\xc3", 1), [(base, 1)]))
        for args in (8, 12):
            ret = b"\xc2" + pack("<H", args)
            self.assertEqual(check(body=ret, prior=ret, padding=b"\x90"), ((ret, 3), [(base, 3)]))
        for body, prior in ((b"\xc2\x08\0", b"\xc2\x0c\0"),
                            (b"\xc2\x0c", b"\xc2\x0c\0"),
                            (b"\xc2\x06\0", b"\xc2\x06\0"),
                            (b"\xc2\0\0", b"\xc2\0\0"),
                            (b"\xca\x08\0", b"\xca\x08\0")):
            with self.subTest(body=body, prior=prior), self.assertRaises(ValueError):
                check(body=body, prior=prior, padding=b"\x90")
        for bad in (dict(loader=False), dict(marked=False), dict(body=b"\x90"),
                    dict(body=b"\xc3\x90"), dict(padding=b"\x8d\x40\x01"),
                    dict(target=0), dict(target=22), dict(bound=20), dict(table=8),
                    dict(opcode=b"\x2e\xff\x24\xa5"), dict(opcode=b"\x2e\xff\x24\x45"),
                    dict(opcode=b"\x2e\xff\x14\x85"), dict(opcode=b"\x3e\xff\x24\x85"),
                    dict(mutate=lambda rows: rows.pop(1)), dict(mutate=lambda rows: rows.pop(2)),
                    dict(mutate=lambda rows: rows[0].__setitem__(3, 3)),
                    dict(mutate=lambda rows: rows[1].__setitem__(4, base + 20)),
                    dict(mutate=lambda rows: rows[2].__setitem__(2, 0))):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check(**bad)

    def test_adjacent_dispatch_tables_need_two_independently_bounded_users(self):
        # A five-pointer run is partitioned by two following switches of
        # three and two cases. Only the four-byte prior body can earn credit.
        base = 0x10007
        unit = {"name": "demo", "span": "demo.s", "functions": ["prior_"]}
        prior = b"\x31\xc0\x40\xc3"
        obj = build_synthetic_obj(prior, publics=(("prior_", 0),))

        def check(*, cmp1=2, cmp2=1, split=16, opcode=0xa0, shift=2, branch=15,
                  bound=74, target=47, extra=None, mutate=None, eax=False):
            code = (prior + pack("<5I", base + target, *([base + 73] * 4))
                    + b"\x66\x3d" + pack("<H", cmp1) + b"\x0f\x87" + pack("<i", 13)
                    + b"\x25\xff\xff\0\0\x2e\xff\x24\x85" + pack("<I", base + 4) + b"\xc3"
                    + b"\x66\x83\xff" + bytes([cmp2]) + b"\x0f\x87" + pack("<i", branch)
                    + b"\x31\xc0\x66\x89\xf8\xc1\xe0" + bytes([shift, 0x2e, 0xff, opcode])
                    + pack("<I", base + split) + b"\xc3" + pack("<I", base + 4))
            if eax:
                # Keep both relocation sites fixed while changing the index forms.
                def jump(bound, offset):
                    return (b"\x83\xf8" + bytes([bound]) + b"\x0f\x87"
                            + pack("<i", offset) + b"\x2e\xff\x24\x85")
                code = (code[:24] + b"\x90" * 6 + jump(cmp1, 8) + code[43:48]
                        + b"\x90" * 8 + jump(cmp2, branch - 7) + code[69:])
            rows = [[i, 7, 16, 1, base + n, base // 4096] for i, n in
                    ((4, target), (8, 73), (12, 73), (16, 73), (20, 73), (43, 4), (69, split))]
            if extra:
                rows.append([extra, 7, 16, 1, base + 4, base // 4096])
            if mutate:
                mutate(rows)
            debug = FakeDebug([(base + off, 1, 0, 0, name) for off, name in
                               ((0, b"prior_"), (24, b"switch_"), (bound, b"after_"))])
            span = dict(source="demo.s", offset=base, size=len(code),
                        sha256=sha256(code).hexdigest(), relocations=rows,
                        data_ranges=[dict(offset=4, size=20, kind="dispatch_targets")])
            info = {"references": {"demo.s": code}, "loader": [(base + i, *d) for i, *d in rows]}
            return c_restoration.link_code_section(obj, unit, "demo", info, {"extra_sources": [span]}, debug)

        self.assertEqual(check(), (prior, len(prior)))
        self.assertEqual(check(cmp1=1, cmp2=2, split=12), (prior, len(prior)))
        self.assertEqual(check(eax=True), (prior, len(prior)))
        for bad in (dict(cmp1=1), dict(cmp2=2), dict(cmp2=0xff), dict(split=12),
                    dict(split=17), dict(shift=3), dict(opcode=0x90), dict(branch=16),
                    dict(eax=True, cmp1=1), dict(eax=True, cmp2=0xff), dict(eax=True, split=8),
                    dict(eax=True, branch=16), dict(eax=True, mutate=lambda rows: rows.pop(-1)),
                    dict(target=3), dict(bound=73), dict(extra=74),
                    dict(mutate=lambda rows: rows[-1].__setitem__(2, 0)),
                    dict(mutate=lambda rows: rows.pop(-1)), dict(mutate=lambda rows: rows.pop(-2)),
                    dict(mutate=lambda rows: rows.pop(1))):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check(**bad)

    def test_scanned_sprite_tag_switch_belongs_to_the_next_public(self):
        boundary = c_restoration._following_dispatch_start
        for count, pad in ((40, 0), (38, 1)):
            values = pack("<H", 938) + b"".join(pack("<H", i) for i in reversed(range(count - 2)))
            table = 4 + len(values)
            end = table + count * 4
            scan, jump = end + 20, end + 34
            first = jump + 4
            tail = (bytes.fromhex("8d 42 c3 3d aa 03 00 00 0f 87") + pack("<i", first + 1 - (scan - 6))
                    + b"\xb9" + pack("<I", count) + b"\xbf" + pack("<I", 4)
                    + bytes.fromhex("f2 66 af 6b c6 2b 2e ff 24 8d") + pack("<I", table))
            slots = [(table + i * 4, first if i else first + 1) for i in range(count)]
            code = ((b"\x90" * (3 - pad) + b"\xc3" + b"\x90" * pad)
                    + values + b"".join(pack("<I", dest) for _, dest in slots) + tail + b"\xc3\xc3")
            rows = [[a, 7, 0, 1, b, 0] for a, b in slots + [(scan, 4), (jump, table)]]
            ranges = [dict(offset=3, size=1, kind="alignment")] if pad else []
            ranges += [dict(offset=4, size=len(values), kind="switch_values"),
                       dict(offset=table, size=count * 4, kind="dispatch_targets")]
            span = dict(offset=0, size=len(code), relocations=rows, data_ranges=ranges,
                        source="init.s" if count == 40 else "init_early.s")
            desc = {a: tuple(d[:-1]) for a, *d in rows}
            tables = {"span_row": span, "descriptors": desc}
            entries = [(0, "InitSectFlag_"), (end, "ProcessSpriteTag_")]
            self.assertEqual(boundary(tables, code, entries, 0, end), 4 - pad)
            for off in (3 - pad, 4, end + 4, end + 8, end + 10, scan - 5, scan - 1,
                        scan + 4, scan + 6, jump - 1):
                changed = bytearray(code)
                changed[off] ^= 0x40
                with self.subTest(count=count, offset=off):
                    self.assertEqual(boundary(tables, changed, entries, 0, end), end)
            own = [(0, "InitSectFlag_"), (end, "Unrelated_")]
            self.assertEqual(boundary(tables, code, own, 0, end), end)
            mismatch = dict(span, source="init_early.s" if count == 40 else "init.s")
            self.assertEqual(boundary(dict(tables, span_row=mismatch), code, entries, 0, end), end)
            with self.assertRaisesRegex(ValueError, "Switch case IDs"):
                boundary(tables, code[:4] + b"\0\0" + code[6:], entries, 0, end)
            for off in (scan, jump):
                bad = {k: v for k, v in desc.items() if k != off}
                self.assertEqual(boundary(dict(tables, descriptors=bad), code, entries, 0, end), end)
            with self.assertRaisesRegex(ValueError, "Dispatch pointer"):
                boundary(dict(tables, descriptors={**desc, table: (7, 0, 1, first)}),
                         code, entries, 0, end)

    def test_sector_table_reordered_after_a_local_return(self):
        # Both sector switches check AX and jump through zero-extended
        # EDX. September also reloads the speed argument before MOV DX,AX.
        boundary = c_restoration._following_dispatch_start
        offsets = bytes.fromhex("89 f5 c1 e5 03 01 f5 c1 e5 02 01 f5 89 44 24")
        for setup, slot in (("31 d2 66 89 c2 6b 44 24 54 64", 0x58),
                            ("31 d2 8b 5c 24 54 66 89 c2 6b c3 64", 0x4c)):
            tail = bytes.fromhex(setup) + offsets + bytes([slot]) + bytes.fromhex("2e ff 24 95")
            guard = bytes.fromhex("66 3d 01 00 0f 87") + pack("<i", len(tail) + 6) + tail
            site = 12 + len(guard)
            code = (b"\x90\x90\x90\xc3" + pack("<II", site + 4, site + 5)
                    + guard + pack("<I", 4) + b"\xc3\xc3\xc3")
            rows = [[a, 7, 0, 1, b, 0] for a, b in ((4, site + 4), (8, site + 5), (site, 4))]
            span = dict(offset=0, size=len(code), relocations=rows,
                        data_ranges=[dict(offset=4, size=8, kind="dispatch_targets")])
            tables = {"span_row": span, "descriptors": {a: tuple(d[:-1]) for a, *d in rows}}
            entries = [(0, "exec_"), (12, "process_")]
            self.assertEqual(boundary(tables, code, entries, 0, 12, require_bound=True), 4)
            for off in range(12, site):
                changed = bytearray(code)
                changed[off] ^= 0x40
                with self.subTest(slot=slot, offset=off):
                    self.assertEqual(boundary(tables, changed, entries, 0, 12, require_bound=True), 12)

    def test_shared_jump_before_an_unselected_dispatch(self):
        # The compiler omits gap_ and the final switch, so its return jump
        # is two bytes shorter in distance. The NOP and both pointers remain
        # with switch_ in the alternative assembly and earn no credit.
        base = 0x10003
        unit = {"name": "demo", "span": "demo.s", "functions": ["owner_", "caller_"], "shared_returns": 1}
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
owner_:
    push ebx
common:
    pop ebx
    ret
gap_:
    nop
    ret
caller_:
    push ebx
    {disp32} jmp common
    nop
slot0:
    .long first
slot1:
    .long second
switch_:
    cmp si, 1
    {disp32} ja default_case
    xor eax, eax
    mov ax, si
    jmp dword ptr cs:[eax*4 + slot0]
first:
    ret
second:
    ret
default_case:
    ret
ps_module_end:
"""
        owner = b"\x53\x5b\xc3"
        raw = owner + b"\x53\xe9" + pack("<i", -8)
        ref = (owner + b"\x90\xc3\x53\xe9" + pack("<i", -10) + b"\x90"
               + pack("<II", base + 43, base + 44)
               + bytes.fromhex("66 83 fe 01 0f 87 0f 00 00 00 31 c0 66 89 f0 2e ff 24 85")
               + pack("<I", base + 12) + b"\xc3\xc3\xc3")
        entries = [(0, "owner_"), (3, "gap_"), (5, "caller_"), (20, "switch_")]
        debug = FakeDebug([(base + off, 1, 0, 0, name.encode()) for off, name in entries])
        rows = [[a, 7, 16, 1, base + b, base // 4096] for a, b in ((12, 43), (16, 44), (39, 12))]
        info = {"references": {"demo.s": ref}, "loader": [(base + a, *d) for a, *d in rows]}
        span = dict(source="demo.s", offset=base, size=len(ref), sha256=sha256(ref).hexdigest(),
                    bindings={"CODE_ORG": base}, relocations=rows, data_ranges=[
                        dict(offset=11, size=1, kind="alignment"),
                        dict(offset=12, size=8, kind="dispatch_targets"),
                    ])
        tables = {"span_row": span, "descriptors": {a: tuple(d[:-1]) for a, *d in rows}}
        boundary = c_restoration._following_dispatch_start
        self.assertEqual(boundary(tables, ref, entries, 5, 20), 20)
        transfer = [(1, raw[4:])]
        self.assertEqual(boundary(tables, ref, entries, 5, 20, transfer), 11)
        # An unrecognized register pair cannot justify a shared exit.
        unknown = bytearray(ref)
        unknown[22], unknown[34] = 0xf9, 0xc8
        self.assertEqual(boundary(tables, unknown, entries, 5, 20, transfer), 20)

        def check(body, text=source, data=span):
            obj = build_synthetic_obj(body, publics=(("owner_", 0), ("caller_", 3)))
            with tempfile.TemporaryDirectory() as tmp, patch.object(c_restoration, "ROOT", Path(tmp)):
                path = Path(tmp) / "src" / "demo.s"
                path.parent.mkdir()
                path.write_text(text, encoding="ascii")
                return c_restoration.link_code_section(obj, unit, "demo", info, {"extra_sources": [data]}, debug)

        self.assertEqual(check(raw), (raw, len(raw)))
        for body in (raw + b"\x90", raw[:5] + pack("<i", -10), raw[:4] + b"\xe8" + raw[5:]):
            with self.subTest(body=body), self.assertRaises(ValueError):
                check(body)
        with self.assertRaises(ValueError):
            check(raw, data=dict(span, data_ranges=span["data_ranges"][1:]))
        with self.assertRaises(ValueError):
            check(raw, text=source.replace(".long first", ".long owner_"))

    def test_scaled_switch_reloads_the_compared_index(self):
        base = 0x10003
        unit = {"name": "demo", "span": "demo.s", "functions": ["prior_"]}
        prior = b"\x31\xc0\x40\xc3"
        obj = build_synthetic_obj(prior, publics=(("prior_", 0),))

        def check(pattern, changes=()):
            dispatch = bytearray.fromhex(pattern)
            for i, value in changes:
                dispatch[i] = value
            site = 12 + len(dispatch)
            code = (prior + pack("<II", base + site + 4, base + site + 5) + dispatch
                    + pack("<I", base + 4) + b"\xc3\xc3\xc3\xc3")
            rows = [[i, 7, 16, 1, base + n, base // 4096] for i, n in
                    ((4, site + 4), (8, site + 5), (site, 4))]
            span = dict(source="demo.s", offset=base, size=len(code), sha256=sha256(code).hexdigest(),
                        relocations=rows, data_ranges=[dict(offset=4, size=8, kind="dispatch_targets")])
            debug = FakeDebug([(base + off, 1, 0, 0, name) for off, name in
                               ((0, b"prior_"), (12, b"switch_"), (site + 7, b"after_"))])
            info = {"references": {"demo.s": code}, "loader": [(base + i, *d) for i, *d in rows]}
            return c_restoration.link_code_section(obj, unit, "demo", info, {"extra_sources": [span]}, debug)

        stack = ("66 83 7c 24 0c 01 0f 87 11 00 00 00 "
                 "31 c0 66 8b 44 24 0c 2e ff 24 85")
        bx = ("66 83 fb 01 0f 87 18 00 00 00 "
              "31 c0 66 89 d8 8b 5c 24 14 30 ff 80 e3 80 2e ff 24 85")
        di = "66 83 ff 01 0f 87 0f 00 00 00 31 c0 66 89 f8 2e ff 24 85"
        si = "66 83 fe 01 0f 87 0f 00 00 00 31 c0 66 89 f0 2e ff 24 85"
        for pattern in (stack, bx, di, si):
            self.assertEqual(check(pattern), (prior, len(prior)))
        self.assertEqual(check(stack, ((4, 16), (18, 16))), (prior, len(prior)))
        for pattern, changes in (
            (di, ((2, 0xfe), (3, 2), (5, 0x86), (6, 16), (10, 0x90), (14, 0xf0), (18, 0x8d))),
            (si, ((2, 0xff), (3, 0), (3, 255), (12, 0x90), (14, 0xf8), (18, 0x8d))),
            (stack, ((2, 0x74), (4, 8), (5, 2), (5, 255), (7, 0x86), (8, 18),
                     (12, 0x90), (18, 4), (22, 0x8d))),
            (bx, ((2, 0xfa), (3, 2), (3, 255), (5, 0x86), (6, 25), (10, 0x90), (14, 0xc8),
                  (16, 0x44), (20, 0xc0), (22, 0xe0), (27, 0x8d))),
        ):
            for change in changes:
                with self.subTest(pattern=pattern, change=change), self.assertRaises(ValueError):
                    check(pattern, (change,))

    def test_switch_index_reloaded_after_a_frame_flag_test(self):
        base = 0x10003
        unit = {"name": "demo", "span": "demo.s", "functions": ["prior_"]}
        prior = b"\x31\xc0\x40\xc3"
        obj = build_synthetic_obj(prior, publics=(("prior_", 0),))

        def check(changes=(), *, target=64, table=4, extra=False):
            # Two cases and an unsigned default. The dispatcher saves DX at
            # +12, its scaled index at +4 and the frame flag at +8.
            dispatch = bytearray.fromhex(
                "89 54 24 0c 66 83 fa 01 0f 87 28 00 00 00 "
                "31 d2 66 8b 54 24 0c c1 e2 02 89 54 24 04 "
                "8b 54 24 10 30 f6 80 e2 80 89 54 24 08 "
                "8b 54 24 04 2e ff a2"
            )
            for i, value in changes:
                dispatch[i] = value
            code = (prior + pack("<II", base + target, base + 65) + dispatch
                    + pack("<I", base + table) + b"\xc3\xc3\xc3\xc3")
            rows = [[i, 7, 16, 1, base + n, base // 4096] for i, n in
                    ((4, target), (8, 65), (60, table))]
            if extra:
                rows.append([22, 7, 0, 1, 40, base // 4096])
            debug = FakeDebug([(base + off, 1, 0, 0, name) for off, name in
                               ((0, b"prior_"), (12, b"switch_"), (67, b"after_"))])
            span = dict(source="demo.s", offset=base, size=len(code),
                        sha256=sha256(code).hexdigest(), relocations=rows,
                        data_ranges=[dict(offset=4, size=8, kind="dispatch_targets")])
            info = {"references": {"demo.s": code}, "loader": [(base + i, *f) for i, *f in rows]}
            return c_restoration.link_code_section(obj, unit, "demo", info, {"extra_sources": [span]}, debug)

        self.assertEqual(check(), (prior, len(prior)))
        self.assertEqual(check(((3, 20), (20, 20), (27, 24), (44, 24))), (prior, len(prior)))
        for change in ((0, 0x8b), (3, 4), (6, 0xf8), (7, 2), (7, 0xff), (9, 0x86),
                       (10, 41), (14, 0x90), (20, 4), (23, 1), (24, 0x8b), (27, 12),
                       (31, 0xfc), (32, 0x90), (40, 4), (40, 5), (44, 8), (47, 0xa0)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check((change,))
        for bad in (dict(target=67), dict(table=8), dict(extra=True)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check(**bad)

    def test_absolute_target_and_both_pages_of_a_split_record(self):
        raw = b"\xb8\x00\x00\x00\x00\xc3"
        code = b"\xb8\x78\x56\x34\x12\xc3"
        obj = build_synthetic_obj(raw, externals=("_address",), fixups=((1, 1, False),))
        unit = {"name": "split", "span": "split.s"}
        records = [(4094, 7, 16, 3, 0x12345678, page) for page in (0, 1)]
        rows = c_restoration.module_records(records, 4093, 6)
        self.assertEqual(rows, [[1, 7, 16, 3, 0x12345678, page] for page in (0, 1)])
        span = dict(source="split.s", offset=4093, size=6, sha256=sha256(code).hexdigest(),
                    bindings={"_address": 0x12345678}, relocations=rows)

        def link(loader):
            return c_restoration.link_code_section(
                obj, unit, "demo", {"loader": loader}, {"extra_sources": [span]}, FakeDebug()
            )

        self.assertEqual(link(records), (code, 6))
        with self.assertRaisesRegex(ValueError, "descriptors"):
            link(records[:1])
        for index, value in ((1, 2), (2, 0), (3, 1), (4, 0x12345670)):
            changed = [list(rec) for rec in records]
            for rec in changed:
                rec[index] = value
            with self.subTest(index=index):
                with self.assertRaisesRegex(ValueError, "descriptors"):
                    link(changed)
                # A matching pair of wrong catalogs must still disagree with OMF.
                span["relocations"] = c_restoration.module_records(changed, 4093, 6)
                with self.assertRaisesRegex(ValueError, "LE target"):
                    link(changed)
                span["relocations"] = rows

    def test_duplicate_and_narrow_fixups_fail(self):
        raw = b"\xb8\x00\x00\x00\x00\xc3"
        fixup = (1, 1, False)
        unit = {"name": "test", "span": "test.s"}
        span = dict(source="test.s", offset=7, size=6, sha256=sha256(raw).hexdigest(),
                    bindings={"_address": 0}, relocations=[[1, 3, 0]])
        obj = build_synthetic_obj(raw, externals=("_address",), fixups=(fixup, fixup))

        def link():
            c_restoration.link_code_section(obj, unit, "demo", {}, {"extra_sources": [span]}, FakeDebug())

        with self.assertRaisesRegex(ValueError, "repeated absolute"):
            link()
        from dataclasses import replace
        narrow = replace(c_restoration.read_fixups(obj)[0], width=2, location=1)
        with patch.object(c_restoration, "read_fixups", return_value=[narrow]):
            with self.assertRaisesRegex(ValueError, "32-bit"):
                link()

    def test_instruction_sites_exclude_data_and_union_aliases(self):
        span = {"offset": 100, "size": 10}
        with patch.object(c_restoration, "module_data_ranges", return_value=[{"offset": 3, "size": 2}]):
            self.assertEqual(c_restoration.instruction_sites(
                [(101, 5), (102, 5), (101, 5)], {"extra_sources": [span]}), {101, 102, 105, 106})

    def test_only_staging_can_compile(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "BINB").mkdir()
            (root / "BIN").mkdir()
            (root / "BINB/wcc386.exe").write_bytes(b"cc")
            (root / "BIN/w32run.exe").write_bytes(b"run")
            runner = root / "dosbox.exe"
            pin = {key + "_sha256": sha256(value).hexdigest() for key, value in
                   (("wcc386", b"cc"), ("w32run", b"run"), ("dosbox", b"classic"),
                    ("dosbox_staging", b"staging"))}
            runner.write_bytes(b"classic")
            with self.assertRaisesRegex(ValueError, "DOSBox Staging"):
                c_restoration.verify_toolchain(root, runner, {"compiler": pin})
            runner.write_bytes(b"staging")
            self.assertEqual(c_restoration.verify_toolchain(root, runner, {"compiler": pin})[2],
                             runner.resolve())

    def test_staging_requires_new_pass_and_exit(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            marker = work / "done.txt"
            for status, rc in ((None, 0), ("FAIL", 0), ("PASS", 1), ("PASS", 0)):
                marker.write_text("PASS")

                def run(cmd, **kwargs):
                    self.assertFalse(marker.exists())
                    self.assertEqual(kwargs["env"]["SDL_VIDEODRIVER"], "dummy")
                    self.assertEqual(kwargs["env"]["SDL_AUDIODRIVER"], "dummy")
                    self.assertEqual(kwargs["cwd"], work)
                    if status:
                        marker.write_text(status)
                    return c_restoration.subprocess.CompletedProcess(cmd, rc, b"", b"")

                with self.subTest(status=status, rc=rc), patch.object(c_restoration.subprocess, "run", run):
                    if status == "PASS" and rc == 0:
                        c_restoration.run_dosbox_batch("runner", work)
                    else:
                        with self.assertRaisesRegex(RuntimeError, "Staging failed"):
                            c_restoration.run_dosbox_batch("runner", work)

    def test_staging_reserves_one_slot_per_checkout(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(c_restoration, "ROOT", Path(temp)):
            with c_restoration.compiler_slot():
                with self.assertRaisesRegex(RuntimeError, "active"):
                    with c_restoration.compiler_slot():
                        self.fail("concurrent compiler")
            with c_restoration.compiler_slot():
                pass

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
