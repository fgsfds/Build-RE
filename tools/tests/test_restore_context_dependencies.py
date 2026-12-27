import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]


class RestoreContextDependencies(unittest.TestCase):
    def test_context_loads_requested_dependencies_before_inventory(self):
        try:
            import capstone
        except ImportError:
            self.skipTest('full validation supplies the pinned Capstone dependency')
        dependencies = Path(capstone.__file__).resolve().parent.parent
        env = dict(os.environ)
        env.pop('PYTHONPATH', None)
        result = subprocess.run(
            [sys.executable, str(ROOT / 'tools' / 'restore.py'), 'context',
             'vlineasm1_', '--dependencies', str(dependencies)],
            cwd=ROOT, env=env, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['assembly'][0]['symbol'],
                         'vlineasm1_')


    def context(self, routine):
        try:
            import capstone
        except ImportError:
            self.skipTest('full validation supplies the pinned Capstone dependency')
        env = dict(os.environ, PYTHONPATH=str(Path(capstone.__file__).resolve().parent.parent))
        result = subprocess.run(
            [sys.executable, str(ROOT / 'tools' / 'restore.py'), 'context', routine],
            cwd=ROOT, env=env, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_split_assembly_owner_includes_related_compiler_units(self):
        context = self.context('partial_remainder')
        self.assertTrue(context['assembly'])
        self.assertTrue(all('_retained_' in row['symbol'] for row in context['assembly']))
        self.assertTrue({'expstr.obj', 'extfld.obj'} <= {unit['object'] for unit in context['units']})
        self.assertIn('partial_remainder_store_', {row['symbol'] for row in context['routines']})
        self.assertIn('extended_low_eax_at_8f855_', {row['symbol'] for row in context['routines']})

    def test_private_text_shift_needs_only_the_scroll_unit(self):
        context = self.context('TxtShift')
        self.assertFalse(context['assembly'])
        self.assertEqual([unit['object'] for unit in context['units']], ['txtscrl.obj'])
        self.assertTrue({'_ScrollWindow_', 'GrShift_', 'TxtShift_'} <=
                        {row['symbol'] for row in context['routines']})


if __name__ == '__main__':
    unittest.main()
