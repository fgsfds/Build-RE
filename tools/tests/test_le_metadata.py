"""Source-only LE metadata pins and read-only payload validation."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import le
import le_metadata as metadata


def operand_fixture(layout):
    # TEST ONLY: a synthetic zero payload has no game code. Production must
    # verify independently assembled bytes and must never patch their operands.
    payload = bytearray(layout.payload_size)
    for site, (width, target) in layout.operands.items():
        count = min(width, len(payload) - site)
        payload[site:site + count] = target.to_bytes(count, "little")
    return payload


class LoaderMetadata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(metadata.CATALOG.read_text(encoding="ascii"))

    def test_all_complete_loader_pins_without_payload_or_reference_parser(self):
        with patch.object(le, "read_image", side_effect=AssertionError("Reference parser forbidden")):
            for release, expected in metadata.EXPECTED.items():
                layout = metadata.restored_layout(release, self.catalog)
                loader = layout.loader(bytes(metadata.STUB_SIZE))[metadata.STUB_SIZE:]
                self.assertEqual((len(loader), sha256(loader).hexdigest()), expected)

    def test_catalog_and_serializers_work_in_isolation(self):
        with TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "inputs").mkdir()
            for name in ("le.py", "le_metadata.py"):
                shutil.copyfile(metadata.CATALOG.parent.parent / name, target / name)
            shutil.copyfile(metadata.CATALOG, target / "inputs" / metadata.CATALOG.name)
            script = """import le
le.read_image = lambda *args: (_ for _ in ()).throw(AssertionError('Forbidden reference parser'))
import le_metadata as m
for release in m.EXPECTED:
    m.restored_layout(release).loader(bytes(m.STUB_SIZE))
print('three independent loader pins matched')
"""
            result = subprocess.run([sys.executable, "-B", "-I", "-c", "import sys; sys.path.insert(0, '.'); " + script],
                                    cwd=target, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("three independent loader pins matched", result.stdout)

    def test_payload_is_read_only_and_selector_and_short_operand_are_checked(self):
        for release in metadata.EXPECTED:
            layout = metadata.restored_layout(release, self.catalog)
            payload = operand_fixture(layout)
            before = bytes(payload)
            loader = layout.loader(bytes(metadata.STUB_SIZE), payload)
            self.assertEqual(bytes(payload), before)
            self.assertEqual(loader, layout.loader(bytes(metadata.STUB_SIZE)))
            selector_sites = [site for site, (width, _) in layout.operands.items() if width == 2]
            short_sites = [site for site, (width, _) in layout.operands.items() if site + width > len(payload)]
            self.assertEqual((len(selector_sites), len(short_sites)), (1, 1))
            for site in (next(iter(layout.operands)), *selector_sites, *short_sites):
                payload[site] ^= 1
                with self.assertRaisesRegex(ValueError, "operand"):
                    layout.loader(bytes(metadata.STUB_SIZE), payload)
                payload[site] ^= 1
            with self.assertRaisesRegex(ValueError, "payload size"):
                layout.verify_payload(payload[:-1])

    def test_page_counts_order_and_cross_page_records(self):
        expected = ((124, 115, 8, 20378), (125, 116, 16, 20479), (123, 114, 12, 20049))
        for release, counts in zip(metadata.EXPECTED, expected):
            layout = metadata.restored_layout(release, self.catalog)
            pages = layout.image.fixup_pages
            unordered = sum(any(a[2] > b[2] for a, b in zip(page, page[1:])) for page in pages)
            crossing = sum(site // le.PAGE != (site + width - 1) // le.PAGE for site, (width, _) in layout.operands.items())
            self.assertEqual((len(pages), unordered, crossing, sum(map(len, pages))), counts)
            changed = deepcopy(self.catalog)
            raw = changed["releases"][release]["fixup_pages"]
            page = next(page for page in raw if any(r["source_offset"] < 0 for r in page))
            page.remove(next(r for r in page if r["source_offset"] < 0))
            with self.assertRaisesRegex(ValueError, "cross-page"):
                metadata.restored_layout(release, changed)
            changed = deepcopy(self.catalog)
            page = next(page for page in changed["releases"][release]["fixup_pages"] if len(page) > 1)
            page[0], page[1] = page[1], page[0]
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                metadata.restored_layout(release, changed).loader(bytes(metadata.STUB_SIZE))

    def test_schema_rejects_opaque_fields_bad_object_and_selector_target(self):
        release = next(iter(metadata.EXPECTED))
        def check(change):
            changed = deepcopy(self.catalog)
            change(changed["releases"][release])
            with self.assertRaises(ValueError):
                metadata.restored_layout(release, changed)
        check(lambda data: data.update(raw_bytes=[1, 2, 3]))
        check(lambda data: data["objects"][0].update(stored_size=1))
        check(lambda data: data["fixup_pages"][0][0].update(target_object=True))
        check(lambda data: data["fixup_pages"][0][0].update(target_offset=0xffffffff))
        check(lambda data: data["fixup_pages"][0][0].update(kind="raw"))
        check(lambda data: next(r for p in data["fixup_pages"] for r in p if r["kind"] == "selector16").update(target_offset=0))

    def test_reference_supplies_only_payload_and_debug_oracle(self):
        release = next(iter(metadata.EXPECTED))
        layout = metadata.restored_layout(release, self.catalog)
        stub = bytes(metadata.STUB_SIZE)
        payload = bytes(operand_fixture(layout))
        reference = layout.loader(stub) + payload + b"debug oracle"
        with patch.object(le, "read_image", side_effect=AssertionError("Reference parser forbidden")):
            image = metadata.restored_image(reference, stub, release)
        self.assertEqual(image.payload, payload)
        self.assertEqual(image.debug, b"debug oracle")
        self.assertEqual(image.fixup_pages, layout.image.fixup_pages)
        changed = bytearray(reference)
        changed[metadata.STUB_SIZE + 0x1c] ^= 1
        with self.assertRaisesRegex(ValueError, "source metadata"):
            metadata.restored_image(changed, stub, release)


if __name__ == "__main__":
    unittest.main()
