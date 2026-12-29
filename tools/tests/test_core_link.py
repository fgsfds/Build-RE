"""Check WLINK contribution layout and symbol scope without Watcom media."""
from pathlib import Path
import runpy
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core_link

verify = runpy.run_path(str(core_link.CORE / 'verify.py'))
MAP = r"""Memory Map
Module: first.obj(C:\first.c)
0001:00000000* start_
0002:00000000s _data
Module: next.obj(C:\next.c)
0002:00000004s _data
Module Segments
C:\first.c      _TEXT                 CODE           0001:00000000  ! 00000004
                _DATA                 DATA           0002:00000000  ! 00000004
C:\next.c       _TEXT                 CODE           0001:00000004  ! 00000001
                _DATA                 DATA           0002:00000004  ! 00000004
Imported Symbols
"""


def unit(size, publics):
    sections = [None, dict(name='_TEXT', cls='CODE', data=bytes(size)),
                dict(name='_DATA', cls='DATA', data=bytes(4))]
    return (sections, publics + [(2, 0, '_data')], [], []), publics, []


class LinkTests(unittest.TestCase):
    def setUp(self):
        self.modules = {'first': unit(4, [(1, 0, 'start_')]), 'next': unit(1, [])}

    def resolve(self, text):
        layout, symbols = verify['read_map'](text, list(self.modules))
        return verify['resolve'](self.modules, layout, symbols)

    def test_local_data_symbols_are_scoped_to_their_own_modules(self):
        exports, local = self.resolve(MAP)
        self.assertEqual(exports, {'start_': [1, 0]})
        self.assertEqual(local, {'first': {'_data': [2, 0]}, 'next': {'_data': [2, 4]}})

    def test_reject_changed_order_visibility_and_section_extent(self):
        for before, after in [('first.obj', 'next.obj'), ('00s _data', '00* _data'),
                              ('00s _data', '01s _data'), ('! 00000001', '! 00000004')]:
            with self.subTest(change=after), self.assertRaises(ValueError):
                self.resolve(MAP.replace(before, after))

    def test_flags_and_source_selection_affect_trial_identity(self):
        paths = [core_link.CORE / 'retail.lnk']
        flags = {'rtbits': '/ms /r'}
        digest = core_link.input_digest(paths, flags)
        self.assertNotEqual(digest, core_link.input_digest(paths, {'rtbits': '/mf /r'}))
        self.assertNotEqual(digest, core_link.input_digest([core_link.CORE / 'update.lnk'], flags))
