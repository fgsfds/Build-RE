from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges

class RadixDigits(unittest.TestCase):
    def setUp(self):
        self.span=dict(offset=0,size=38,relocations=[],data_ranges=[dict(offset=0,size=37,kind="radix_digits")])
        self.alphabet=b"0123456789abcdefghijklmnopqrstuvwxyz\0"
    def test_base36_digits_are_data(self):
        module_data_ranges(self.span,self.alphabet+b"\xc3")
    def test_wrong_alphabet_or_incomplete_record_rejected(self):
        with self.assertRaisesRegex(ValueError,"base-36 alphabet"):
            module_data_ranges(self.span,self.alphabet.upper()+b"\xc3")
        self.span["data_ranges"][0]["size"]=36
        with self.assertRaisesRegex(ValueError,"base-36 alphabet"):
            module_data_ranges(self.span)
    def test_relocation_cannot_overlap_terminator(self):
        self.span["relocations"]=[[36,7,16,1,123,0]]
        with self.assertRaisesRegex(ValueError,"immutable radix"):
            module_data_ranges(self.span)
