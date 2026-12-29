"""ISA/table identity checks independent of any original executable input."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from struct import pack
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from emu387_data import extended80,layout_bytes
from source_modules import module_data_ranges

class EmulatorData(unittest.TestCase):
    def test_normal_reals_and_nearest_even(self):
        self.assertEqual(extended80("0"),bytes(10))
        self.assertEqual(extended80("1"),pack("<QH",1<<63,0x3fff))
        self.assertEqual(extended80("-0.5"),pack("<QH",1<<63,0xbffe))
        self.assertEqual(extended80(str(1+Fraction(1,2**64))),pack("<QH",1<<63,0x3fff))
        self.assertEqual(extended80(str(1+Fraction(3,2**64))),pack("<QH",(1<<63)+2,0x3fff))
    def test_pinned_typed_layouts(self):
        expected={
          "prefix":"849c9773c85018684209cafc3df29f79a18b304cd0ad8b996250f27607870dbe",
          "masks":"a350af5fb595cd9c22368e259dc2c12186bd1c60341ee48acc8bc72c26089f05",
          "atan":"17d5db8e6ad311e9aeb3b3ba68f9a56c15edc1c1dd3fdb612f653ae40d69fe70",
          "log":"c843bc99c064ec080fdc0862801df2e6241d6ddb39f20913dbeab2d789b7f74c",
          "sincos":"0542018f3a1b48be980abe34e4a6266ab6d4553059cd4fc6966441b5ec901dc3",
          "degree":"5ccca46b481e7acb728e0a2fc76598bb8d9fcfe8a99db429a6776e501a5fd80d",
          "exponential":"fd75406012757a7ec136371bbd24f9cd8b20027c76b3a67ad19c27d029f31adc"}
        for name,digest in expected.items():
            with self.subTest(layout=name):self.assertEqual(sha256(layout_bytes(name)).hexdigest(),digest)
    def test_immutable_layout_validation(self):
        data=layout_bytes("degree")
        span=dict(offset=0,size=len(data),relocations=[],data_ranges=[dict(offset=0,size=len(data),kind="emu387_data",layout="degree")])
        module_data_ranges(span,data)
        with self.assertRaisesRegex(ValueError,"typed layout"):module_data_ranges(span,bytes(len(data)))
        span["relocations"]=[[0,7,16,1,123,0]]
        with self.assertRaisesRegex(ValueError,"immutable emulator"):module_data_ranges(span,data)
    def test_alignment_exchange_must_preserve_register(self):
        span=dict(offset=2,size=2,relocations=[],data_ranges=[dict(offset=0,size=2,kind="alignment")])
        module_data_ranges(span,bytes.fromhex("87db"))
        for bad in ("87d9","871b"):
            with self.assertRaisesRegex(ValueError,"changes a register"):module_data_ranges(span,bytes.fromhex(bad))
