"""Exercise the MACT compiler, archive, native link and inline assembly contracts."""

from copy import deepcopy
import contextlib
from io import StringIO
import json
from unittest import TestCase

import conventional
import link_libraries
import mact_layout as mact
from omf_contributions import contributions
from omf_fixups import Fixup
import restore


class MactTests(TestCase):
    def test_optional_profile_and_complete_selection(self):
        with contextlib.redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            restore.parse_args(["batch", "--finish", "--mact", "ga"])
        baseline = ["batch", "--finish", "--watcom110", "wc", "--apogee", "audio"]
        self.assertIsNone(restore.parse_args(baseline).mact)
        self.assertEqual(str(restore.parse_args(baseline + ["--mact", "ga"]).mact), "ga")
        with self.assertRaisesRegex(ValueError, "complete source-built MACT"):
            link_libraries.verify(None, {}, {}, None, mact_objects={})
        for enabled, modules in ((False, conventional.BASE_MODULES), (True, conventional.TRIAL_MODULES)):
            src = conventional.sources(mact=enabled)
            self.assertEqual("MACT/MAKEFILE" in src, enabled)
            lines = src["TRIAL.RSP"].lower().splitlines()
            self.assertEqual(set(conventional.expected_scope(mact=enabled)["modules"]), set(modules))
            for name in mact.MODULES:
                line = "file mact\\" + name.lower() + ".obj"
                self.assertEqual(lines.count(line), int(enabled))
                if enabled:
                    self.assertLess(lines.index(line), lines.index("library mact386.lib"))

    def test_empty_bss_does_not_hide_references_or_payload(self):
        lib = dict(link_libraries.members(mact.ARCHIVE.read_bytes()))
        for name in ("FILE_LIB", "MATHUTIL"):
            raw = lib[mact.layout_rows()[name]["member"]]
            before = contributions(name, raw)
            candidate = deepcopy(before)
            candidate[0][4]["attributes"] = 0xa9
            mact.check_empty_bss(before, deepcopy(candidate))
            changes = (
                lambda x: x[0][4].update(attributes=0x89),
                lambda x: x[0][4].update(data=b"x"),
                lambda x: x[1].append((5, 0, "_private")),
                lambda x: x[2].append((5, 0, "_published")),
                lambda x: x[4].append(Fixup(1, 0, 4, 9, False, (5, None), (0, 5), 0)),
            )
            for change in changes:
                after = deepcopy(candidate)
                change(after)
                with self.assertRaisesRegex(ValueError, "BSS"):
                    mact.check_empty_bss(before, after)

    def test_keyboard_instruction_requires_exact_relocation(self):
        helper = "ClearExtendedKeyPrefix"
        code = bytes.fromhex("31f6893500000000")
        sites = [(0, helper)]
        flags = {helper: code}
        self.assertEqual(mact.inline_total("VIDMSDOS", code, [(4, False, "_ExtendedKeyFlag", 0)],
                                           sites, flags), len(code))
        for fields in ([], [(4, True, "_ExtendedKeyFlag", 0)], [(4, False, "_unrelated", 0)],
                       [(4, False, "_ExtendedKeyFlag", 4)], [(3, False, "_ExtendedKeyFlag", 0)]):
            with self.assertRaisesRegex(ValueError, "relocation"):
                mact.inline_total("VIDMSDOS", code, fields, sites, flags)

    def test_timer_uses_bundled_compiler_and_counts_both_exit_paths(self):
        ledger = json.loads(mact.LEDGER.read_bytes())
        sites = [helper for _, helper in ledger["modules"]["TASK_MAN"]]
        self.assertEqual(sites.count("DisableInterrupts"), 7)
        self.assertEqual(sites.count("RestoreInterrupts"), 8)
        self.assertEqual(mact.read_measurements(ledger)["TASK_MAN"]["inline"], 37)
        self.assertEqual(ledger["modules"]["DEBUG"], [])
        ledger["bundled_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Stale"):
            mact.read_measurements(ledger)

    def test_zone_register_constraint_has_no_instruction_body(self):
        key = "MACT/ZONE.C"
        pragma = "#pragma aux fragment_in_edi = parm [edi] value [edi] modify exact [];"
        self.assertEqual(mact.sources()[key].count(pragma), 1)
        self.assertEqual(mact.helpers({key: pragma}), {})
        self.assertEqual(mact.AUX.sub("marker", pragma), pragma)
        body = pragma.replace("= parm", '= "nop" parm')
        self.assertEqual(mact.helpers({key: body})["fragment_in_edi"].strip(), '"nop"')
        for change in ("value [eax]", 'value [edi] "nop"'):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "Unmeasured"):
                mact.helpers({key: pragma.replace("value [edi]", change)})
        self.assertEqual(mact.read_measurements()["ZONE"],
                         dict(bytes=2367, compiler=2367, inline=0, assembly=0, expansions=0))

    def test_inline_sites_and_compiler_credit(self):
        rows = mact.read_measurements()
        self.assertEqual(sum(r["compiler"] for r in rows.values()), 15646)
        self.assertEqual(sum(r["inline"] for r in rows.values()), 224)
        self.assertEqual(sum(r["expansions"] for r in rows.values()), 25)
        self.assertTrue(all(r["compiler"] + r["inline"] == r["bytes"] for r in rows.values()))
        ledger = json.loads(mact.LEDGER.read_bytes())
        ledger["modules"]["MATHUTIL"][0][0] += 1
        with self.assertRaisesRegex(ValueError, "inline bytes"):
            mact.read_measurements(ledger)
        with self.assertRaisesRegex(ValueError, "already counted"):
            conventional.coverage({"mact_modules": rows}, rows, mact=True)
        with self.assertRaisesRegex(ValueError, "Unmeasured"):
            mact.helpers({"MACT/NEW.C": "__asm { nop }"})
