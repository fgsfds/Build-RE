"""DOS runtime widths, callback pages, source extents and independence."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
from struct import unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import dos_runtime_state_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class DosRuntimeState(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'watcom_dos_runtime_state.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(2,144))
            yield release,spans

    def test_all_six_spans_assemble_with_exact_original_fixups(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.spans():
                for span,model in zip(spans,data.runtime_groups(release)):
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(row['size'] for row in module_data_ranges(span,body)),len(body))

    def test_original_word_flags_named_arrays_and_minimal_fill(self):
        fields = {name:(kind,count) for name,kind,count in data.CRWD_FIELDS}
        self.assertEqual(fields['__no87'],('H',1))
        self.assertEqual(fields['__psp'],('H',2))
        self.assertEqual(fields['__Extender'],('B',1))
        self.assertEqual(fields['__Envptr'],('I',1))
        self.assertEqual(fields['__Envseg'],('H',1))
        emulator = {name:(kind,count) for name,kind,count in data.DOSINITE_FIELDS}
        self.assertEqual(emulator['sysregs'],('I',14))
        self.assertEqual(emulator['oldidt'],('I',2))
        self.assertEqual(emulator['hooked'],('B',1))
        for release in data.RELEASES:
            crwd,dosinite = data.runtime_groups(release)
            self.assertEqual((len(crwd.fields),len(dosinite.fields)),(65,73))
            self.assertEqual(unpack_from('<I',crwd.fields,61)[0],data.CALLBACKS[release])
            for group in (crwd,dosinite):
                self.assertEqual(len(group.body)-len(group.fields),(-(group.origin+len(group.fields)))%4)

    def test_changed_fields_tails_bindings_and_classification_are_rejected(self):
        for release,spans in self.spans():
            for original in spans:
                model = data.runtime_groups(release)[original['data_ranges'][0]['group']]
                for change in ('body','tail','origin','binding','missing','gap','group'):
                    span,body = deepcopy(original),model.body
                    if change == 'body': body = bytes([body[0]^1])+body[1:]
                    elif change == 'tail': span['size'] += 4
                    elif change == 'origin': span['offset'] += 4
                    elif change == 'binding': span['bindings']['CODE_ORG'] += 4
                    elif change == 'missing': span['data_ranges'] = []
                    elif change == 'gap': span['data_ranges'][1]['size'] += 4
                    else: span['data_ranges'][0]['group'] = 2
                    with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_callback_requires_all_six_descriptor_fields_and_physical_page(self):
        for release,spans in self.spans():
            span = spans[0]
            body = data.runtime_groups(release)[0].body
            for field in range(6):
                changed = deepcopy(span)
                changed['relocations'][0][field] += 1
                with self.subTest(release=release,field=field),self.assertRaises(ValueError):
                    module_data_ranges(changed,body)
            short = deepcopy(span)
            short['relocations'][0].pop()
            with self.assertRaises(ValueError): module_data_ranges(short,body)
            mapped = deepcopy(span)
            mapped['object_relative_offset'] = mapped['offset']
            mapped['offset'] += 3*4096
            mapped['relocations'][0][5] += 3
            self.assertEqual(module_data_ranges(mapped,body),span['data_ranges'])
            mapped['relocations'][0][5] -= 1
            with self.assertRaises(ValueError): module_data_ranges(mapped,body)

    def test_models_need_no_originals_assembly_or_catalogs(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('dos_runtime_state_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from dos_runtime_state_data import *; assert all(sum(len(g.body) for g in runtime_groups(r))==144 for r in RELEASES); print('independent DOS state')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent DOS state',result.stdout)


if __name__ == '__main__':
    unittest.main()
