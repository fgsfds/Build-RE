"""Check the map constraints used by the isolated sequence driver."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_frames_link import check_driver_storage, check_original_storage


class FrameStorageTests(unittest.TestCase):
    def test_release_arrays(self):
        for release, (variant, _) in RELEASE_DEFINES.items():
            players = 16 if variant == "sept" else 8
            debug = restored_debug(release)
            check_original_storage(debug, players)
            with self.assertRaises(ValueError):
                check_original_storage(debug, 24 - players)
            for module, key in (("engine.c", "_tsprite"), ("engine.c", "_sector"),
                                ("engine.c", "_sprite"), ("view.c", "_nCameray")):
                expected = debug.symbol(module, key, 3)
                shifted = tuple((a + 1, obj, m, kind, n) if obj == 3 and a == expected and n == key.encode()
                                else (a, obj, m, kind, n) for a, obj, m, kind, n in debug.globals)
                with self.subTest(release=release, key=key), self.assertRaises(ValueError):
                    check_original_storage(replace(debug, globals=shifted), players)

    def test_driver_arrays(self):
        sizes = {"tsprite": 258, "sprite": 129, "sector": 74, "eyelevel": 4,
                 "nShadowPic": 2, "nShadowWidth": 2}
        words = "tilesizx SeqBase FrameBase FrameSize FrameFlag ChunkFlag ChunkXpos ChunkYpos ChunkPict"
        sizes.update(dict.fromkeys(words.split(), 160))
        ints = "spritesortcnt nLocalPlayer nNetPlayerCount nCamerax nCameray initz"
        sizes.update(dict.fromkeys(ints.split(), 4))
        symbols = {}
        start = cursor = 128
        for name, length in sizes.items():
            symbols["_" + name] = (2, cursor)
            cursor += length
        bss = (2, start, cursor - start)
        check_driver_storage(symbols, bss)
        for name, length in sizes.items():
            key = "_" + name
            _, pos = symbols[key]
            for bad in ({key: (1, pos)}, {"_inside": (2, pos + length - 1)}, {key: (2, cursor)}):
                with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                    check_driver_storage({**symbols, **bad}, bss)
        with self.assertRaises(ValueError):
            check_driver_storage(symbols, (2, start, cursor - start - 1))


if __name__ == "__main__":
    unittest.main()
