"""Complete Build ownership, marker alignment, ledger and OMF identity tests."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import engine110 as full
import link_enginera as link
import restoration_coverage as report
import restore
import verify_control as control


class CompleteBuildTests(unittest.TestCase):
    def test_original_object_records(self):
        for module in full.MODULES:
            blob = (control.INPUTS / "rides-again/enginera" / (module.name + ".OBJ")).read_bytes()
            records = link.comparable_records(blob)
            self.assertEqual(len(records), 1808 if module.name == "ENGINE" else 134)
            self.assertEqual(link.qualify_compilation(blob, blob, module.name), blob)
            with self.assertRaisesRegex(ValueError, "Invalid"):
                link.comparable_records(blob[:-1])
            with self.assertRaisesRegex(ValueError, "Invalid"):
                link.comparable_records(blob[:5] + bytes([blob[5] ^ 1]) + blob[6:])

    def test_omf_only_ignores_paths_case_and_dependency_time(self):
        def record(number, body):
            before = bytes([number]) + (len(body) + 1).to_bytes(2, "little") + body
            return before + bytes([-sum(before) & 255])

        def sample(name, time=b"DATE", fixup=b"old"):
            header = bytes([len(name)]) + name
            return (record(0x80, header) + record(0x88, b"\x80\xe9" + time + header)
                    + record(0x9d, fixup))

        original = sample(b"D:\\BUILD\\cache1d.c")
        changed = sample(b"C:\\CACHE1D.C", b"NEXT")
        self.assertIs(link.qualify_compilation(original, changed, "test"), changed)
        for bad in (sample(b"cache.c"), sample(b"cache1d.c", fixup=b"new"),
                    original + record(0x88, b"MORE"), record(0x80, b"\x04abc")):
            with self.assertRaises(ValueError):
                link.qualify_compilation(original, bad, "test")

    def test_probe_must_only_change_whole_inline_fields(self):
        sizes = {"short": 2, "long": 4}
        one = b"q\x01\x01\x02\x02\x02\x02r"
        two = b"q\x81\x81\x82\x82\x82\x82r"

        def run(a=one, b=two, fixup=3, labels=(), remaining=None):
            refs = [(fixup, False, "_field", 0)]
            samples = [(b"q123456r", refs, (), []),
                       (a, remaining or [], labels, []), (b, [], (), [])]
            with patch.object(full.link, "read_section", side_effect=samples):
                return full.measure(None, None, None, sizes)

        self.assertEqual(run(), [(1, "short"), (3, "long")])
        for bad in (dict(a=one[:-1]), dict(b=two.replace(b"\x82", b"\x81", 1)),
                    dict(fixup=4), dict(fixup=2), dict(labels=[(0, "new")]),
                    dict(remaining=[(3, True, "_other", 0)]),
                    dict(a=one.replace(b"q", b"x"), b=two.replace(b"q", b"x"))):
            with self.assertRaises(ValueError):
                run(**bad)

    def test_ledger_pins_both_sources_and_independent_widths(self):
        ledger = full.read_ledger()
        self.assertEqual(len(ledger["widths"]), 199)
        self.assertEqual(ledger["widths"]["copybufbyte"], 61)
        self.assertEqual(ledger["widths"]["koutp"], 1)
        changed = full.sources()
        changed["ENGINE.C"] += "\n"
        with self.assertRaisesRegex(ValueError, "Stale"):
            full.read_ledger(changed)
        with self.assertRaisesRegex(ValueError, "Unmeasured"):
            full.helpers({"test": '#pragma aux hidden = "nop"\n'})
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            full.helpers({"test": '#pragma aux foo =\\\n"nop"\\\n#pragma aux foo =\\\n"ret"\\\n'})

    def test_full_coverage_replaces_bundled_spans_once(self):
        ledger = full.read_ledger()
        compiled = sum(m.size for m in full.MODULES)
        included = [row for row in control.CODE
                    if any(m.base <= row[1] < m.base + m.size for m in full.MODULES)]
        total = sum(row[2] for row in included)
        extra = 9
        base = {key: 0 for _, key, _ in report.LABELS}
        base.update(c_spans=[{"span": row[0], "compiler_bytes_lower_bound": row[2] - 1,
                              "patch_bytes_upper_bound": 1} for row in included],
                    compiler_bytes_lower_bound=total - len(included),
                    patch_bytes_upper_bound=len(included),
                    standalone_code_bearing_bytes=total,
                    registered_pinned_object_bytes=total,
                    pinned_object_code_bytes_unattributed=compiled - total + extra,
                    whole_code_bearing_bytes=compiled + extra)
        result = full.coverage(base, ledger)
        self.assertEqual(report.counts(result), (120891, 0, 12189, 0, 0, extra))
        self.assertEqual(result["c_spans"], [])
        self.assertEqual(len(base["c_spans"]), len(included))
        self.assertEqual(result["compiled_modules"]["CACHE1D"]["inline"], 256)
        self.assertEqual(result["compiled_modules"]["ENGINE"]["expansions"], 1043)
        with self.assertRaises(ValueError):
            full.coverage(result, ledger)

    def test_compiler_selection_is_exclusive(self):
        for bad in (["batch", "kread", "--watcom110", "w11"],
                    ["batch", "--finish", "--watcom110", "w11", "--watcom11", "w11c"]):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                restore.parse_args(bad)
        args = restore.parse_args(["batch", "--finish", "--watcom110", "w11"])
        self.assertEqual(args.watcom110, Path("w11"))
        with self.assertRaisesRegex(ValueError, "both complete"):
            link.verify(None, None, {}, None, build_objects={"ENGINE": b"partial"})

    def test_complete_intervals_have_only_one_provider(self):
        with TemporaryDirectory() as temp, \
                patch.object(control, "CODE", [("kread", full.MODULES[0].base, 10, {})]), \
                patch.object(control, "compile_c_spans", return_value={}) as compile_units, \
                patch.object(control, "data_spans", return_value=[]):
            output = control.verify(None, None, Path(temp), complete_modules=full.MODULES)
            self.assertEqual(output, [])
            self.assertEqual(compile_units.call_args.args[0],
                             [control.ROOT / "src" / (n + ".c") for n in control.C_DATA_UNITS])
