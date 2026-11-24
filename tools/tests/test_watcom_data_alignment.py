"""Only the historically proved minimal runtime gaps receive alignment credit."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations
from watcom_data_alignment import alignment_spans,keyboard_alignment_span


class WatcomDataAlignment(unittest.TestCase):
    def keyboard_spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            span, = [s for s in object_source_spans(registration) if s['source'] == 'keyboard_const_alignment.s']
            self.assertEqual((span['offset'],span['size']),keyboard_alignment_span(release))
            yield release,span

    def test_three_keyboard_const_gaps_assemble_without_interior_gap_credit(self):
        with TemporaryDirectory() as directory:
            for release,span in self.keyboard_spans():
                body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual((len(body),sha256(body).hexdigest()),(2,span['sha256']))
                verify_module_relocations(body,span)
                self.assertEqual(module_data_ranges(span,body),span['data_ranges'])
                mapped = deepcopy(span)
                mapped['object_relative_offset'] = mapped['offset']
                mapped['offset'] += 3*4096
                self.assertEqual(module_data_ranges(mapped,body),span['data_ranges'])

    def test_keyboard_padding_cannot_cover_interior_bytes_or_use_runtime_origins(self):
        for release,original in self.keyboard_spans():
            for change in ('body','origin','extent','binding','boundary','release','missing','fixup','mapping'):
                span,body = deepcopy(original),b'\0\0'
                if change == 'body': body = b'\1\0'
                elif change == 'origin':
                    span['offset'] = alignment_spans(release)[0][1]
                    span['bindings']['CODE_ORG'] = span['offset']
                elif change == 'extent':
                    span['size'] += 4
                    span['data_ranges'][0]['size'] += 4
                    body += b'\0'*4
                elif change == 'binding': span['bindings']['CODE_ORG'] += 4
                elif change == 'boundary': span['data_ranges'][0]['boundary'] = 16
                elif change == 'release': span['data_ranges'][0]['release'] = 'unknown'
                elif change == 'missing': span['data_ranges'] = []
                elif change == 'fixup': span['relocations'] = [[0,2,0,3,1]]
                else:
                    span['object_relative_offset'] = span['offset']
                    span['offset'] += 4
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)

    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'watcom_data_alignment.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(3,6))
            yield release,spans

    def test_all_nine_original_gaps_assemble_as_minimal_zero_alignment(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.spans():
                self.assertEqual([(s['offset'],s['size']) for s in spans],
                                 [(start,size) for _,start,size in alignment_spans(release)])
                for span in spans:
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    self.assertEqual(body,bytes((-span['offset'])%4))
                    verify_module_relocations(body,span)
                    self.assertEqual(module_data_ranges(span,body),span['data_ranges'])

    def test_unproved_gaps_and_modified_classifications_are_rejected(self):
        for release,spans in self.spans():
            for original in spans:
                for change in ('body','extent','origin','binding','boundary','release','missing','extra','fixup'):
                    span,body = deepcopy(original),bytes(original['size'])
                    if change == 'body': body = b'\x01'+body[1:]
                    elif change == 'extent':
                        span['size'] += 4
                        span['data_ranges'][0]['size'] += 4
                    elif change == 'origin': span['offset'] += 4
                    elif change == 'binding': span['bindings']['CODE_ORG'] += 4
                    elif change == 'boundary': span['data_ranges'][0]['boundary'] = 16
                    elif change == 'release': span['data_ranges'][0]['release'] = 'unknown'
                    elif change == 'missing': span['data_ranges'] = []
                    elif change == 'extra': span['data_ranges'].append(dict(span['data_ranges'][0]))
                    else: span['relocations'] = [[0,2,0,3,1]]
                    with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_physical_object_mapping_preserves_only_object_relative_placement(self):
        for release,spans in self.spans():
            for original in spans:
                mapped = deepcopy(original)
                mapped['object_relative_offset'] = mapped['offset']
                mapped['offset'] += 3*4096
                self.assertEqual(module_data_ranges(mapped,bytes(mapped['size'])),original['data_ranges'])
                mapped['object_relative_offset'] += 4
                with self.assertRaises(ValueError): module_data_ranges(mapped,bytes(mapped['size']))


if __name__ == '__main__':
    unittest.main()
