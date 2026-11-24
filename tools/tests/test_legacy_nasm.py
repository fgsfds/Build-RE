"""Exercise production backend routing with symbolic legacy prefixes."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build_powerslave

class LegacyNasm(unittest.TestCase):
    def test_word_store_and_repeat_order_use_legacy_backend(self):
        with TemporaryDirectory(prefix="ps-legacy-",dir=Path.cwd()) as directory:
            root=Path(directory);(root/"src").mkdir()
            (root/"src/prefix.legacy.asm").write_text("bits 32\norg CODE_ORG\nmov word [gs:eax], 0x1234\nrepne\nstosw\nret\n")
            with patch.object(build_powerslave,"ROOT",root):
                code=build_powerslave.assemble(build_powerslave.select_nasm(),root,"prefix.legacy.asm",CODE_ORG=0x123)
        self.assertEqual(code,bytes.fromhex("6665c7003412f266abc3"))
