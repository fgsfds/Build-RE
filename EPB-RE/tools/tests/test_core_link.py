"""Check WLINK contribution layout and symbol scope without Watcom media."""
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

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

    def test_implicit_fpu_dependency_needs_a_provider_even_without_fixups(self):
        self.modules['next'][0][2].extend([None, '__8087', '_data'])
        exports, local = self.resolve(MAP)
        with self.assertRaisesRegex(ValueError, '__8087'):
            verify['check_externals'](self.modules, exports, local)
        exports['__8087'] = [2, 8]
        verify['check_externals'](self.modules, exports, local)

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

    def test_linked_game_instructions_use_the_exact_release_and_listing(self):
        controls = {('retail', 'tiles', 20): (11, 7), ('update', 'tiles', 20): (12, 10),
                    ('retail', 'tiles', 40): (6, 6)}
        placement = dict(source='tiles', address=20)
        measure = core_link.source_measure
        self.assertEqual(measure(placement, 'retail', {}, controls), (20, 11, 7))
        self.assertEqual(measure(placement, 'update', {}, controls), (20, 12, 10))
        self.assertEqual(measure(dict(placement, address=40), 'retail', {}, controls), (40, 6, 6))
        with self.assertRaisesRegex(ValueError, 'Missing qualified'):
            measure(dict(placement, address=40), 'update', {}, controls)
        with self.assertRaisesRegex(ValueError, 'instruction count'):
            measure(dict(placement, instruction_ranges=[[0, 8]]), 'retail', {}, controls)

    def test_library_member_order_and_direct_provider_are_distinct(self):
        inputs = core_link.link_inputs('file first.obj\nfile audio.lib(next)')
        self.assertEqual(list(inputs.items()), [('first', 'first.obj'), ('next', 'audio.lib')])
        self.assertEqual(core_link.unit_name('ll_man'), 'llman')
        archived = MAP.replace('next.obj(', 'audio.lib(')
        verify['read_map'](archived, list(inputs), inputs)
        mact = core_link.link_inputs('file first.obj\nfile mact.lib(next)')
        verify['read_map'](archived.replace('audio.lib', 'mact.lib'), list(mact), mact)
        with self.assertRaisesRegex(ValueError, 'Wrong provider'):
            verify['read_map'](archived, list(mact), mact)
        with self.assertRaisesRegex(ValueError, 'Wrong provider'):
            verify['read_map'](MAP, list(inputs), inputs)
        for text in ('file next.obj\nfile audio.lib(next)', 'file audio.lib()', 'file unknown.lib(x)'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                core_link.link_inputs(text)

    def test_archive_content_and_order_checked_beyond_map_names(self):
        payload = b'head' + bytes(11) + b'end'
        member = ({'name': r'C:\next.c'}, payload)
        omf = SimpleNamespace(members=lambda blob: [member], wlib_stamp=lambda blob: (10, 1))
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            (stage / 'audio.lib').write_bytes(payload)
            (stage / 'next.obj').write_bytes(b'headend')
            verify['check_archive'](stage, ['next'], omf)
            for names in ([], ['first'], ['next', 'extra']):
                with self.assertRaises(ValueError):
                    verify['check_archive'](stage, names, omf)
            (stage / 'next.obj').write_bytes(b'headeNd')
            with self.assertRaisesRegex(ValueError, 'differs'):
                verify['check_archive'](stage, ['next'], omf)
            omf.wlib_stamp = lambda blob: None
            with self.assertRaisesRegex(ValueError, 'time comment'):
                verify['check_archive'](stage, ['next'], omf)

    def test_build_members_have_source_evidence_without_link_credit(self):
        from c_restoration import registrations
        from restoration_build import load_units, staged_sources

        paths, flags = core_link.inputs({u['name']: u for u in registrations()},
                                        staged_sources(load_units()))
        names = {p.name for p in paths}
        self.assertTrue({'engine.c', 'build.h', 'builddos.h', 'pragmas.h',
                         'ves2.h', 'dosregs.h', 'cache1d.c', 'mmulti.c', 'mmulti.h'} <= names)
        for image in core_link.IMAGES.values():
            self.assertTrue(set(core_link.BUILD_MEMBERS).isdisjoint(core_link.object_names(image)))
            self.assertEqual(set(core_link.MACT_MEMBERS).intersection(core_link.object_names(image)),
                             {'tlibdos'})
        self.assertTrue({'mact.lbc', 'rgb.c', 'rgb.h', 'tokenlib.c', 'tlibdos.c', 'fpucw.c',
                         '_8087386.asm', 'crwd386.asm', 'chk8087.c'} <= names)
        self.assertTrue(set(core_link.MACT_MEMBERS) <= set(flags))

    def test_unlinked_mact_member_must_match_the_production_object(self):
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            build = stage / 'control'
            build.mkdir()
            (stage / 'debug.obj').write_bytes(b'changed')
            (build / 'debug.obj').write_bytes(b'original')
            with patch.dict(verify['check_mact_library'].__globals__, check_archive=lambda *args: None):
                with self.assertRaisesRegex(ValueError, 'production object differs for debug'):
                    verify['check_mact_library'](stage, build, None)

    def test_build_archive_and_every_member_require_independent_checks(self):
        members = core_link.BUILD_MEMBERS
        payload = b'head' + bytes(11) + b'end'
        records = [({'name': 'C:\\' + name + '.c'}, payload) for name in members]
        omf = SimpleNamespace(members=lambda blob: records, wlib_stamp=lambda blob: (10, 1))
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp)
            (stage / 'build.lib').write_bytes(payload)
            for name in members:
                (stage / (name + '.obj')).write_bytes(b'headend')
            with patch.object(verify['qualify_shared_engine'], 'compare') as compare:
                compare.return_value = dict(sections=[dict(bytes=10)], omf_fixups=7,
                    targets={'retail-1.0': [dict(le_sites=2)], 'update': [dict(le_sites=3)]})
                info = verify['check_build_library'](stage, omf)
                self.assertEqual(tuple(info), members)
                for name, call in zip(members, compare.call_args_list, strict=True):
                    _, sha, sections = verify['qualify_shared_engine'].BUILD_MODULES[name]
                    self.assertEqual(call.args, (stage / (name + '.obj'), sha, sections))
                self.assertEqual(info['engine']['le_sites']['update'], 3)
                records.reverse()
                with self.assertRaisesRegex(ValueError, 'Wrong WLIB member'):
                    verify['check_build_library'](stage, omf)

    def test_native_order_restarts_blocks_on_each_page(self):
        # At seven bytes each, 73 records occupy 511 bytes. The linker
        # writes record 74 first and starts a fresh block on page two.
        rows = [(1, 4 * i, 7, 0, 2, i) for i in range(74)]
        tail = [(1, 4096, 7, 0, 2, 9), (2, 0, 7, 0, 1, 7)]
        self.assertEqual(verify['native_order'](tail + rows), rows[-1:] + rows[:-1] + tail)
        rows[0] = (1, 0, 7, 16, 2, 0x10000)
        self.assertEqual(verify['native_order'](rows), rows[72:] + rows[:72])

    def test_relocation_order_follows_modules_within_a_page(self):
        high = [(2, 0x800 + 4 * i, 7, 0, 1, i) for i in range(64)]
        low = [(2, 0x602 + 6 * i, 7, 0, 1, i) for i in range(5)]
        for split in (0, 2, 5):
            records = low[:split] + high + low[split:]
            self.assertEqual(verify['native_order'](records), records)

    def test_no_unmapped_sections_except_trailing_debug_information(self):
        sections = self.modules['first'][0][0]
        sections.append(dict(name='$$SYMBOLS', cls='DEBSYM', data=bytes(16)))
        self.resolve(MAP)
        sections[-1]['cls'] = 'DATA'
        with self.assertRaisesRegex(ValueError, 'Unmapped segment'):
            self.resolve(MAP)
        sections[-1]['cls'] = 'DEBSYM'
        self.modules['first'][0][1].append((3, 0, '_lost'))
        with self.assertRaisesRegex(ValueError, 'outside mapped'):
            self.resolve(MAP)

    def test_gravis_table_requires_contiguous_ordered_callbacks(self):
        names = ['wtimer', 'gf1wsnd']
        layout = {name: [('_GF1INIT', 'DATA', 2, 100 + 6 * i, 6)] for i, name in enumerate(names)}
        exports = {'Gf1InitStart': [2, 100], 'Gf1InitEnd': [2, 112]}
        check = verify['check_initializers']
        check(layout, exports, names)
        with self.assertRaisesRegex(ValueError, 'Reordered'):
            check(layout, exports, names[::-1])
        with self.assertRaisesRegex(ValueError, 'boundary'):
            check(layout, dict(exports, Gf1InitEnd=[2, 114]), names)
        layout['gf1wsnd'] = [('_GF1INIT', 'DATA', 2, 108, 6)]
        with self.assertRaisesRegex(ValueError, 'gap'):
            check(layout, exports, names)
