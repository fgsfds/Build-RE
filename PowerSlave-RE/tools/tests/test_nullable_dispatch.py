"""Reject hidden unrelocated pointers in sparse audio dispatch data."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges

class NullableDispatch(unittest.TestCase):
    def setUp(self):
        self.span = dict(offset=0, size=8, relocations=[[0,7,16,1,123,0]],
                         data_ranges=[dict(offset=0,size=8,kind="nullable_dispatch_targets")])
        self.code = (123).to_bytes(4,"little") + bytes(4)
    def test_sparse_code_pointers(self):
        module_data_ranges(self.span,self.code)
    def test_nonzero_requires_relocation(self):
        with self.assertRaisesRegex(ValueError,"relocated targets or null"):
            module_data_ranges(self.span,self.code[:4]+(456).to_bytes(4,"little"))
    def test_relocation_cannot_point_to_null(self):
        with self.assertRaisesRegex(ValueError,"relocated targets or null"):
            module_data_ranges(self.span,bytes(8))
    def test_partial_and_noncode_relocations(self):
        for row in ([1,7,16,1,123,0],[0,7,16,3,123,0]):
            span=deepcopy(self.span);span["relocations"]=[row]
            with self.assertRaisesRegex(ValueError,"complete dispatch slot"):
                module_data_ranges(span,self.code)
    def test_incomplete_slots(self):
        self.span["data_ranges"][0]["size"]=7
        with self.assertRaisesRegex(ValueError,"whole pointer slots"):
            module_data_ranges(self.span)
