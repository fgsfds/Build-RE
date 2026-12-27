"""Serial and parallel assemblers have the same results and failure semantics."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_powerslave as build


class AssemblyBatchTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.scratch = Path(tmp.name)
        self.spans = [dict(source="test.asm", bindings=dict(N=i)) for i in range(2)]

    def results(self, jobs):
        return list(build.assemble_spans("nasm", self.scratch, self.spans, jobs))

    def test_isolated_scratch_order_and_serial_fallback(self):
        barrier = Barrier(2, timeout=10)

        def assemble(nasm, scratch, source, N):
            dest = scratch / "span.bin"
            dest.write_bytes(bytes([N]))
            if scratch != self.scratch:
                barrier.wait()
            return dest.read_bytes()

        with patch.object(build, "assemble", side_effect=assemble):
            expected = list(zip(self.spans, [b"\0", b"\1"]))
            self.assertEqual(self.results(1), expected)
            self.assertEqual(self.results(2), expected)
            with self.assertRaises(ValueError):
                self.results(0)

    def test_worker_errors_propagate(self):
        with patch.object(build, "assemble", side_effect=ValueError("failed span")):
            with self.assertRaisesRegex(ValueError, "failed span"):
                self.results(2)

    def test_suite_checked_on_entry_and_exit(self):
        self.spans = [dict(source="test.s", bindings={})]
        with patch.object(build, "assemble_gnu", return_value=b"data") as assembler, \
                patch.object(build, "select_tools", side_effect=[{"as": "a"}, {"as": "b"}]):
            with self.assertRaisesRegex(ValueError, "tool selection changed"):
                self.results(2)
            self.assertEqual(assembler.call_args.kwargs["tools"], {"as": "a"})
