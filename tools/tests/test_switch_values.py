from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges

class SwitchValues(unittest.TestCase):
    def setUp(self):
        self.span=dict(offset=0,size=8,relocations=[],data_ranges=[dict(offset=0,size=8,kind="switch_values")])
    def test_descending_case_ids(self):
        module_data_ranges(self.span,b"\x03\x00\x02\x00\x01\x00\x00\x00")
    def test_duplicate_unsorted_or_missing_zero_rejected(self):
        for values in ([3,2,2,0],[3,1,2,0],[4,3,2,1]):
            with self.assertRaisesRegex(ValueError,"distinct, descending"):
                module_data_ranges(self.span,b"".join(v.to_bytes(2,"little") for v in values))
    def test_incomplete_word_rejected(self):
        self.span["data_ranges"][0]["size"]=7
        with self.assertRaisesRegex(ValueError,"complete 16-bit"):
            module_data_ranges(self.span)
    def test_relocation_cannot_intersect_case_values(self):
        self.span["relocations"]=[[1,7,16,1,123,0]]
        with self.assertRaisesRegex(ValueError,"immutable switch"):
            module_data_ranges(self.span)
