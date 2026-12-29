"""Calendar semantics, DOS widths, source pins and exact exclusion boundaries."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import calendar_status_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class CalendarStatusData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in ('watcom_calendar_data.s','status_runtime_data.s')]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(7,167))
            yield release,spans

    def model(self,release,span):
        row = span['data_ranges'][0]
        start = data.KINDS[row['kind']][2]
        return data.all_fields(release)[start+row['group']]

    def test_all_21_original_spans_assemble_to_pinned_hashes(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,self.model(release,span).body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_transposed_names_and_calendar_endpoints_have_no_implicit_terminators(self):
        for names in (data.MONTH_NAMES,data.WEEKDAY_NAMES):
            body = data.transposed_names(names)
            self.assertEqual(len(body),3*len(names))
            self.assertNotIn(b'\0',body)
            for month,name in enumerate(names):
                self.assertEqual(bytes(body[month+position*len(names)] for position in range(3)),name.encode('ascii'))
        common,leap = data.cumulative_days(False),data.cumulative_days(True)
        self.assertEqual((len(common),common[-1],len(leap),leap[-1]),(13,365,13,366))
        self.assertEqual([b-a for a,b in zip(common,leap)],[0,0]+[1]*11)
        self.assertEqual(data.all_fields(data.RELEASES[0])[3].body,b'\xff\xff')

    def test_values_tails_bindings_placement_fixups_and_classification_are_required(self):
        for release,spans in self.registrations():
            self.assertEqual(sorted(s['size'] for s in spans),[2,2,2,4,48,52,57])
            for original in spans:
                for change in ('body','tail','origin','binding','classification','fixup'):
                    span,body = deepcopy(original),self.model(release,original).body
                    if change == 'body':
                        body = bytes([body[0]^1])+body[1:]
                    elif change == 'tail':
                        span['size'] += 3
                        span['data_ranges'][0]['size'] += 3
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'classification':
                        span['data_ranges'] = []
                    else:
                        span['relocations'] = [[0,7,0,3,1]]
                    with self.subTest(change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_models_need_no_originals_sources_or_catalogs(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('calendar_status_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name,root / name)
            script = "import sys; sys.path.insert(0,'.'); from calendar_status_data import *; assert all(sum(len(f.body) for f in all_fields(r))==167 for r in RELEASES); print('independent calendar and status declarations')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent calendar and status declarations',result.stdout)


if __name__ == '__main__':
    unittest.main()
