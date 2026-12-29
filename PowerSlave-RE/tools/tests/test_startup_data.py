from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges


class StartupData(unittest.TestCase):
    def span(self, kind, size, **kwargs):
        return dict(offset=0, size=size, relocations=[],
                    data_ranges=[dict(offset=0, size=size, kind=kind)], **kwargs)

    def test_notice_rejects_wrong_release_year(self):
        text = ("WATCOM C/C++32 Run-Time system. (c) Copyright by "
                "WATCOM International Corp. 1988-1994. All rights reserved.").encode()
        span = self.span("watcom_startup_notice", len(text),
                         bindings=dict(WATCOM_COPYRIGHT_LAST_YEAR=1994))
        module_data_ranges(span, text)
        span["bindings"]["WATCOM_COPYRIGHT_LAST_YEAR"] = 1995
        with self.assertRaisesRegex(ValueError, "Startup data"):
            module_data_ranges(span, text)
        span["bindings"]["WATCOM_COPYRIGHT_LAST_YEAR"] = 1996
        with self.assertRaisesRegex(ValueError, "copyright year"):
            module_data_ranges(span)

    def test_named_string_and_selector_initial_value(self):
        for kind, value in (("watcom_console_name", b"con\0"),
                            ("watcom_saved_ds", b"\0\0")):
            span = self.span(kind, len(value))
            module_data_ranges(span, value)
            with self.assertRaisesRegex(ValueError, "Startup data"):
                module_data_ranges(span, bytes([1]) * len(value))
            span["relocations"] = [[0, 7, 0, 1, 3, 0]]
            with self.assertRaisesRegex(ValueError, "startup data fields"):
                module_data_ranges(span)

    def test_anchor_requires_exact_single_relocation_and_value(self):
        span = self.span("watcom_begtext_anchor", 4)
        with self.assertRaisesRegex(ValueError, "relocated BEGTEXT"):
            module_data_ranges(span)
        span["relocations"] = [[0, 7, 0, 1, 3, 0]]
        module_data_ranges(span, b"\3\0\0\0")
        with self.assertRaisesRegex(ValueError, "BEGTEXT offset"):
            module_data_ranges(span, b"\4\0\0\0")
        span["relocations"].append(span["relocations"][0])
        with self.assertRaisesRegex(ValueError, "relocated BEGTEXT"):
            module_data_ranges(span)

    def test_anchor_rejects_wrong_object_or_partial_operand(self):
        span = self.span("watcom_begtext_anchor", 4)
        for row in ([0, 7, 0, 3, 3, 0], [-1, 7, 0, 1, 3, 0],
                    [0, 7, 16, 1, 3, 0]):
            span["relocations"] = [row]
            with self.assertRaisesRegex(ValueError, "relocated BEGTEXT"):
                module_data_ranges(span)
