"""Synthetic renderer tests; real inventory/document drift is checked by CI."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from restoration_diagram import progress_table, scope_bytes, trial_details
import restoration_coverage

from compare_exe import TARGET_SHA256
from code_attribution import assembly_plan, library_code_bytes
from restoration_coverage import (START, END, ATTR_START, ATTR_END, attribution_text,
                                  coverage_text, update_document, update_attribution, text_sha_matches)


class CoverageRendering(unittest.TestCase):
    def test_original_font_loop_is_not_a_general_inline_allowance(self):
        from graph_text_modes import FONT, HELPERS
        check = restoration_coverage.check_standalone_inline
        totals = dict(previous_standalone_bytes=15, compiler_to_original_inline_bytes=9,
                      net_compiler_bytes=-9, original_helpers=HELPERS)
        old = [[61, 62], [69, 80], [82, 85]]
        row = dict(symbol='Load_MCGA_', object='setrows.obj', bytes=212, raw_offset=FONT - 61,
                   compiler_slice=[0, 212], previous_standalone_ranges=old,
                   standalone_to_inline_ranges=old, inline_bytes=24, inline_offsets=[[61, 85]],
                   prior_slices=['other_font_video_segment_', 'graphics_byte_op_96903_'],
                   compiler_to_original_inline_ranges=[[62, 69], [80, 82]])
        check(totals, [row])
        for change in (dict(raw_offset=FONT - 60), dict(prior_slices=[]), dict(object='other.obj'),
                       dict(symbol='Load_VGA_'), dict(compiler_slice=[0, 211]),
                       dict(compiler_to_original_inline_ranges=[[61, 68], [80, 82]]),
                       dict(inline_bytes=25, inline_offsets=[[60, 85]]),
                       dict(previous_inline_ranges=[[62, 69]])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(totals, [dict(row, **change)])
        for change in (dict(original_helpers={}), dict(compiler_to_original_inline_bytes=8),
                       dict(net_compiler_bytes=0)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(dict(totals, **change), [row])
        with self.assertRaises(ValueError):
            check(totals, [row, row])

    def test_moved_render_public_requires_unchanged_whole_body_and_one_owner(self):
        check = restoration_coverage.check_moved_render_public
        old = dict(source='clip.c', public_sha256='abc', inline_ranges=[])
        changes = [dict(retained=['clear_', 'draw_']), dict(retained=['draw_'], object='clip.obj')]
        body = dict(symbol='_Clear_', previous_symbol='clear_', previous_object='clip.obj',
                    raw_offset=12, bytes=6, compiler_bytes=6, compiler_slice=[0, 6],
                    compiler_public='_Clear_', compiler_public_bytes=6, public_sha256='abc')
        record = dict(retained_sources={'clip.c': changes[1]}, transfers=[body])

        def verify(records, revisions=changes):
            check('clear_', old, revisions, [('clear.c', r) for r in records], {('_Clear_', 12, 6)})

        verify([record])
        for records in ([], [record, record], [dict(record, retained_sources={})]):
            with self.assertRaises(ValueError):
                verify(records)
        with self.assertRaises(ValueError):
            verify([record], changes[1:])
        for change in (dict(previous_object='other.obj'), dict(public_sha256='changed'),
                       dict(compiler_slice=[1, 7]), dict(raw_offset=13), dict(previous_inline_ranges=[[0, 1]])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify([dict(record, transfers=[dict(body, **change)])])

    def test_retained_publics_require_both_measurements(self):
        check = restoration_coverage.retained_source_pin
        prior = dict(source_sha256='old', object='a.obj', ordinary_object_sha256='a', marker_object_sha256='b')
        part = dict(baseline_sha256='p', object_sha256='q', code_bytes=70, fixups=2,
                    baseline_content_sha256='same', content_sha256='same')
        update = dict(object='a.obj', before_source_sha256='old', source_sha256='trimmed',
                      retained=['unrelated_'], ordinary=dict(part, prior_object_sha256='a'),
                      marker=dict(part, prior_object_sha256='b'))
        self.assertEqual(check(prior, None), 'old')
        self.assertEqual(check(prior, update), 'trimmed')
        for change in (dict(retained=[]), dict(retained=['f_', 'f_']), dict(object='different.obj'),
                       dict(before_source_sha256='bad'), dict(marker=update['ordinary']),
                       dict(ordinary=dict(update['ordinary'], content_sha256='changed')),
                       dict(marker=dict(update['marker'], fixups=0))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(prior, dict(update, **change))

    def test_successive_moves_require_continuous_object_and_public_history(self):
        check = restoration_coverage.retained_source_chain
        prior = dict(source_sha256='start', object='clip.obj', ordinary_object_sha256='a', marker_object_sha256='m')

        def measurement(before, after):
            return dict(prior_object_sha256=before, baseline_sha256=before, object_sha256=after,
                        baseline_content_sha256='unchanged', content_sha256='unchanged', code_bytes=30, fixups=1)

        first = dict(object='clip.obj', before_source_sha256='start', source_sha256='mid',
                     retained=['one_', 'two_'], ordinary=measurement('a', 'b'), marker=measurement('m', 'n'))
        last = dict(object='clip.obj', before_source_sha256='mid', source_sha256='final',
                    retained=['two_'], ordinary=measurement('b', 'c'), marker=measurement('n', 'o'))
        self.assertEqual(check(prior, []), 'start')
        self.assertEqual(check(prior, [first, last]), 'final')
        for updates in ([last, first], [first, first], [first, dict(last, retained=['new_'])],
                        [first, dict(last, retained=first['retained'])],
                        [first, dict(last, marker=dict(last['marker'], baseline_sha256='m'))],
                        [first, dict(last, ordinary=dict(last['ordinary'], prior_object_sha256='a'))]):
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                check(prior, updates)

    def test_inline_transfer_requires_the_last_retained_objects(self):
        chain = restoration_coverage.retained_source_chain
        prior = dict(source_sha256='initial', object='clip.obj',
                     ordinary_object_sha256='a', marker_object_sha256='m')
        kept = dict(baseline_content_sha256='same', content_sha256='same',
                    code_bytes=12, fixups=1)
        split = dict(object='clip.obj', before_source_sha256='initial', source_sha256='remaining',
                     retained=['line_'],
                     ordinary=dict(kept, prior_object_sha256='a', baseline_sha256='a', object_sha256='b'),
                     marker=dict(kept, prior_object_sha256='m', baseline_sha256='m', object_sha256='n'))
        row = dict(symbol='line_', raw_offset='0x400', bytes=12, previous_inline_offsets=[[2, 7]],
                   transferred_ranges=[[4, 7]], inline_offsets=[[2, 4]])
        update = dict(target_sha256=restoration_coverage.TARGET_SHA256, object='clip.obj',
                      before_source_sha256='remaining', source_sha256='updated',
                      before_ordinary_object_sha256='b', ordinary_object_sha256='c',
                      before_marker_object_sha256='n', marker_object_sha256='o',
                      recovered_bytes=3, publics=[row])
        placements = {('clip.obj', 'line_', '0x400', 12)}
        self.assertEqual(chain(prior, [split], [update], placements), 'updated')
        with self.assertRaises(ValueError):
            chain(prior, [], [update], placements)
        for change in (dict(target_sha256='another'), dict(object='other.obj'),
                       dict(before_source_sha256='initial'), dict(before_marker_object_sha256='m'),
                       dict(before_ordinary_object_sha256='a'), dict(recovered_bytes=2),
                       dict(publics=[row, row], recovered_bytes=6),
                       dict(publics=[dict(row, raw_offset='0x401')]),
                       dict(publics=[dict(row, transferred_ranges=[[5, 8]])]),
                       dict(publics=[dict(row, inline_offsets=[[7, 9]])])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                chain(prior, [split], [dict(update, **change)], placements)

        # A second split moves the edited function into a complete module.
        split = dict(split, retained=['line_', 'stay_'])
        moved = dict(previous_symbol='line_', raw_offset=0x400, bytes=12,
                     previous_inline_offsets=[[2, 4]])
        revision = dict(object='clip.obj', before_source_sha256='updated', source_sha256='rest',
                        retained=['stay_'], moved_publics=[moved],
                        ordinary=dict(kept, prior_object_sha256='c', baseline_sha256='c', object_sha256='d'),
                        marker=dict(kept, prior_object_sha256='o', baseline_sha256='o', object_sha256='p'))
        self.assertEqual(chain(prior, [split, revision], [update]), 'rest')
        for change in (dict(moved_publics=[moved, moved]), dict(moved_publics=[]),
                       dict(moved_publics=[dict(moved, previous_symbol='stay_')]),
                       dict(moved_publics=[dict(moved, raw_offset=0x401)]),
                       dict(moved_publics=[dict(moved, previous_inline_offsets=[[2, 7]])]),
                       dict(marker=dict(revision['marker'], baseline_sha256='n'))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                chain(prior, [split, dict(revision, **change)], [update])

        # A marker edit of line_ predates the unrelated point_ split. Its
        # original address is recoverable only from the last split.
        first = dict(split, retained=['line_', 'point_', 'stay_'])
        mid = dict(revision, retained=['line_', 'stay_'],
                   moved_publics=[dict(moved, previous_symbol='point_', raw_offset=0x440)])
        last = dict(revision, before_source_sha256='rest', source_sha256='last',
                    ordinary=dict(kept, prior_object_sha256='d', baseline_sha256='d', object_sha256='e'),
                    marker=dict(kept, prior_object_sha256='p', baseline_sha256='p', object_sha256='q'))
        self.assertEqual(chain(prior, [first, mid, last], [update]), 'last')
        for change in (dict(raw_offset=0x440), dict(bytes=11), dict(previous_inline_offsets=[])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                chain(prior, [first, mid, dict(last, moved_publics=[dict(moved, **change)])], [update])
        with self.assertRaises(ValueError):
            chain(prior, [first, mid, last], [dict(update, publics=[dict(row, raw_offset='0x440')])])

    def test_new_inline_sites_only_replace_standalone_code(self):
        check = restoration_coverage.check_standalone_inline
        transfer = dict(previous_standalone_bytes=6, net_compiler_bytes=4)
        row = dict(bytes=16, previous_standalone_ranges=[[1, 5], [8, 10]],
                   previous_inline_ranges=[[12, 14]], standalone_to_inline_ranges=[[2, 4]],
                   inline_offsets=[[2, 4], [12, 14]], inline_bytes=4)
        check(transfer, [row])
        for change in (dict(standalone_to_inline_ranges=[[3, 5]]),
                       dict(previous_standalone_ranges=[[4, 8], [8, 10]]),
                       dict(previous_inline_ranges=[[11, 13]]),
                       dict(inline_offsets=[[2, 4], [13, 15]]),
                       dict(previous_standalone_ranges=[[1, 5], [4, 6]])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(transfer, [dict(row, **change)])
        with self.assertRaises(ValueError):
            check(dict(transfer, net_compiler_bytes=6), [row])

    def test_merged_units_keep_prior_pins_and_inline_sites(self):
        first = dict(previous_symbol='a_', symbol='local_', raw_offset=10, bytes=4,
                     previous_inline_offsets=[[1, 3]], inline_offsets=[[2, 3]], recovered_bytes=1)
        second = dict(previous_symbol='b_', symbol='b_', raw_offset=14, bytes=5,
                      previous_inline_offsets=[], inline_offsets=[], recovered_bytes=0)
        source = b'new source\n'
        pin = dict(source_sha256='a', ordinary_content_sha256='b', marker_content_sha256='c')
        history = {'a.c': [dict(symbol='a_', inline_offsets=[[1, 3]]),
                           dict(pin, unit='a.obj', measured_publics=1, measured_bytes=4)]}
        transfer = dict(target_sha256=TARGET_SHA256, source='b.c', source_sha256=sha256(source).hexdigest(),
                        unit='b.obj', bytes=9, previous_inline=2, inline_bytes=1, recovered_bytes=1,
                        inputs={'a.obj': dict(pin, source='a.c', publics=[first]),
                                'b.obj': dict(source='b.c', publics=[second])})
        spans = [dict(symbol=r['symbol'], raw_offset=hex(r['raw_offset']), bytes=r['bytes'], object='b.obj')
                 for r in (first, second)]

        def verify():
            return restoration_coverage.check_merged_unit(transfer, history, {'spans': spans})

        with TemporaryDirectory() as directory, patch.object(restoration_coverage, 'ROOT', Path(directory)):
            root = Path(directory)
            (root / 'b.c').write_bytes(source)
            self.assertEqual(verify(), {'a.c', 'b.c'})
            for row, changes in ((first, dict(inline_offsets=[[0, 1]])), (second, dict(raw_offset=15)),
                                 (first, dict(previous_symbol='c_')), (first, dict(recovered_bytes=2)),
                                 (history['a.c'][-1], dict(marker_content_sha256='wrong')),
                                 (spans[1], dict(object='other.obj')), (transfer, dict(previous_inline=3))):
                with patch.dict(row, changes), self.assertRaises(ValueError):
                    verify()
            (root / 'a.c').write_bytes(b'not retired')
            with self.assertRaises(ValueError):
                verify()

    def test_intermediate_member_requires_identical_pins_and_placements(self):
        check = restoration_coverage.check_consumed_output
        pins = dict(source='graphics.c', source_sha256='text', ordinary_content_sha256='code',
                    marker_content_sha256='marked')
        row = dict(symbol='setup_', raw_offset=100, bytes=12, inline_offsets=[[2, 4]])
        after = dict(previous_symbol='setup_', raw_offset=100, bytes=12, previous_inline_offsets=[[2, 4]])
        next_input = dict(pins, publics=[after])
        check('driver.obj', pins, [row], next_input)
        for key in pins:
            with patch.dict(next_input, {key: 'different'}), self.assertRaises(ValueError):
                check('driver.obj', pins, [row], next_input)
        for change in (dict(previous_symbol='other_'), dict(raw_offset=101), dict(bytes=11),
                       dict(previous_inline_offsets=[])):
            with patch.dict(after, change), self.assertRaises(ValueError):
                check('driver.obj', pins, [row], next_input)

    def test_controller_reuse_requires_exact_compiler_slice(self):
        check = restoration_coverage.merged_ranges
        source = dict(symbol='_EGASet_', raw_offset=0x95ad6, bytes=37, inline_offsets=[])
        reuse = dict(symbol='planar_controller_port_0_', reuse_of='_EGASet_', raw_offset=0x97877,
                     bytes=6, inline_offsets=[], recovered_bytes=0)
        self.assertEqual(check([source, reuse]), [(0x95ad6, 0x95afb)])
        for change in (dict(bytes=7), dict(raw_offset=0x97878), dict(reuse_of='other_'),
                       dict(inline_offsets=[[0, 1]]), dict(recovered_bytes=1)):
            with patch.dict(reuse, change), self.assertRaises(ValueError):
                check([source, reuse])

    def test_inline_transfer_after_merge_uses_output_sites_and_content(self):
        check = restoration_coverage.check_merged_output
        merged = dict(source='merged.c', source_sha256='first',
                      ordinary_content_sha256='code', marker_content_sha256='marked')
        original = dict(symbol='write_', raw_offset=15, bytes=20, inline_offsets=[[2, 10]])
        site = dict(symbol='write_', raw_offset='0xf', bytes=20, previous_inline_offsets=[[2, 10]],
                    transferred_ranges=[[2, 5]], inline_offsets=[[5, 10]])
        first = dict(target_sha256=TARGET_SHA256, object='merged.obj',
                     before_source_sha256='first', source_sha256='second',
                     before_ordinary_content_sha256='code', ordinary_content_sha256='code',
                     before_marker_content_sha256='marked', marker_content_sha256='partial',
                     recovered_bytes=3, publics=[site])
        final = dict(first, before_source_sha256='second', source_sha256=sha256(b'final').hexdigest(),
                     before_marker_content_sha256='partial', marker_content_sha256='code',
                     recovered_bytes=5, publics=[dict(site, previous_inline_offsets=[[5, 10]],
                                                       transferred_ranges=[[5, 10]], inline_offsets=[])])
        with TemporaryDirectory() as directory, patch.object(restoration_coverage, 'ROOT', Path(directory)):
            (Path(directory) / 'merged.c').write_bytes(b'final')
            check('merged.obj', merged, [original], [first, final])
            for change in (dict(before_marker_content_sha256='marked'), dict(ordinary_content_sha256='different'),
                           dict(source_sha256='stale'), dict(publics=[dict(site, raw_offset='0x10')]),
                           dict(publics=[dict(site, previous_inline_offsets=[[3, 8]],
                                              transferred_ranges=[[3, 8]], inline_offsets=[])])):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    check('merged.obj', merged, [original], [first, dict(final, **change)])

    def test_final_split_binds_all_remaining_publics_and_both_objects(self):
        check = restoration_coverage.finish_retained_input
        source = dict(object='x.obj', source_sha256='before',
                      ordinary_object_sha256='old', marker_object_sha256='marked')
        proof = dict(baseline_sha256='baseline', content_sha256='content',
                     baseline_content_sha256='content', code_bytes=12, fixups=1)
        revision = dict(object='x.obj', before_source_sha256='before', source_sha256='after',
                        ordinary=dict(proof, prior_object_sha256='old', object_sha256='out'),
                        marker=dict(proof, prior_object_sha256='marked', object_sha256='count'),
                        retained=['entry'])
        item = dict(source_sha256='after', ordinary_object_sha256='out', marker_object_sha256='count',
                    publics=[dict(previous_symbol='entry', raw_offset=30, bytes=12)])
        check('x.obj', item, source, [revision], [])
        for change in (dict(publics=[]), dict(publics=item['publics'] * 2), dict(source_sha256='changed'),
                       dict(marker_object_sha256='other'), dict(ordinary_object_sha256='other')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check('x.obj', dict(item, **change), source, [revision], [])

    def test_merged_unit_preserves_partial_object_measurements(self):
        public = dict(symbol='read_', raw_offset=14, bytes=4, inline_offsets=[[1, 3]])
        prior = dict(object='palette.obj', ordinary_object_sha256='old', marker_object_sha256='marked',
                     publics=[public])
        row = dict(previous_symbol='read_', raw_offset=14, bytes=4, previous_inline_offsets=[[1, 3]])
        item = dict(prior_ordinary_sha256='old', prior_marker_sha256='marked', publics=[row])

        def verify():
            restoration_coverage.check_measured_input('palette.obj', item, prior)

        verify()
        for record, changes in ((prior, dict(object='other.obj')), (item, dict(prior_marker_sha256='other')),
                                (item, dict(publics=[row, row])), (row, dict(raw_offset=15)),
                                (row, dict(previous_inline_offsets=[])), (row, dict(bytes=5))):
            with self.subTest(changes=changes), patch.dict(record, changes), self.assertRaises(ValueError):
                verify()

    def test_process_transfer_requires_complete_evidence_for_each_output(self):
        def span(unit, symbol, start):
            return dict(unit=unit, symbol=symbol, previous_symbol=symbol, raw_offset=start, bytes=4,
                        previous_inline_offsets=[[1, 2]], inline_offsets=[], recovered_bytes=1)

        first = span('path.obj', 'split_', 10)
        second = span('path.obj', 'make_', 14)
        third = span('exec.obj', 'exec_', 40)
        outputs = {}
        transfer = dict(target_sha256=TARGET_SHA256, outputs=outputs, bytes=12,
                        previous_inline=3, inline_bytes=0, recovered_bytes=3,
                        inputs={'old.obj': dict(source='old.c', publics=[first, third]),
                                'parts.obj': dict(source='parts.c', publics=[second])})
        spans = [dict(object=row['unit'], symbol=row['symbol'], raw_offset=hex(row['raw_offset']), bytes=4)
                 for row in (first, second, third)]

        def verify():
            return restoration_coverage.check_merged_unit(transfer, {}, {'spans': spans})

        with TemporaryDirectory() as directory, patch.object(restoration_coverage, 'ROOT', Path(directory)):
            for name in ('path', 'exec', 'unused'):
                data = name.encode()
                Path(directory, name + '.c').write_bytes(data)
                outputs[name + '.obj'] = dict(source=name + '.c', source_sha256=sha256(data).hexdigest())
            unused = outputs.pop('unused.obj')
            self.assertEqual(verify(), {'old.c', 'parts.c'})
            for row, changes in ((outputs, {'unused.obj': unused}),
                                 (outputs, {'exec.obj': outputs['path.obj']}),
                                 (outputs['exec.obj'], dict(source_sha256='wrong')),
                                 (third, dict(unit='unknown.obj')), (third, dict(bytes=0)),
                                 (spans[2], dict(object='path.obj'))):
                with self.subTest(changes=changes), patch.dict(row, changes), self.assertRaises(ValueError):
                    verify()
            with patch.dict(outputs, {'path.obj': outputs['path.obj']}, clear=True), self.assertRaises(ValueError):
                verify()
            # Even matching inventory cannot justify a gap inside a single output.
            with patch.dict(second, raw_offset=15), patch.dict(spans[1], raw_offset='0xf'):
                with self.assertRaisesRegex(ValueError, 'contiguous'):
                    verify()

    def test_consolidation_tracks_recovered_inline_bytes_independently(self):
        check = restoration_coverage.check_standalone_inline
        totals = dict(previous_standalone_bytes=2, previous_inline_transferred=3, net_compiler_bytes=4)
        row = dict(bytes=16, previous_standalone_ranges=[[1, 3]], previous_inline_ranges=[[8, 14]],
                   transferred_ranges=[[8, 10], [12, 13]], standalone_to_inline_ranges=[[2, 3]],
                   inline_offsets=[[2, 3], [10, 12], [13, 14]], inline_bytes=4)
        check(totals, [row])
        for ranges in ([[1, 3], [12, 13]], [[7, 9], [12, 13]], [[8, 10], [13, 14]], []):
            with self.subTest(ranges=ranges), self.assertRaises(ValueError):
                check(totals, [dict(row, transferred_ranges=ranges)])
        with self.assertRaises(ValueError):
            check(dict(totals, previous_inline_transferred=2), [row])

    def test_retired_source_requires_all_slices_in_one_whole_measured_owner(self):
        verify = restoration_coverage.check_retired_transfer
        source = 'previous.c'
        transfer = dict(source_sha256='old', transfers=[dict(symbol='a'), dict(symbol='b')])
        owner = dict(retired_sources={source: 'old'}, compiler_slice=[0, 12],
                     compiler_public_bytes=12, bytes=12)
        verify(source, transfer, {'a': owner, 'b': owner})
        for owners in ({}, {'a': owner}, {'a': owner, 'b': owner.copy()}):
            with self.assertRaises(ValueError):
                verify(source, transfer, owners)
        for change in (dict(retired_sources={}), dict(retired_sources={source: 'wrong'}),
                       dict(compiler_slice=[2, 12]), dict(compiler_public_bytes=13)):
            with self.assertRaises(ValueError):
                verify(source, transfer, dict.fromkeys(('a', 'b'), dict(owner, **change)))

    def test_consolidation_maps_disjoint_compiler_fragments_to_the_new_public(self):
        check = restoration_coverage.check_consolidated_public
        first = dict(symbol='low', raw_offset=12, offset=0, bytes=3, inline_bytes=0, inline_offsets=[])
        last = dict(first, symbol='high', raw_offset=22, offset=3, bytes=2)
        prior = dict(target_sha256=TARGET_SHA256, object='old.obj', source_sha256='abc',
                     bytes=5, inline_bytes=0, publics=[first, last])
        owner = dict(raw_offset=10, bytes=16, compiler_slice=[0, 16], compiler_public_bytes=16,
                     inline_offsets=[[6, 10]], consolidates=dict(source_sha256='abc', object='old.obj',
                                                                fragments=['low', 'high']))
        check([prior], owner)
        for change in (dict(raw_offset=13), dict(raw_offset=16), dict(raw_offset=25),
                       dict(offset=4), dict(symbol='low'), dict(inline_bytes=1)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check([dict(prior, publics=[first, dict(last, **change)])], owner)
        with self.assertRaises(ValueError):
            check([prior], dict(owner, compiler_slice=[0, 14]))

    def test_rendering_history_needs_complete_current_owners_and_no_inline_loss(self):
        check = restoration_coverage.check_retired_render_source
        public = dict(source='old.c', source_sha256='abc')
        rows = [dict(symbol='shared', raw_offset='0x10', bytes=6),
                dict(symbol='replaced', raw_offset='0x24', bytes=5)]
        owner = dict(symbol='new', raw_offset=32, bytes=16, inline_offsets=[[0, 3]],
                     retired_sources={'old.c': 'abc'})
        spans = {('new', 32, 16), ('shared', 16, 6)}
        check(public, rows, [('new.c', owner)], spans)
        for change in (dict(inline_offsets=[[5, 6]]), dict(retired_sources={}),
                       dict(symbol='missing')):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(public, rows, [('new.c', dict(owner, **change))], spans)
        with self.assertRaises(ValueError):
            check(public, rows, [('new.c', owner)], {('new', 32, 16)})

    def test_shared_graphics_slices_require_the_named_compiler_owner(self):
        check = restoration_coverage.check_retired_render_source
        evidence = dict(source='old.c', source_sha256='abc')
        rows = [dict(symbol='piece', raw_offset='0x12', bytes=3)]
        retired = dict(symbol='last', raw_offset=64, bytes=10, retired_sources={'old.c': 'abc'},
                       prior_render_owners={'piece': 'first'})
        first = dict(symbol='first', raw_offset=16, bytes=12, inline_offsets=[[5, 8]])
        spans = {('first', 16, 12), ('last', 64, 10)}
        check(evidence, rows, [('a', first), ('b', retired)], spans)
        for update in (dict(symbol='different'), dict(bytes=3), dict(inline_offsets=[[4, 5]])):
            with self.subTest(update=update), self.assertRaises(ValueError):
                check(evidence, rows, [('a', dict(first, **update)), ('b', retired)], spans)
        for owners in ({'wrong': 'first'}, {'piece': 'missing'}, {}):
            with self.subTest(owners=owners), self.assertRaises(ValueError):
                check(evidence, rows, [('a', first), ('b', dict(retired, prior_render_owners=owners))], spans)

    def test_row_helper_placements_exclude_inline_and_standalone_sites(self):
        from copy import deepcopy
        import json
        data = restoration_coverage.ROOT / 'tools' / 'data'
        prior = json.loads((data / 'watcom-row-stack-transfer.json').read_bytes())
        transfer = json.loads((data / 'watcom-graphics-scroll-transfer.json').read_bytes())
        row = next(item for item in transfer['transfers'] if item['symbol'] == 'GrShift_')
        check = restoration_coverage.check_consolidated_public
        check([prior], row)
        for placement in ([0, 74, 1], [79, 0, 1], [27, 0, 1], [0, 303, 1], [0, 0, 0], [0, 0, 24]):
            changed = deepcopy(row)
            changed['consolidates']['compiler_placements'][0] = placement
            with self.subTest(placement=placement), self.assertRaisesRegex(ValueError, 'placement'):
                check([prior], changed)
        with self.assertRaisesRegex(ValueError, 'measurement'):
            check([dict(prior, ordinary_object_sha256='different')], row)

    def test_consolidation_preserves_one_whole_compiler_public(self):
        public = dict(symbol='a_', raw_offset=10, offset=0, bytes=18)
        prior = dict(target_sha256=TARGET_SHA256, object='old.obj', source_sha256='abc',
                     bytes=18, inline_bytes=0, publics=[public])
        row = dict(symbol='new_a_', raw_offset=10, bytes=18, inline_bytes=0,
                   consolidates=dict(source='old.c', object='old.obj', source_sha256='abc', symbol='a_'))
        check = restoration_coverage.check_consolidated_public
        check([prior, dict(kind='header_revision')], row)
        for change in (dict(raw_offset=11), dict(bytes=17), dict(inline_bytes=1)):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'Consolidated'):
                check([prior], {**row, **change})
        for change in (dict(object='other.obj'), dict(source_sha256='def'), dict(inline_bytes=1),
                       dict(publics=[public, public]), dict(publics=[dict(public, offset=1)])):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'Consolidated'):
                check([{**prior, **change}], row)
        with self.assertRaisesRegex(ValueError, 'Consolidated'):
            check([], row)

    def test_consolidation_accounts_for_each_inline_site(self):
        inline = dict(inline_bytes=5, inline_offsets=[[0, 3], [9, 11]])
        public = dict(symbol='text_', raw_offset=200, offset=0, bytes=15, **inline)
        prior = dict(target_sha256=TARGET_SHA256, object='old.obj', source_sha256='abc',
                     bytes=15, publics=[public], **inline)
        row = dict(symbol='text_', raw_offset=200, bytes=15, inline_bytes=2,
                   inline_offsets=[[9, 11]], transferred_ranges=[[0, 3]],
                   consolidates=dict(source='old.c', object='old.obj', source_sha256='abc', symbol='text_'))
        check = restoration_coverage.check_consolidated_public
        check([prior], row)
        for change in (dict(inline_offsets=[[8, 10]]), dict(inline_offsets=[[14, 16]]),
                       dict(transferred_ranges=[[0, 2]]), dict(transferred_ranges=[[0, 3], [9, 10]]),
                       dict(transferred_ranges=[[0, 2], [1, 3]])):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'Consolidated'):
                check([prior], {**row, **change})
        with self.assertRaisesRegex(ValueError, 'Consolidated'):
            check([dict(prior, inline_offsets=[[1, 4], [9, 11]])], row)

    def test_complete_audit_has_no_uncertainty_bound(self):
        complete = attribution_text(386046, 28593, 18503, 0)
        self.assertIn('accounts for every CODE byte', complete)
        self.assertNotIn('upper bound', complete)
        self.assertIn('upper bound', attribution_text(386046, 28593, 18503, 1))

    def test_readme_includes_library_code_only_once(self):
        with patch.dict(restoration_coverage.AUDIT, preserved_assembly=17000), \
             patch.object(restoration_coverage, 'INLINE_BYTES', 2000), \
             patch.object(restoration_coverage, 'UNATTRIBUTED_BYTES', 400), \
             patch.object(restoration_coverage, 'COMPILER_TABLE_BYTES', 1000):
            text = restoration_coverage.readme_attribution_text(
                20000, [('First', 200), ('Second', 800)], 500, 2200, (14000, 1300))
        self.assertIn('391,239 instruction bytes', text)
        self.assertIn(f'| Restored C | **{100*391239/414639:.3f}%** |', text)
        self.assertIn('excludes precompiled libraries', text)
        self.assertIn('19,000 standalone', text)
        self.assertIn('(21,000 bytes)', text)
        self.assertIn('| Precompiled libraries | **0.241%** |', text)
        self.assertIn('Precompiled libraries supply **1,000 CODE bytes**', text)
        self.assertIn('2,000 inline', text)
        self.assertIn('First (200), Second (800)', text)
        self.assertIn('500 bytes of font data outside CODE', text)
        self.assertIn('14,000 and 1,300 bytes', text)
        self.assertIn('match 2,200 CODE bytes', text)
        self.assertIn('source supplies the other 1,200 bytes', text)
        with self.assertRaisesRegex(ValueError, 'complete library'):
            restoration_coverage.readme_attribution_text(20000, [('First', 200)], 500, 199, (0, 0))

    def test_source_profiles_keep_all_matching_members_out_of_the_dependency_row(self):
        with patch.dict(restoration_coverage.AUDIT, preserved_assembly=17000):
            text = restoration_coverage.readme_attribution_text(20000, [], 123, 18000, (1, 2))
        self.assertIn('| Precompiled libraries | **0.000%** |', text)
        self.assertIn('All three profiles build every matched byte from source.', text)
        self.assertIn('match 18,000 CODE bytes', text)
        self.assertNotIn('0 library bytes', text)
        self.assertNotIn('selected members come from', text)

    def test_optional_profile_includes_fallbacks_and_measured_inline_change(self):
        class Module:
            regions = (0, 1, 2)

        with patch.dict(restoration_coverage.AUDIT, preserved_assembly=17000, watcom100a_inline_delta=150), \
             patch.object(restoration_coverage, 'WATCOM100A_MODULES', (Module(), Module())), \
             patch.object(restoration_coverage, 'INLINE_BYTES', 2000):
            text = restoration_coverage.readme_attribution_text(
                20000, [('Library', 400)], 0, 400, (0, 0))
        self.assertIn('Default (10.5)', text)
        self.assertIn('Mixed (10.5 + 10.0a)', text)
        self.assertIn('400 library bytes', text)
        self.assertIn('150 more inline assembly bytes', text)
        self.assertIn('6 functions in 2 complete units', text)
        self.assertIn('22,150 assembly bytes (5.342%)', text)
        self.assertIn('20,000 standalone', text)
        self.assertIn('2,150 inline', text)
        self.assertIn('0 CODE bytes (0%)', text)

    def test_checkpoint_rejects_stale_assembly_counts_for_either_build(self):
        import checkpoint_report

        with patch.dict(restoration_coverage.AUDIT, standalone_assembly=100,
                        inline_assembly=45, watcom100a_inline_delta=-2), \
             patch.object(checkpoint_report, 'default_library_counts', return_value=([('Library', 7)], 7)):
            for historical, strings, counts in [(False, False, (93, 45, 138, 7)),
                                                 (True, False, (100, 43, 143, 0)),
                                                 (False, True, (92, 17, 109, 0))]:
                keys = ('standalone', 'inline', 'combined', 'precompiled', 'tables', 'compiler')
                tables = restoration_coverage.COMPILER_TABLE_BYTES
                compiler = 414639 - counts[2] - counts[3] - tables
                profile = {key: dict(bytes=n) for key, n in zip(keys, (*counts, tables, compiler))}
                checkpoint_report.check_profile(profile, historical, strings)
                for key in keys:
                    with self.subTest(historical=historical, category=key), self.assertRaisesRegex(
                            ValueError, 'runtime95' if strings else 'historical' if historical else 'bundled'):
                        checkpoint_report.check_profile(dict(profile, **{key: dict(bytes=99)}), historical, strings)

    def test_initialized_counts_reject_nonpositive_or_fractional_spans(self):
        for size in (0, -1, 0.5, True):
            with self.subTest(size=size), self.assertRaisesRegex(ValueError, 'span size'):
                restoration_coverage.initialized_bytes(dict(
                    initialized_data_bytes=size, spans=[dict(object='a.obj', bytes=size)]))

    def test_markdown_progress_separates_kept_source_and_current_dependencies(self):
        audit = dict(code_bytes=500000, compiler_instructions=375000,
                     compiler_tables_and_alignment=10000, inline_assembly=87000,
                     standalone_assembly=28000, unattributed=0, preserved_assembly=79000)
        chart = progress_table(audit, [('A', 5000), ('B', 2000)])
        header, rule, *rows = chart.splitlines()
        self.assertEqual(header, '| Measure | Share of CODE | Progress |')
        self.assertEqual(rule, '| --- | ---: | --- |')
        labels = []
        for row in rows:
            name, pct, bar = row.strip('| ').split(' | ')
            labels.append((name, pct))
            self.assertRegex(bar, r'^`[█▏▎▍▌▋▊▉░]{24}`$')
        self.assertEqual(labels, [
            ('Restored C', '**75.000%**'), ('ASM to reconstruct', '**5.800%**'),
            ('ASM to keep', '**15.800%**'), ('WMAKE / WLINK', f'**{scope_bytes()[1] / 5000:.3f}%**'),
            ('Precompiled libraries', '**1.400%**')])
        self.assertIn('`' + '█' * 18 + '░' * 6 + '`', rows[0])
        for bad in (dict(unattributed=1), dict(preserved_assembly=-1),
                    dict(preserved_assembly=108001), dict(preserved_assembly=True)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                progress_table(dict(audit, **bad), [('A', 7000)])
        with self.assertRaises(ValueError):
            progress_table(audit, [('Oversized', 28001)])
        # Unmeasured code can never be credited to assembly.
        partial = dict(audit, compiler_instructions=374000, unattributed=1000)
        self.assertEqual(progress_table(partial, [('A', 7000)]).splitlines()[3:], rows[1:])

    def test_progress_fifth_row_tracks_selected_code_and_can_reach_zero(self):
        audit = dict(code_bytes=500000, compiler_instructions=460000,
                     compiler_tables_and_alignment=5000, inline_assembly=10000,
                     standalone_assembly=25000, unattributed=0, preserved_assembly=15000)
        with_library = progress_table(audit, [('Archive', 2500)]).splitlines()[2:]
        without = progress_table(audit, []).splitlines()[2:]
        self.assertEqual(with_library[-1].split('|')[2].strip(), '**0.500%**')
        self.assertEqual(without[-1], '| Precompiled libraries | **0.000%** | `' + chr(0x2591) * 24 + '` |')
        self.assertIn('**3.500%**', with_library[1])
        self.assertIn('**4.000%**', without[1])
        for i in (0, 2, 3):
            self.assertEqual(with_library[i], without[i])

    def test_assembly_plan_counts_required_helpers_once_and_excludes_default_libraries(self):
        kept = dict(region='CODE', implementation='inline assembly', bytes=7, historical_assembly=True)
        rows = [kept, dict(kept, implementation='standalone assembly', bytes=11),
                dict(kept, implementation='assembly table or alignment', bytes=2),
                dict(kept, library_role='default', implementation='standalone assembly'),
                dict(kept, region='DATA'), dict(kept, implementation='compiler instructions'),
                dict(kept, historical_assembly=False), dict(kept, implementation='compiler table or alignment'),
                dict(region='CODE', implementation='standalone assembly', bytes=23, library_role='alternative')]
        rows.append(dict(region='CODE', implementation='inline assembly', bytes=2,
                         required_assembly='386 masked shift count'))
        self.assertEqual(assembly_plan(rows), dict(keep=22, reconstruct=30))

    def test_standalone_baseline_survives_a_later_inline_reduction(self):
        previous = dict(source_sha256=sha256(b'original').hexdigest(),
                        target_sha256='target', marker_object_sha256='probe',
                        symbol='example_', raw_offset=300, bytes=5, inline_bytes=3,
                        inline_offsets=[[1, 4]])
        public = dict(symbol='example_', raw_offset=300, bytes=5, offset=14,
                      previous_inline=3, inline_offsets=[[1, 2]])
        first = dict(before_source_sha256=previous['source_sha256'], target_sha256='target',
                     baseline_marker_sha256='probe', transferred_ranges=[[16, 18]],
                     publics=[public])
        check = restoration_coverage.check_standalone_revision
        check(previous, b'original', [])
        check(previous, b'revised', [first])
        split = dict(target_sha256='target', source_sha256=previous['source_sha256'],
                     objects={'a.obj': dict(marker_object_sha256='probe'),
                              'b.obj': dict(marker_object_sha256='other')},
                     transfers=[dict(previous, object='a.obj')])
        check(split, b'revised', [dict(first, object='a.obj')])
        wrapper = dict(split, source_headers={'body.c': 'old'})
        included = dict(first, object='a.obj', before_source_headers={'body.c': 'old'},
                        source_headers={'body.c': 'new'})
        check(wrapper, b'original', [included])
        for bad in (dict(before_source_headers={}), dict(source_headers={}),
                    dict(baseline_marker_sha256='wrong'), dict(transferred_ranges=[[17, 19]])):
            with self.subTest(included=bad), self.assertRaises(ValueError):
                check(wrapper, b'original', [dict(included, **bad)])
        for name, marker in (('b.obj', 'probe'), ('b.obj', 'other'), ('unknown.obj', 'probe')):
            with self.subTest(name=name, marker=marker), self.assertRaises(ValueError):
                check(split, b'revised', [dict(first, object=name, baseline_marker_sha256=marker)])
        with self.assertRaises(ValueError):
            check(previous, b'revised', [])
        for bad in (dict(before_source_sha256='wrong'), dict(target_sha256='wrong'),
                    dict(baseline_marker_sha256='wrong'), dict(transferred_ranges=[[17, 19]]),
                    dict(publics=[dict(public, raw_offset=301)]),
                    dict(publics=[dict(public, inline_offsets=[[2, 3]])])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check(previous, b'revised', [dict(first, **bad)])

    def test_standalone_transfer_checks_shared_header(self):
        original = Path.read_bytes
        for name in ('src/fate/boardini.h', 'src/runtime/emuframe.h', 'src/runtime/emutbl.h',
                     'src/engine/vgaport.h', 'src/engine/wallfront.c',
                     'src/engine/transmaskwallscan.c'):
            header = restoration_coverage.ROOT / name

            def modified(path):
                return original(path) + (b' ' if path == header else b'')

            with self.subTest(header=name), patch.object(Path, 'read_bytes', modified):
                with self.assertRaisesRegex(ValueError, 'Invalid standalone transfer evidence'):
                    restoration_coverage.read_attribution_audit()

    def test_whole_replacement_protects_retired_slice(self):
        previous = {'part': dict(raw_offset=5, bytes=4, inline_offsets=[[0, 1]])}
        owner = dict(raw_offset=1, bytes=12, inline_offsets=[[2, 5], [8, 9]])
        check = restoration_coverage.check_absorbed_slices
        check(previous, {'part': owner})
        check(previous, {'part': dict(owner, inline_offsets=[])})
        for bad in ({}, {'other': owner}, {'part': dict(owner, bytes=7)},
                    {'part': dict(owner, raw_offset=6)}, {'part': dict(owner, inline_offsets=[[5, 6]])}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                check(previous, bad)

    def test_shared_header_revision_preserves_previous_objects_and_source(self):
        prior = dict(source_headers={'a.h': 'old'}, source_sha256='source', object='unit.obj',
                     marker_object_sha256='m', ordinary_object_sha256='o')
        update = dict(before_source_headers={'a.h': 'old'}, source_headers={'a.h': 'new'},
                      source_sha256='source', before_source_sha256='source', object='unit.obj',
                      target_sha256=restoration_coverage.TARGET_SHA256, measured_publics=1,
                      measured_bytes=6, marker_comparison='identical', ordinary_comparison='dependency-times',
                      baseline_marker_sha256='m', baseline_ordinary_sha256='o')
        restoration_coverage.check_header_revision(prior, update)
        for change in (dict(source_headers={'other.h': 'new'}), dict(source_headers={'a.h': 'old'}),
                       dict(before_source_headers={}), dict(source_sha256='stale'), dict(object='other.obj'),
                       dict(baseline_marker_sha256='changed'), dict(baseline_ordinary_sha256='changed'),
                       dict(marker_comparison='different'), dict(measured_bytes=0), dict(transferred=[0, 4])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                restoration_coverage.check_header_revision(prior, {**update, **change})

    def test_board_sequence_binding_retains_markers_and_field_offset(self):
        root = restoration_coverage.ROOT / 'tools/data'
        prior = json.loads((root / 'watcom-board-actor-arguments-transfer.json').read_bytes())
        update = json.loads((root / 'watcom-board-sequence-binding.json').read_bytes())
        check = restoration_coverage.check_sequence_binding
        check(prior, update)
        for change in (dict(after=['_object_sequence_definitions', 0x6807c, 6]), dict(site=214),
                       dict(ordinary=dict(update['ordinary'], fixups=53)), dict(prior_marker_sha256='stale'),
                       dict(marker=dict(update['marker'], updated_resolved='different')),
                       dict(source_headers=prior['source_headers']), dict(before_source_sha256='stale'),
                       dict(inline_offsets=[]), dict(transferred_ranges=[[619, 621]])):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'board sequence binding'):
                check(prior, {**update, **change})

    def test_resident_timer_requires_one_owner_for_all_three_procedures(self):
        root = restoration_coverage.ROOT / 'tools/data'
        prior = json.loads((root / 'watcom-timer-port-transfer.json').read_bytes())
        update = json.loads((root / 'watcom-timer-resident-revision.json').read_bytes())
        rows = [dict(symbol=p['symbol'], bytes=p['bytes'], object='timerirq.obj') for p in prior['publics']]
        baseline = restoration_coverage.revision_baseline(prior, dict(spans=rows))
        restoration_coverage.check_source_revision(baseline, update)
        for spans in (rows[:-1], rows + rows[:1], [*rows[1:], rows[1]],
                      [*rows[1:], dict(rows[0], object='hmipit.obj')]):
            with self.subTest(spans=spans), self.assertRaisesRegex(ValueError, 'transfer members'):
                restoration_coverage.revision_baseline(prior, dict(spans=spans))

    def test_early_file_members_require_a_unique_symbol_and_both_original_objects(self):
        root = restoration_coverage.ROOT / 'tools/data'
        for transfer, member in [('raw-write', 'dwrite'), ('near-malloc', 'nearmal')]:
            prior = json.loads((root / f'watcom-{transfer}-transfer.json').read_bytes())
            update = json.loads((root / f'watcom-startup-{member}-revision.json').read_bytes())
            row = dict(symbol=prior['symbol'], bytes=prior['bytes'], object=member + '.obj')
            baseline = restoration_coverage.revision_baseline(prior, dict(spans=[row]))
            restoration_coverage.check_source_revision(baseline, update)
            for spans in ([], [row, row], [dict(row, bytes=row['bytes'] + 1)]):
                with self.assertRaisesRegex(ValueError, 'baseline'):
                    restoration_coverage.revision_baseline(prior, dict(spans=spans))
            for key in ('after_sha256', 'after_marker_sha256'):
                with self.assertRaisesRegex(ValueError, 'baseline'):
                    restoration_coverage.revision_baseline({**prior, key: None}, dict(spans=[row]))
            for change in (dict(object='wrong.obj'), dict(prior_marker_sha256='stale'),
                           dict(prior_ordinary_sha256='stale')):
                with self.assertRaisesRegex(ValueError, 'source revision'):
                    restoration_coverage.check_source_revision(baseline, {**update, **change})

    def test_renderer_revision_retains_header_chain_and_both_object_contents(self):
        read = lambda name: json.loads((restoration_coverage.ROOT / 'tools/data' / name).read_bytes())
        prior = read('watcom-page-ports-transfer.json')
        update = read('watcom-render-pgshow-revision.json')
        restoration_coverage.check_source_revision(prior, update)
        for change in (dict(before_source_sha256='x'), dict(source_headers={}),
                       dict(source_sha256=prior['source_sha256']), dict(transferred_ranges=[[0, 1]]),
                       dict(ordinary_content_sha256='x'), dict(baseline_marker_content_sha256='x'),
                       dict(prior_marker_sha256='x'), dict(measured_publics=0)):
            with self.assertRaisesRegex(ValueError, 'source revision'):
                restoration_coverage.check_source_revision(prior, {**update, **change})

    def test_standalone_revision_includes_all_passes_and_marker_content(self):
        root = restoration_coverage.ROOT / 'tools/data'
        prior = json.loads((root / 'watcom-world-sprite-transfer.json').read_bytes())
        update = json.loads((root / 'watcom-render-sprite-inputs.json').read_bytes())
        source = 'src/engine/world_sprite.c'
        result = restoration_coverage.revised_inputs(source, prior, update)
        self.assertEqual(result['transfers'], prior['transfers'])
        self.assertEqual(result['source_sha256'], update['inputs'][source])
        for change in (dict(objects=update['objects'][1:]), dict(inputs={}), dict(before_inputs={}),
                       dict(ordinary_content_sha256='x'), dict(marker_content_sha256='x'),
                       dict(measured_bytes=0), dict(inputs=update['before_inputs'])):
            with self.assertRaisesRegex(ValueError, 'standalone input revision'):
                restoration_coverage.revised_inputs(source, prior, {**update, **change})

    def test_encounter_revision_requires_the_full_trigger_and_geometry_chain(self):
        root = restoration_coverage.ROOT / 'tools/data'
        prior = json.loads((root / 'watcom-encounter-transfer.json').read_bytes())
        update = json.loads((root / 'watcom-encounter-inputs.json').read_bytes())
        source = 'src/fate/encounter_spawn.c'
        result = restoration_coverage.revised_inputs(source, prior, update)
        self.assertEqual(result['transfers'], prior['transfers'])
        self.assertEqual(set(result['source_headers']),
                         {'src/fate/encstate.h', 'src/fate/trigger.h',
                          'src/engine/bgeom.h', 'src/engine/bsprite.h'})
        for path in result['source_headers']:
            missing = {k: v for k, v in update['inputs'].items() if k != path}
            remaining = sorted(set(update['added_headers']) - {path})
            for change in (dict(added_headers=remaining),
                           dict(added_headers=remaining, inputs=missing),
                           dict(inputs={**update['inputs'], path: '0' * 64})):
                with self.subTest(path=path, fields=tuple(change)):
                    with self.assertRaisesRegex(ValueError, 'standalone input revision'):
                        restoration_coverage.revised_inputs(source, prior, {**update, **change})

    def test_inline_transfer_checks_shared_header(self):
        original = Path.read_bytes
        # The video unit now checks vgaport.h during standalone transfers.
        # viewfill.h still reaches the independent inline evidence check.
        header = restoration_coverage.ROOT / 'src/engine/viewfill.h'

        def modified(path):
            return original(path) + (b' ' if path == header else b'')

        with patch.object(Path, 'read_bytes', modified):
            with self.assertRaisesRegex(ValueError, 'Additional transfer header digest differs'):
                restoration_coverage.read_attribution_audit()

    def test_trial_coverage_counts_shared_modules_once(self):
        compiled, linked = scope_bytes()
        other_links = 1226 + 6596 + 1936 + 4303 + 10408 + 32303 + 18114 - 823
        other_links += 3270 + 387 + 109 + 243 + 148 + 181
        collision = 10309 + 520 + 167 + 189 + 823 + 6413 + 65 + 225 + 235 + 184 + 236
        geometry = 1192 + 170 + 425 + 3752
        renderer = 49719 + (0x44220 - 0x43a1d) + 32 - 225 - 1192 - 336 - 999 + 3463
        renderer += 281 + 1679 + 519 + 462 + 490 + 478 + 123 + 403 + 150
        renderer += 401 + 378 + 211 + 238 + 144 + 98 + 213 + 337 + 442 + 160 + 123
        renderer += 883 + 866 + 145 + 208 + 253 + 631 + (0x5d656 - 0x5c7a1)
        drawing = 8116 + 639 + 5380
        startup = 0x111a1 - 0x10010  # ksqrt follows these objects and is already in the baseline.
        frontend = 0x3803e - 0x344e4 - (200 + 129) - (191 + 1605) - 181
        menus = (0x38a16 - 0x3803e) + (0x3b609 - 0x390bc)  # Exclude the private renderer scope.
        multiplayer = (0x136af - 0x134c2) + (0x2e133 - 0x2d1bd) + (0x344e4 - 0x31ec4)
        network = 0x43a1d - 0x40bb4 + (0x44796 - 0x4478c)
        updates = (0x2b3ed - 0x2944b) + (0x2f46b - 0x2f035)
        slots = (0x31ec4 - 0x2f46b) + (0x2e350 - 0x2e133) + (0x4caaa - 0x4ca6e)
        hmi = 1858 + 195 + 2415 + 650 + 1646 + 1806 + 722 + 276 + 175 + 3193 + 84 + 1168
        hmi += 158 + 446 + 106 + 63 + 54 + 72 + 46 + 8
        hmi += 61 + 61 + 172 + 54 + 93 + 43 + 92 + 89 + 74 + 65 + 108 + 77 + 54 + 38
        hmi += 114 + 187 + 124 + 89  # IRQ and timer vectors. DOS I/O is in streams below.
        playback = (0x2eeae - 0x2e350) + (0x60304 - 0x602ca)
        scripts = (0x1e91a - 0x1e41d) + 2 + (0x26a2a - 0x26749) + (0x27a8c - 0x276e5) + 308
        scripts += (0x134c2 - 0x13115) + (0x13860 - 0x136af) + (0x14b50 - 0x13d9f)
        scripts += (0x197f8 - 0x16aa8) + (0x60333 - 0x6032c)
        scripts += (0x11fdd - 0x11f94) + (0x124a1 - 0x123d6)
        streams = (0x60b2b - 0x6040b) + (0x61768 - 0x6126d) + 5 + 465 + 14 + 52 + 29 + 61
        streams += (0x64cfb - 0x6467b) + (0x657ed - 0x656f3) + 9 + 12 + 17 + 29 + 124 + 31
        streams += (0x6316b - 0x63072) + 990 + 49 + 19 + (0x62e83 - 0x62de0)
        strings = (0x6025a - 0x60223) + 31 + 25 + (0x62dce - 0x62c68) + (0x63072 - 0x62efc)
        strings += 37 + (0x632e8 - 0x63272) + 62 + (0x67571 - 0x67491) + 26
        emulator = (0x6ad8d - 0x67a44) + (0x6032c - 0x60322)
        emulator += (0x60321 - 0x60304) + (0x645f7 - 0x6439c)
        runtime = (0x603dc - 0x603a8) + (0x60409 - 0x603de) + (0x63201 - 0x6316b)
        runtime += (0x67491 - 0x6747f) + (0x6e6b9 - 0x6e697)
        runtime += (0x635bb - 0x63415) + (0x6467b - 0x645f7) + (0x6e78d - 0x6e6b9)
        runtime += (0x67058 - 0x67010) + (0x6adb5 - 0x6ad8e)
        runtime += (0x10010 - 0x10000) + (0x601df - 0x5ff08)
        runtime += (0x656f0 - 0x65151) + (0x6b0ea - 0x6af69)
        runtime += (0x60223 - 0x601e0) + (0x62edf - 0x62eb7) + (0x63fb5 - 0x635bb)
        runtime += 154 + 130 + 435
        runtime += 412 + 30 + 22 + 886 + 14 + 305 + 105 + 221 + 205 + 38 + 1 + 90
        runtime += 79 + 47 + 206 + 120 + 99  # CRT entry, exit, DOS EXEC and file startup
        runtime += (0x7326a - 0x72ed2) + (0x70e37 - 0x70744)
        runtime += (0x7139e - 0x70e37) + (0x6ebc0 - 0x6e912) + (0x71dc4 - 0x71c23) + (0x73b48 - 0x735c4)
        runtime += (0x6ec8a - 0x6ebc0) + (0x6fbd8 - 0x6f22c)
        runtime += (0x6f22c - 0x6f1b9) + (0x70064 - 0x6ffe6) + (0x71b86 - 0x7162c)
        runtime += 0x7162c - 0x7139e  # GRAPH sysmtyper
        runtime += 0x701e9 - 0x70064  # GRAPH grcgar
        runtime += (0x6f1b9 - 0x6ec8a) + (0x70744 - 0x701e9)  # mode map and three drivers
        runtime += 0x721f7 - 0x72136  # GRAPH setmoder
        runtime += 0x73ec4 - 0x73cca  # GRAPH conversion and arithmetic
        runtime += (0x72136 - 0x71dc4) + (0x73cca - 0x73b48)  # packed pixels and bitmap driver
        runtime += (0x71c23 - 0x71b86) + (0x72ed2 - 0x72cbd)  # stack, windows and palette services
        runtime += 0x72cbd - 0x721f7  # Hercules, EGA, VGA and SVGA operations
        runtime += 0x735c4 - 0x7326a  # world coordinates and scale factors
        runtime += 0x6ffe6 - 0x6fbd8  # configuration and cursor
        runtime += 7 + 1 + 11 + 3 + 16  # labs, FPE return, common init and heap callbacks
        runtime += 56 + (0x73fe8 - 0x73ec4)  # div and the contiguous conversion block
        players = 0x2c433 - 0x2b3ed - 9 - (0x62 - 0x57) - (0x72 - 0x65) - (0x29a - 0x282)
        sectors = (0x29317 - 0x28710) + (0x1de8e - 0x1daea)
        actors = 0x16aa8 - 0x14b50
        maps = (0x276e5 - 0x26a2a) + (0x28710 - 0x27a8c)
        sprites = ((0x11628 - 0x111a1) + (0x123d6 - 0x11fdd) + (0x129e4 - 0x124a1) +
                   (0x13115 - 0x129e4) + (0x13d9f - 0x13860) + (0x19fbf - 0x19c7d) + (0x1e41d - 0x1de8e))
        display = ((0x2d1bd - 0x2c43d) + (0x38c06 - 0x38a16) + (0x38c0e - 0x38c08) +
                   (0x390bc - 0x38c15))
        panel = ((0x11e54 - 0x11628) + (0x19809 - 0x197f8) + (0x19bff - 0x1980a) +
                 (0x19c58 - 0x19c07) + (0x19c60 - 0x19c5c) + (0x19c7d - 0x19c63) +
                 (0x38c08 - 0x38c06) + (0x38c15 - 0x38c0e))
        joins = ((0x11f94 - 0x11e54) + 1 + 8 + 4 + 3 + 9 + 11 + 13 + 24 + 10 +
                 14 + 2 + 2 + 7 + 8 + 11)
        audio = (0x665e5 - 0x665ab) + (0x6684c - 0x66822) + (0x66b45 - 0x66b1b) + 10
        self.assertEqual(linked, audio + joins + panel + display + sprites + maps + actors + sectors + players +
                         runtime + emulator +
                         strings + streams + scripts +
                         playback + other_links +
                         collision - 823 +
                         13259 + 1886 + geometry + renderer +
                         startup + frontend + menus + network + 5055 + drawing + updates + slots + hmi + multiplayer)
        self.assertEqual(compiled, linked)
        details = trial_details(414639)
        self.assertIn(f'{linked:,} of those bytes', details)
        self.assertIn(f'{compiled:,} distinct CODE bytes', details)
        self.assertIn('99.993%).\nWLINK placed', details)
        self.assertIn('99.993% of demo CODE', details)
        self.assertIn('| Map editor | WLINK | 6,596 | 124 |', details)
        self.assertIn('| Player movement, interaction and weapon input | WLINK | 3,014 | 224 |', details)
        self.assertIn('| Horizontal movement, collision, turn and look | WLINK | 1,095 | 76 |', details)
        self.assertIn('| Sector activation and level puzzle | WLINK | 4,011 | 200 |', details)
        self.assertIn('| Actor movement and targeting | WLINK | 8,024 | 460 |', details)
        self.assertIn('| Initial and destination board loaders | WLINK | 6,463 | 502 |', details)
        self.assertIn('| Sprite motion, sequences and projectiles | WLINK | 8,964 | 406 |', details)
        self.assertIn('| Gameplay frame and menu entries | WLINK | 5,149 | 298 |', details)
        self.assertIn('| Inventory, sprite movement and menu heights | WLINK | 3,242 | 116 |', details)
        self.assertIn('| Panning, player and runtime helpers | WLINK | 447 | 35 |', details)
        self.assertIn('| Audio driver and lock boundaries | WLINK | 152 | 0 |', details)
        self.assertEqual(414639 - linked, 30)
        self.assertIn('| GRAPH drawing, text, state, palette and video | WLINK | 12,122 | 467 |', details)
        self.assertIn('| GRAPH narrowing and arithmetic | WLINK | 506 | 0 |', details)
        self.assertIn('| CGA pixels and bitmap transfers | WLINK | 1,268 | 43 |', details)
        self.assertIn('| GRAPH stack, selectors and DOS palette services | WLINK | 690 | 22 |', details)
        self.assertIn('| Hercules, EGA, VGA and SVGA operations | WLINK | 2,758 | 79 |', details)
        self.assertIn('| GRAPH coordinates, cursor, configuration and video drivers | WLINK | 4,594 | 268 |', details)
        self.assertIn('| Board actors, sequences and crushers | WLINK | 54,755 | 4,719 |', details)
        self.assertIn('| Movement and collision queries | WLINK | 18,543 | 324 |', details)
        self.assertIn('| Menus, configuration and game loop | WLINK | 12,069 | 734 |', details)
        self.assertIn('| Board paths and actor routing | WLINK | 15,145 | 1,015 |', details)
        self.assertIn('| Wall and slope geometry | WLINK | 5,539 | 242 |', details)
        self.assertIn('| Board updates, hit dispatch and input | WLINK | 9,176 | 633 |', details)
        self.assertIn('| Slot transfers and board entry | WLINK | 11,382 | 538 |', details)
        self.assertIn('| HMI drivers, timers and sampled audio | WLINK | 16,736 | 537 |', details)
        self.assertIn('| Playback, spawn, teleport, ripples and RNG | WLINK | 2,968 | 137 |', details)
        self.assertIn('| Level scripts, gameplay and patrols | WLINK | 20,021 | 1,315 |', details)
        self.assertIn('| Stream and DOS file services | WLINK | 7,331 | 54 |', details)
        self.assertIn('| String and memory functions | WLINK | 1,310 | 10 |', details)
        self.assertIn('| x87 emulator, startup and hooks | WLINK | 13,771 | 443 |', details)
        self.assertIn('| DOS vectors and stream formatting | WLINK | 297 | 4 |', details)
        self.assertIn('| Arguments, environment and x87 detection | WLINK | 766 | 32 |', details)
        self.assertIn('| DOS extender entry, trap and selector | WLINK | 743 | 31 |', details)
        self.assertIn('| Stack checks and x87 setup | WLINK | 111 | 4 |', details)
        self.assertIn('| String writers and printf engine | WLINK | 2,661 | 3 |', details)
        self.assertIn('| Process, startup, streams and DOS paths | WLINK | 2,880 | 64 |', details)
        self.assertIn('| Signed division and software conversions | WLINK | 348 | 0 |', details)
        self.assertIn('| Runtime state and initialization | WLINK | 38 | 3 |', details)
        self.assertIn('| Startup callbacks, DOS searches and heap blocks | WLINK | 719 | 6 |', details)
        self.assertIn('| Near-heap growth and program break | WLINK | 1,824 | 45 |', details)
        self.assertIn('| Multiplayer gameplay and input | WLINK | 14,211 | 836 |', details)
        self.assertIn('22,549 of 22,549 unique LE relocation', details)
        self.assertIn('sites in demo CODE (100.000%)', details)
        self.assertIn('| Cache, networking and DPMI | WLINK | 11,891 | 709 |', details)
        self.assertIn('| Presentation, sound and settings | WLINK | 12,888 | 576 |', details)
        self.assertIn('| Startup and gameplay | WLINK | 4,497 | 274 |', details)
        self.assertIn('| VESA, room and sprite renderer | WLINK | 66,654 | 3,894 |', details)
        self.assertIn('| Rotated sprites and overhead map | WLINK | 14,135 | 612 |', details)
        self.assertIn('| TASM rasterizer | WLINK | 5,055 | 367 |', details)
        self.assertNotIn('| Color lookup | WLIB |', details)

    def test_selected_library_bytes_never_count_as_restored_c(self):
        counts = dict(standalone=80, inline=20, combined=100, precompiled=35)
        with patch.object(restoration_coverage, 'COMPILER_TABLE_BYTES', 15):
            self.assertEqual(restoration_coverage.restored_c_bytes(1000, counts, 10), 840)
            with self.assertRaises(ValueError):
                restoration_coverage.restored_c_bytes(159, counts, 10)

    def test_library_selection_cannot_overlap_a_compiled_instruction_or_table(self):
        rows = [dict(address=0, size=20, slices=[[2, 5], [8, 4]])]
        assembly = [dict(raw_offset='0x25600', bytes=20)]

        def span(start, size):
            return dict(raw_offset=hex(0x25600 + start), bytes=size)

        # C can supply the rest of a matching library member, up to either boundary.
        neighbors = [span(0, 2), span(7, 1), span(12, 8)]
        self.assertEqual(library_code_bytes(rows, assembly, neighbors), 9)
        for start, size in [(0, 3), (2, 5), (6, 2), (7, 2), (11, 1), (0, 20)]:
            with self.subTest(start=start, size=size), self.assertRaisesRegex(ValueError, 'overlaps a C object'):
                library_code_bytes(rows, assembly, [span(start, size)])

    def test_library_selections_require_disjoint_assembly_ownership(self):
        assembly = [dict(raw_offset='0x25600', bytes=8), dict(raw_offset='0x25608', bytes=8)]
        rows = [dict(address=0, size=16, slices=[[2, 5], [8, 4]])]
        self.assertEqual(library_code_bytes(rows, assembly), 9)
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            library_code_bytes(rows + rows, assembly)
        with self.assertRaisesRegex(ValueError, 'lacks assembly'):
            library_code_bytes([dict(address=0, size=17)], assembly)
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        for name, values in (
                ('matching-routines', dict(routines=1234, unique_code_bytes=100000)),
                ('matching-assembly', dict(unique_code_bytes=314639)),
                ('matching-initialized', dict(initialized_data_bytes=2345, spans=[
                    dict(object='strings.obj', bytes=2000), dict(binary='startup.bin', bytes=345)])),
                ('matching-graphics-font-dependency', dict(dependency_data_bytes=6789))):
            self.write(name, **values)

    def write(self, name, **values):
        (self.directory / (name + '.json')).write_text(
            json.dumps(dict(target_sha256=TARGET_SHA256, **values)), encoding='utf-8')

    def test_text_evidence_survives_git_line_endings(self):
        lf = b'first\nsecond\n'
        crlf = lf.replace(b'\n', b'\r\n')
        for original in (lf, crlf):
            digest = sha256(original).hexdigest()
            self.assertTrue(text_sha_matches(lf, digest))
            self.assertTrue(text_sha_matches(crlf, digest))
            self.assertFalse(text_sha_matches(b'first\nchanged\n', digest))

    def test_real_audit_accepts_git_checkout_line_endings(self):
        read_bytes = Path.read_bytes
        for ending in (b'\n', b'\r\n'):
            def checkout_bytes(path):
                data = read_bytes(path).replace(b'\r\n', b'\n')
                return data.replace(b'\n', ending)
            with self.subTest(ending=ending), patch.object(Path, 'read_bytes', checkout_bytes):
                self.assertEqual(restoration_coverage.read_attribution_audit()['code_bytes'], 414639)

    def test_renders_independent_inventories_and_mixed_code_caveat(self):
        text = coverage_text(self.directory, libraries=[])
        for expected in ('1,234 routines', '100,000 bytes', '24.12%', '314,639 bytes',
                         '75.883%', '2,345 stored bytes', '6,789 stored bytes',
                         'C objects supply 2,000 bytes', 'assembled blocks supply 345 bytes',
                         'mixed C/inline-assembly'):
            self.assertIn(expected, text)
        self.assertTrue(text.startswith(START))
        self.assertTrue(text.endswith(END))
        split = coverage_text(self.directory, libraries=[('Runtime', 1000)])
        self.assertIn('313,639 bytes', split)
        self.assertEqual(text.splitlines()[1], split.splitlines()[1])
        self.assertIn('Restored C', split.splitlines()[1])
        self.assertIn('1,000 bytes (0.241% of CODE)', split)

    def test_source_data_has_one_owner_and_reconciles(self):
        for span in (dict(bytes=4), dict(binary='a.bin', object='b.obj', bytes=4),
                     dict(object='b.obj', bytes=3)):
            with self.subTest(span=span), self.assertRaisesRegex(ValueError, 'DATA'):
                self.write('matching-initialized', initialized_data_bytes=4, spans=[span])
                coverage_text(self.directory, libraries=[])

    def test_wrong_target_in_any_inventory_is_rejected(self):
        for path in sorted(self.directory.glob('*.json')):
            with self.subTest(inventory=path.stem):
                original = path.read_text()
                payload = json.loads(original)
                payload['target_sha256'] = 'unverified'
                path.write_text(json.dumps(payload))
                with self.assertRaisesRegex(ValueError, 'Coverage target differs'):
                    coverage_text(self.directory)
                path.write_text(original)

    def test_missing_code_bytes_cannot_disappear_from_the_denominator(self):
        self.write('matching-assembly', unique_code_bytes=314638)
        with self.assertRaisesRegex(ValueError, 'CODE coverage total differs'):
            coverage_text(self.directory)

    def test_replacement_preserves_handwritten_sections_and_is_idempotent(self):
        text = 'Introduction\n' + START + '\nold\n' + END + '\nNotes\n'
        generated = coverage_text(self.directory, libraries=[])
        result = update_document(text, generated)
        self.assertEqual(result, 'Introduction\n' + generated + '\nNotes\n')
        self.assertEqual(update_document(result, generated), result)

    def test_missing_duplicate_or_reversed_markers_are_rejected(self):
        for text in ('no block', START, END, START + START + END,
                     START + END + END, END + START):
            with self.subTest(text=text), self.assertRaises(ValueError):
                update_document(text, 'replacement')

    @patch.object(restoration_coverage, 'COMPILER_TABLE_BYTES', 2607)
    def test_attribution_balances_and_replaces_only_its_block(self):
        block = attribution_text(353234, 61405, inline=18907, unknown=1388, libraries=[])
        self.assertIn('| 330,332 | 79.667% |', block)
        self.assertIn('| Compiler tables and alignment | 2,607 | 0.629% |', block)
        self.assertIn('80,312 bytes (19.369% of CODE)', block)
        adjusted = attribution_text(353234, 61405, inline=18907, unknown=1388, libraries=[('Runtime', 1000)])
        self.assertIn('79,312 bytes (19.128% of CODE)', adjusted)
        self.assertIn('| Precompiled libraries | 1,000 | 0.241% |', adjusted)
        self.assertIn('19.463% of CODE.', adjusted)
        self.assertIn('19.704% of CODE.', block)
        original = 'before\n' + ATTR_START + '\nstale\n' + ATTR_END + '\nafter'
        self.assertEqual(update_attribution(original, block), 'before\n' + block + '\nafter')
        with self.assertRaisesRegex(ValueError, 'Invalid CODE attribution'):
            attribution_text(353193, 61445)
        with self.assertRaisesRegex(ValueError, 'Expected one attribution block'):
            update_attribution(original + ATTR_START, block)


if __name__ == '__main__':
    unittest.main()
