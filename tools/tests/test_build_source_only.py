"""Independent-construction invariants and fail-closed publication boundaries."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import build_source_only as independent


def targets_for(results):
    return tuple((release, 'PS.EXE', *independent.file_pin(body), 0, 0)
                 for release, body in results.items())


class SourceOnlyBuild(unittest.TestCase):
    def test_source_extent_hash_and_conflicting_overlap_checks_precede_mutation(self):
        body, mask = bytearray(8), bytearray(8)
        independent.put(body, mask, 2, b'abcd', 'field', 4, sha256(b'abcd').hexdigest())
        independent.put(body, mask, 3, b'bc', 'equal overlap')
        before = bytes(body), bytes(mask)
        for offset, value, size, pin in ((-1, b'a', None, None), (8, b'a', None, None),
                (True, b'a', None, None), (2, b'abcd', 3, None),
                (2, b'abcd', None, '0' * 64), (3, b'bx', None, None)):
            with self.subTest(offset=offset, value=value, size=size, pin=pin), self.assertRaises(ValueError):
                independent.put(body, mask, offset, value, 'invalid', size, pin)
            self.assertEqual((bytes(body), bytes(mask)), before)

    def test_all_targets_must_match_before_any_executable_is_changed(self):
        results = dict(first=b'first', second=b'second', third=b'third')
        targets = targets_for(results)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            existing = root / 'first' / 'PS.EXE'
            existing.parent.mkdir()
            existing.write_bytes(b'previous output')
            invalid_sets = [targets[:-1], targets + (targets[-1],)]
            for index in (2, 3, 4):
                changed = list(targets[-1])
                changed[index] = '0' * 64 if index == 4 else changed[index] + 1
                invalid_sets.append((*targets[:-1], tuple(changed)))
            invalid_sets.append((*targets[:-1], ('../escape', *targets[-1][1:])))
            for bad in invalid_sets:
                with self.subTest(targets=bad), self.assertRaises(ValueError):
                    independent.write_accepted(results, bad, root)
                self.assertEqual(existing.read_bytes(), b'previous output')
                self.assertFalse((root / 'second').exists())
                self.assertFalse((root / 'third').exists())
            escaping = dict(results)
            escaping['../escape'] = escaping.pop('third')
            bad_name = list(targets[1])
            bad_name[1] = '../escape.exe'
            for values, bad in ((escaping, targets_for(escaping)),
                                (results, (targets[0], tuple(bad_name), targets[2]))):
                with self.assertRaises(ValueError):
                    independent.write_accepted(values, bad, root)
                self.assertEqual(existing.read_bytes(), b'previous output')
                self.assertFalse((root / 'second').exists())
            independent.write_accepted(results, targets, root)
            for release, value in results.items():
                self.assertEqual((root / release / 'PS.EXE').read_bytes(), value)

    def test_missing_and_extra_candidate_results_are_rejected(self):
        results = dict(first=b'one', second=b'two', third=b'three')
        with TemporaryDirectory() as directory:
            out = Path(directory) / 'accepted'
            for wrong in ({}, dict(first=b'one'), dict(results, extra=b'extra')):
                with self.assertRaises(ValueError):
                    independent.write_accepted(wrong, targets_for(results), out)
                self.assertFalse(out.exists())

    def test_binary_includes_are_rejected_in_nested_source(self):
        with TemporaryDirectory() as directory, patch.object(independent, 'ROOT', Path(directory)):
            path = Path(directory) / 'src' / 'nested' / 'field.inc'
            path.parent.mkdir(parents=True)
            path.write_text('; incbin in a comment\n# .incbin in a comment\n.ascii "incbin"\n')
            independent.check_source_includes()
            for directive in ('incbin "payload.bin"', '.INCBIN "payload.bin"',
                              'blob: .incbin "payload.bin"', 'blob incbin "payload.bin"',
                              'times 2 incbin "payload.bin"'):
                path.write_text(directive + '\n')
                with self.assertRaises(ValueError): independent.check_source_includes()

    def run_isolated(self, script, *args, optimize=False):
        command = [sys.executable, '-B', '-I']
        if optimize: command.append('-O')
        return subprocess.run([*command, '-c', f'import sys;sys.path.insert(0,{str(TOOLS)!r});\n' + script, *map(str, args)],
                              capture_output=True, text=True)

    def test_import_does_not_install_a_global_reference_guard(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'PS.EXE'
            path.write_bytes(b'test fixture')
            result = self.run_isolated("from pathlib import Path\nimport build_source_only\nprint(Path(sys.argv[1]).read_bytes().decode())", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('test fixture', result.stdout)

    def test_real_file_audit_blocks_originals_but_allows_write_only_output(self):
        script = '''from pathlib import Path
import os
from build_source_only import SourceInputAudit
root=Path(sys.argv[1]);out=root/'accepted';out.mkdir()
guard=SourceInputAudit(out);sys.addaudithook(guard)
for path in (root/'PS.EXE',root/'EX.EXE',root/'dos-stub.bin',root/'reference-archive'/'payload.dat'):
    try:path.read_bytes()
    except RuntimeError:pass
    else:raise SystemExit('forbidden read succeeded')
for flags in (os.O_RDONLY,os.O_RDWR):
    try:os.open(root/'PS.EXE',flags)
    except RuntimeError:pass
    else:raise SystemExit('forbidden os.open succeeded')
(out/'PS.EXE').write_bytes(b'accepted fixture')
for path in (out/'PS.EXE',):
    try:path.read_bytes()
    except RuntimeError:pass
    else:raise SystemExit('EXE read succeeded')
for path in (root/'EX.EXE',root/'dos-stub.bin'):
    try:path.write_bytes(b'overwrite')
    except RuntimeError:pass
    else:raise SystemExit('forbidden write succeeded')
if guard.forbidden_attempts!=9:raise SystemExit('wrong forbidden count')
print('guard active')
'''
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('PS.EXE', 'EX.EXE', 'dos-stub.bin', 'reference-archive/payload.dat'):
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b'original fixture')
            result = self.run_isolated(script, root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('guard active', result.stdout)
            self.assertEqual((root / 'accepted' / 'PS.EXE').read_bytes(), b'accepted fixture')
            self.assertEqual((root / 'EX.EXE').read_bytes(), b'original fixture')

    def test_optimized_python_preserves_extent_overlap_and_complete_pin_guards(self):
        script = '''from pathlib import Path
from build_source_only import put,write_accepted
root=Path(sys.argv[1]);body=bytearray(b'ab');mask=bytearray([1,1])
actions=(lambda:put(body,mask,0,b'xx','conflict'),
         lambda:put(body,mask,3,b'x','outside'),
         lambda:write_accepted({'first':b'a'},(('first','PS.EXE',1,0,'0'*64,0,0),),root/'accepted'))
for action in actions:
    try:action()
    except ValueError:pass
    else:raise SystemExit('guard disabled by optimization')
if (root/'accepted').exists():raise SystemExit('accepted output was written')
print('optimized guards active')
'''
        with TemporaryDirectory() as directory:
            result = self.run_isolated(script, directory, optimize=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('optimized guards active', result.stdout)

    def test_cli_retains_only_diagnostics_when_one_of_three_pins_fails(self):
        script = '''from pathlib import Path
from types import SimpleNamespace
import json
import build_source_only as m
root=Path(sys.argv[1]);inputs=root/'repo'/'tools'/'inputs';inputs.mkdir(parents=True)
results={'first':b'one','second':b'two','third':b'three'}
targets=tuple((r,'PS.EXE',*m.file_pin(b),0,0) for r,b in results.items())
(inputs/'source-spans.json').write_text(json.dumps({r:{} for r in results}))
m.ROOT=root/'repo'
m.build_api=lambda:SimpleNamespace(TARGETS=targets,INPUTS=inputs,select_nasm=lambda override:'unused')
m.source_stub=lambda *a:(b'stub',bytearray([1]*4))
m.source_executable=lambda nasm,scratch,stub,target,reg,jobs:((b'wrong' if target[0]=='third' else results[target[0]]),{})
sys.exit(m.main(['--out',str(root/'accepted'),'--diagnostics',str(root/'diagnostics')]))
'''
        with TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_isolated(script, root)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn('no accepted EXE output was written', result.stderr)
            self.assertFalse((root / 'accepted').exists())
            report = json.loads((root / 'diagnostics' / 'report.json').read_text())
            self.assertEqual([r['whole_pin_matches'] for r in report['releases'].values()], [True, True, False])
            self.assertEqual(report['python_read_audit']['forbidden_attempts'], 0)
            self.assertEqual(len(list((root / 'diagnostics').rglob('*.candidate.bin'))), 3)


if __name__ == '__main__': unittest.main()
