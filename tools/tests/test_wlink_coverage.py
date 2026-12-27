"""Keep credit for partial modules separate from full native object checks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wlink_coverage import selected_sites


class NativeCoverageTests(unittest.TestCase):
    def setUp(self):
        self.entries = [(0, "first"), (4, "provisional"), (10, "last")]
        self.names = ["last", "first"]
        self.ranges = [(100, 6), (500, 4)]
        # Two data bytes in the last function are outside instruction coverage.
        self.sites = {100, 101, 104, 105, 500, 501, 502, 503}

    def test_native_offsets_follow_public_names_and_exclude_data_and_gaps(self):
        offsets = selected_sites(self.entries, 16, self.names, self.ranges, self.sites)
        self.assertEqual(offsets, {0, 1, 2, 3, 10, 11, 14, 15})

    def test_reject_aliases_missing_functions_and_incomplete_spans(self):
        for entries, names, ranges in [
            (self.entries + [(10, "alias")], self.names, self.ranges),
            (self.entries + [(12, "last")], self.names, self.ranges),
            (self.entries, ["last", "missing"], self.ranges),
            (self.entries, ["last", "last"], self.ranges),
            (self.entries, self.names, self.ranges[:1]),
            (self.entries, self.names, [(100, 5), (500, 4)]),
            (self.entries[1:], self.names, self.ranges),
            ([self.entries[0], self.entries[2], self.entries[1]], self.names, self.ranges),
        ]:
            with self.subTest(entries=entries, names=names, ranges=ranges), self.assertRaises(ValueError):
                selected_sites(entries, 16, names, ranges, self.sites)

    def test_reject_same_original_bytes_in_two_verified_entries(self):
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            selected_sites(self.entries, 16, self.names, [(100, 6), (102, 4)], set(range(100, 106)))

    def test_reject_credit_outside_verified_ranges(self):
        with self.assertRaises(ValueError):
            selected_sites(self.entries, 16, self.names, self.ranges, self.sites | {200})
