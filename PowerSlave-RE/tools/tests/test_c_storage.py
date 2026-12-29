"""Check whole-module initialized and zero-filled OMF contributions."""
from dataclasses import replace
from hashlib import sha256
from struct import pack
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audio_random_data
import keyboard_header_retention as key_header
import keyboard_names
from c_storage import data_targets, keyboard_layout
from c_restoration import _apply_code_fixup
from c_storage import separate_random_tail
from mact_random_tail_data import RELEASES, random_tail_field
from c_storage import aligned_strings, callback_targets, check_initializers, verify_storage, verify_table
from compiler_buffer_residue import residue_fields
from omf_fixups import Fixup


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.debug = SimpleNamespace(
            segments=[(0, 1, None, [(10, 5)]), (100, 3, None, [(4, 5)]), (700, 3, None, [(8, 5)])],
            globals=[(100, 3, 5, 2, b"_d"), (700, 3, 5, 2, b"_a"), (704, 3, 5, 2, b"_b"),
                     (732, 3, 6, 2, b"_b")],
        )
        self.field = dict(offset=100, object=3, size=2, relocations=[],
                          sha256=sha256(b"te").hexdigest(), source="first.asm")
        self.spans = {
            "other_object_stored_sizes": {"3": 104}, "other_object_sizes": {"3": 708},
            "extra_object_sources": [self.field, dict(self.field, object=2)],
            "angle_table.asm": [999, 2, sha256(b"st").hexdigest()], "bindings": {"ANG_TABLE": 102},
        }
        self.sections = [None, dict(name="_TEXT", cls="CODE", data=b"x"),
                         dict(name="_DATA", cls="DATA", data=b"test"),
                         dict(name="_BSS", cls="BSS", data=b""),
                         dict(name="_BSS", cls="BSS", data=bytes(8))]
        self.pubs = [(1, 0, "call_"), (2, 0, "_d"), (4, 0, "_a"), (4, 4, "_b")]

    def check(self, fixups=()):
        verify_storage(self.debug, self.spans, 0, self.sections, self.pubs, fixups)

    def test_explicit_frame_must_address_the_target_object(self):
        # A TASM external declared inside _TEXT has a valid DGROUP offset,
        # but WLINK emits a code relocation for it. Test both directions.
        def resolve(frame, obj):
            data = bytearray(4)
            tables = {"descriptors": {0: (7, 0, obj, 100)}, "locals": {},
                      "symbol_map": {}, "pub_map": {}, "bindings": {"_d": 100},
                      "debug_globals": {"_d": {(obj, 100)}}}
            fixup = Fixup(1, 0, 4, 9, False, (0, frame), (2, 1), 0)
            _apply_code_fixup(data, fixup, 1, self.sections, 0, tables, [None, "_d"],
                              "unit", "sample", set())
            return bytes(data)

        for frame, obj in ((1, 1), (2, 3), (4, 3)):
            self.assertEqual(resolve(frame, obj), pack("<I", 100))
        for frame, obj in ((1, 3), (2, 1), (0, 3), (5, 3)):
            with self.subTest(frame=frame, obj=obj), self.assertRaisesRegex(ValueError, "segment frame"):
                resolve(frame, obj)

    def test_segment_relative_statics_require_verified_storage_and_a_real_le_site(self):
        bases = verify_storage(self.debug, self.spans, 0, self.sections, self.pubs, [],
                               include_private=True)
        self.assertEqual(bases, {2: 100, 4: 700})
        self.assertEqual(verify_storage(self.debug, self.spans, 0, self.sections, self.pubs, []), {})

        def resolve(index, addend, target, verified=bases, relative=False):
            descriptors = None if target is None else {0: (7, 0, 3, target)}
            tables = {"descriptors": descriptors, "verified_bases": verified}
            fixup = Fixup(1, 0, 4, 9, relative, (1, 2), (0, index), 0)
            data = bytearray(pack("<i", addend))
            sites = set()
            _apply_code_fixup(data, fixup, 1, self.sections, 0, tables, [], "unit", "sample", sites)
            self.assertEqual(sites, {0})
            return bytes(data)

        self.assertEqual(resolve(2, 0, 100), pack("<I", 100))
        self.assertEqual(resolve(4, 4, 704), pack("<I", 704))
        for args in ((2, 0, None), (2, 0, 100, {}), (4, 4, 704, {2: 100}), (2, 4, 104),
                     (4, -1, 699), (4, 8, 708), (4, 0, 704), (4, 4, 704, bases, True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                resolve(*args)

    def test_published_table_ends_before_the_independent_retail_tail(self):
        data = audio_random_data.packed_data()
        section = dict(name="_DATA", cls="DATA", data=data)
        for release in RELEASES[:2]:
            tail = random_tail_field(release)
            base = tail.origin - len(data)
            size = len(data) + tail.size
            field = dict(object=3, offset=tail.origin, size=tail.size, source="mact_random_tail.s",
                         sha256=sha256(tail.body).hexdigest(), bindings=tail.bindings, relocations=[],
                         data_ranges=[dict(kind="mact_random_tail_fields", release=release,
                                           offset=0, size=tail.size)])

            def verified(rows, sec=section, extent=size, version=release):
                return separate_random_tail({"extra_object_sources": rows}, base, extent, sec, version)

            self.assertTrue(verified([field]))
            self.assertFalse(verified([]))
            self.assertFalse(verified([field, field]))
            self.assertFalse(verified([field], extent=size - 1))
            self.assertFalse(verified([field], version=RELEASES[2]))
            self.assertFalse(verified([field], sec=dict(section, data=data[::-1])))
            self.assertFalse(verified([dict(field, sha256="0" * 64)]))
            with self.assertRaises(ValueError):
                verified([dict(field, relocations=[[0, 7, 0, 3, 0, 4]])])

    def test_private_table_requires_complete_unique_module_field(self):
        table = dict(name="CONST2", cls="DATA", data=b"ABC")
        target = dict(self.field, size=3, sha256=sha256(b"ABC").hexdigest())
        pad = dict(self.field, offset=103, size=1, sha256=sha256(bytes(1)).hexdigest(),
                   data_ranges=[dict(kind="zero_alignment", boundary=4, offset=0, size=1)])
        self.spans["extra_object_sources"] = [target, pad]
        del self.spans["angle_table.asm"]

        def check(section=table, fixups=(), records=None):
            sections = self.sections[:2] + [section]
            return verify_table(self.debug, self.spans, 0, sections, fixups, records)

        self.assertEqual(check(), {2: 100})
        for section in (dict(table, data=b"AXC"), dict(table, data=b"AB"),
                        dict(table, name="CONST"), dict(table, cls="BSS")):
            with self.subTest(section=section), self.assertRaises(ValueError):
                check(section)
        with self.assertRaises(ValueError):
            check(fixups=[SimpleNamespace(segment=2)])
        with self.assertRaises(ValueError):
            check(records=lambda base, length: [[3]] if length == 4 else [])
        with self.assertRaises(ValueError):
            check(records=lambda base, length: [[1]] if length == 3 else [])
        pad["data_ranges"][0]["kind"] = "bytes"
        with self.assertRaises(ValueError):
            check()
        pad["data_ranges"][0]["kind"] = "zero_alignment"
        self.debug.segments[1] = (100, 3, None, [(4, 8)])
        with self.assertRaises(ValueError):
            check()
        self.debug.segments[1] = (100, 3, None, [(4, 5), (3, 5)])
        self.spans["other_object_stored_sizes"]["3"] = 107
        self.spans["extra_object_sources"].append(dict(target, offset=104))
        with self.assertRaises(ValueError):
            check()

    def test_fragmented_initializers_and_module_scoped_publics(self):
        self.check([SimpleNamespace(segment=1)])
        for public in ((4, 0, "_b"), (4, 4, "_a"), (4, 8, "_b"), (3, 0, "_b")):
            self.pubs[-1] = public
            with self.subTest(public=public), self.assertRaises(ValueError):
                self.check()
        self.pubs.pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_reject_nonzero_or_misclassified_storage_and_truncation(self):
        for idx, change in ((4, dict(data=b"x" + bytes(7))), (4, dict(cls="DATA")),
                            (4, dict(data=bytes(7))), (2, dict(cls="BSS")),
                            (2, dict(data=b"best")), (2, dict(data=b"tesT"))):
            original = self.sections[idx]
            self.sections[idx] = original | change
            with self.subTest(idx=idx, change=change), self.assertRaises(ValueError):
                self.check()
            self.sections[idx] = original
        for index in (2, 3, 4):
            with self.assertRaises(ValueError):
                self.check([SimpleNamespace(segment=index)])
        self.spans["other_object_stored_sizes"]["3"] -= 1
        with self.assertRaises(ValueError):
            self.check()

    def test_repeated_aligned_strings_require_all_entries_and_exact_starts(self):
        block = b"x\0ABfoo\0x\0"
        texts = {b"x\0": (100, 108), b"foo\0": (104,)}
        references = [Fixup(1, site, 4, 9, False, (5, None), (0, 2), 0) for site in (0, 4, 8)]

        def check(data=block, positions=(0, 4, 8), fixups=references, catalog=texts):
            sections = [None, dict(cls="CODE", data=pack("<3I", *positions))]
            with patch("c_storage.literal_index", return_value=catalog):
                return aligned_strings("test", 100, data, sections, fixups, 2)

        self.assertEqual(check(), {(102, 2)})
        for changes in (dict(data=block[:-1]), dict(data=block + b"\0"),
                        dict(data=block.replace(b"foo", b"bar")), dict(positions=(0, 4, 0)),
                        dict(positions=(2, 4, 8)), dict(positions=(0, 5, 8)),
                        dict(fixups=references[1:]), dict(catalog={b"x\0": (100, 108)}),
                        dict(fixups=[replace(references[0], relative=True), *references[1:]])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)

    def test_name_bank_can_reuse_a_string_but_must_use_every_string_start(self):
        entries = [Fixup(3, off, 4, 9, False, (5, None), (0, 2), 0) for off in (0, 4, 8)]
        block = b"A\0XYB\0"

        def check(positions=(0, 4, 0), bank=3, name="_DATA", fixups=entries):
            sections = [None, None, None, dict(name=name, cls="DATA", data=pack("<3I", *positions))]
            with patch("c_storage.literal_index", return_value={b"A\0": (100,), b"B\0": (104,)}):
                return aligned_strings("test", 100, block, sections, fixups, 2, pointer_segment=bank)

        self.assertEqual(check(), {(102, 2)})
        for change in (dict(positions=(0, 1, 0)), dict(positions=(0, 0, 0)),
                       dict(bank=None), dict(name="CONST2"),
                       dict(fixups=[replace(entries[0], relative=True), *entries[1:]])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(**change)

    def test_keyboard_gaps_require_the_original_header_record(self):
        release = "powerslave-us-retail"
        group = key_header.groups(release)[0]
        size = len(group.body)
        bindings = dict(CODE_ORG=group.offset, TEXT_VARIANT=key_header.VARIANTS.index(release),
                        HEADER_RETENTION_PART=0)
        row = dict(source=key_header.SOURCE, object=3, offset=group.offset, size=size,
                   sha256=sha256(group.body).hexdigest(), bindings=bindings, relocations=[],
                   data_ranges=[dict(kind=key_header.KIND, offset=0, size=size)])

        def check(field=row, gaps=((group.offset, size),)):
            check_initializers({"extra_object_sources": [field]}, group.offset, bytes(size), [], {},
                               lambda at, length: [], release=release, gaps=gaps)

        check()
        for change in (dict(gaps=()), dict(gaps=((group.offset + 1, size),)),
                       dict(field=dict(row, bindings=dict(bindings, HEADER_RETENTION_PART=1))),
                       dict(field=dict(row, sha256=sha256(bytes(size)).hexdigest())),
                       dict(field=dict(row, bindings=dict(bindings, TEXT_VARIANT=2)))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(**change)

    def test_keyboard_layout_requires_complete_bank_and_last_scan_at_byte_boundary(self):
        release = "powerslave-us-retail"
        names = keyboard_names.restored_names(release)
        groups = [(names.fields[0].offset, 596), (names.bank_offset - 276, 828), (0x20000, 408)]
        sections = [(2, dict(name="CONST")), (4, dict(name="_DATA", cls="DATA", data=bytes(828))),
                    (6, dict(name="_BSS", cls="BSS", data=bytes(405)))]
        symbols = [(4, 12, "_oldkeyboardisr"), (4, 276, "_ScanStrings"), (6, 404, "_KB_LastScan")]
        pointers = [SimpleNamespace(offset=off) for off in range(276, 700, 4)]

        def check(banks=groups, parts=sections, pubs=symbols, slots=pointers):
            return keyboard_layout(release, banks, parts, pubs, {4: slots})

        self.assertEqual(check(), (4, (groups[1][0] + 10, 2), 6))
        for change in (dict(pubs=symbols[:-1]), dict(slots=pointers[1:]),
                       dict(slots=[pointers[1], *pointers[1:]]),
                       dict(parts=sections[:2]), dict(banks=[*groups[:2], (0x20000, 409)]),
                       dict(parts=[*sections[:2], (6, dict(name="_BSS", cls="BSS", data=bytes(404)))])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(**change)

    def test_only_pinned_compiler_residue_can_vary_between_literals(self):
        release = "powerslave-us-retail"
        model = residue_fields(release)[6]
        size = len(model.body)
        row = dict(source="compiler_buffer_residue.s", object=3, offset=model.origin,
                   size=size, sha256=sha256(model.body).hexdigest(), relocations=[],
                   bindings=model.bindings,
                   data_ranges=[dict(kind="compiler_buffer_residue", offset=0, size=size,
                                     release=release, field=model.selector)])
        gap = (model.origin, size)

        def check(field=row, gaps=(gap,), loader=()):
            check_initializers({"extra_object_sources": [field]}, model.origin, bytes(size),
                               [], {}, lambda base, length: list(loader), release=release, gaps=gaps)

        check()
        # The first utility gap has one SEGDEF byte followed by compiler residue.
        prefix = dict(source="utility_segment_metadata.asm", object=3, offset=model.origin - 1,
                      size=1, sha256=sha256(b"\x01").hexdigest(), relocations=[])
        fields = {"extra_object_sources": [prefix, row]}

        def split_field(marker):
            check_initializers(fields, model.origin - 1, bytes([marker]) + bytes(size),
                               [], {}, None, release=release, gaps=[(model.origin - 1, size + 1)])

        split_field(1)
        with self.assertRaisesRegex(ValueError, "Initializer mismatch"):
            split_field(2)

        for changes in (dict(gaps=()), dict(gaps=[(model.origin, size - 1)]),
                        dict(field=dict(row, data_ranges=[])), dict(field=dict(row, bindings={})),
                        dict(field=dict(row, sha256="0" * 64)), dict(loader=[[0, 7, 0, 3, 0, 4]])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)

    def test_writable_pointer_requires_owner_scope_and_exact_initialization(self):
        local = (2, 0, "_zone")
        public = (2, 4, "_name")
        self.debug.globals = [(100, 3, 5, 3, b"_zone"), (104, 3, 5, 2, b"_name")]
        self.debug.segments = [(0, 1, None, [(10, 5)]), (100, 3, None, [(8, 5)])]
        sections = self.sections[:3]
        sections[2]["data"] = b"UTC" + bytes(5)
        pointer = Fixup(2, 4, 4, 9, False, (5, None), (2, 1), 0)
        entries = [None, "_zone"]
        records = [[4, 7, 0, 3, 100, 0]]
        field = dict(self.field, size=8, relocations=records,
                     sha256=sha256(b"UTC" + bytes(1) + pack("<I", 100)).hexdigest())
        spans = dict(self.spans, other_object_stored_sizes={"3": 108}, extra_object_sources=[field])
        del spans["angle_table.asm"]

        def check(f=pointer, indices=frozenset({1}), defs=(local, public), names=entries,
                  loader=records, private=(local,)):
            named = data_targets(self.debug, 0, sections, defs, private, names, indices, [f])
            verify_storage(self.debug, spans, 0, sections, defs, [f], data_targets=named,
                           records=lambda at, size: loader)
            return named

        self.assertEqual(check(), {1: (2, 0, 100)})
        for changes in (dict(indices=set()), dict(names=[None]), dict(names=[None, "_other"]),
                        dict(private=()), dict(defs=[local, public, (2, 0, "_alias")]),
                        dict(defs=[(2, 1, "_zone"), public], private=[(2, 1, "_zone")]),
                        dict(f=replace(pointer, displacement=1)), dict(f=replace(pointer, relative=True)),
                        dict(f=replace(pointer, frame=(0, 1))), dict(loader=[]),
                        dict(f=replace(pointer, width=2)), dict(f=replace(pointer, location=1))):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)
        sections[2]["data"] = b"UTC" + bytes(1) + pack("<I", 1)
        with self.assertRaisesRegex(ValueError, "direct"):
            check()
        sections[2]["data"] = b"UTC" + bytes(5)
        for owner, kind in ((6, 3), (5, 2)):
            self.debug.globals[0] = (100, 3, owner, kind, b"_zone")
            with self.assertRaisesRegex(ValueError, "owner or scope"):
                check()

    def test_callbacks_require_the_original_omf_and_debug_scope(self):
        local = (1, 0, "local_")
        public = (1, 0, "public_")
        names = [None, "local_", "public_"]
        self.debug.globals.extend([(0, 1, 5, 5, b"local_"), (0, 1, 5, 4, b"public_")])
        fixups = [Fixup(2, off, 4, 9, False, (5, None), (2, idx), 0)
                  for off, idx in [(0, 1), (4, 2)]]

        def resolve(definitions=(local, public), indices=frozenset({1}), symbols=names):
            return callback_targets(self.debug, 0, 1, 1, definitions, [local], symbols, indices, fixups)

        self.assertEqual(resolve(), {1: ("local_", 0), 2: ("public_", 0)})
        for changes in (dict(indices=set()), dict(indices={1, 2}), dict(symbols=names[:2]),
                        dict(definitions=[public]), dict(definitions=[local, public, local]),
                        dict(definitions=[local, (1, 1, "public_")])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                resolve(**changes)
        self.debug.globals[-1] = (0, 1, 6, 4, b"public_")
        with self.assertRaises(ValueError):
            resolve()

    def test_callback_initializer_distinguishes_aliases_with_the_same_address(self):
        target = 0x12345
        records = [[off, 7, 16, 1, target, 0] for off in (0, 4, 8)]
        fixups = [Fixup(2, off, 4, 9, False, (5, None), (2, idx), 0)
                  for off, idx in [(0, 1), (4, 2), (8, 1)]]
        callbacks = {1: ("_null_exit_rtn_", target), 2: ("__null_int23_exit_", target)}
        field = dict(self.field, size=12, relocations=records,
                     bindings=dict(WATCOM_LIBRARY_FIELD_GROUP=7, _null_exit_rtn_=target,
                                   __null_int23_exit_=target),
                     sha256=sha256(pack("<I", target) * 3).hexdigest())

        def check(pointers=fixups, entries=callbacks, data=bytes(12), loader=records):
            check_initializers({"extra_object_sources": [field]}, 100, data, pointers, {},
                               lambda base, size: loader, entries)

        check()
        for changes in (dict(entries={}), dict(entries={1: callbacks[2], 2: callbacks[1]}),
                        dict(pointers=[replace(fixups[0], target=(2, 2)), *fixups[1:]]),
                        dict(pointers=[replace(fixups[0], displacement=1), *fixups[1:]]),
                        dict(data=b"\1" + bytes(11)), dict(loader=records[:2])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)
        field["bindings"]["WATCOM_LIBRARY_FIELD_GROUP"] = 1
        with self.assertRaises(ValueError):
            check()

    def test_initializer_pointer_needs_the_matching_const_addend_and_loader(self):
        self.debug.segments[1] = (100, 3, None, [(4, 5), (8, 5)])
        self.debug.globals[0] = (104, 3, 5, 2, b"_d")
        self.sections[2].update(name="CONST", data=b"a\0b\0")
        self.sections[3] = dict(name="_DATA", cls="DATA", data=pack("<II", 1, 2))
        self.pubs[1] = (3, 0, "_d")
        record = [4, 7, 0, 3, 102, 0]
        del self.spans["angle_table.asm"]
        self.spans["other_object_stored_sizes"]["3"] = 112
        self.spans["extra_object_sources"] = [
            dict(self.field, size=4, sha256=sha256(b"a\0b\0").hexdigest()),
            dict(self.field, offset=104, size=8, relocations=[record],
                 sha256=sha256(pack("<II", 1, 102)).hexdigest()),
        ]
        ptr = Fixup(3, 4, 4, 9, False, (1, 1), (0, 2), 0)

        def check(fixups, records):
            verify_storage(self.debug, self.spans, 0, self.sections, self.pubs, fixups,
                           records=lambda base, size: records if (base, size) == (104, 8) else [])

        check([ptr], [record])
        for change in (dict(segment=2), dict(offset=3), dict(relative=True), dict(location=1),
                       dict(width=2), dict(target=(2, 2)), dict(target=(0, 3)),
                       dict(displacement=-1), dict(displacement=2)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check([replace(ptr, **change)], [record])
        for fixups, records in (([], [record]), ([ptr, ptr], [record]), ([ptr], []),
                                ([ptr], [[4, 7, 0, 3, 100, 0]])):
            with self.subTest(fixups=fixups, records=records), self.assertRaises(ValueError):
                check(fixups, records)
        self.sections[3]["data"] = pack("<II", 2, 2)
        with self.assertRaises(ValueError):
            check([ptr], [record])

    def test_initialized_contributions_reject_incomplete_storage(self):
        check = lambda: verify_storage(self.debug, self.spans, 0, self.sections, self.pubs,
                                       [], initialized_only=True)
        with self.assertRaises(ValueError):
            check()  # This mode requires BSS to be external.
        self.sections.pop()
        with self.assertRaises(ValueError):
            check()  # BSS publics may not remain in the object either.
        self.pubs = self.pubs[:2]
        self.assertEqual(check(), {})
        with self.assertRaises(ValueError):
            self.check()  # The full check still requires the original BSS.
        self.pubs.pop()
        with self.assertRaises(ValueError):
            check()

    def test_pointers_between_scalars_with_page_crossing_and_alignment(self):
        # A pointer at DGROUP+4094 has two LE records and one OMF fixup.
        self.debug.segments = [(0, 1, None, [(10, 5)]), (100, 3, None, [(4, 5)]),
                               (4092, 3, None, [(12, 5)]), (4200, 3, None, [(8, 5)])]
        self.debug.globals = [(4094, 3, 5, 2, b"_d"), (4200, 3, 5, 2, b"_a")]
        self.sections[2].update(name="CONST", data=b"a\0b\0")
        self.sections[3] = dict(name="_DATA", cls="DATA", data=pack("<HIHH", 7, 2, 8, 9))
        self.sections.pop()
        self.pubs = [(3, 2, "_d")]
        records = [[0, 7, 0, 3, 102, page] for page in (0, 1)]
        ptr = Fixup(3, 2, 4, 9, False, (1, 1), (0, 2), 0)

        def field(base, data, **kw):
            return self.field | dict(offset=base, size=len(data), sha256=sha256(data).hexdigest(), **kw)

        del self.spans["angle_table.asm"]
        self.spans["other_object_stored_sizes"]["3"] = 4104
        self.spans["other_object_sizes"]["3"] = 4208
        self.spans["extra_object_sources"] = [
            field(100, b"a\0b\0"), field(4092, pack("<H", 7)),
            field(4094, pack("<I", 102), relocations=records), field(4098, pack("<HH", 8, 9)),
            field(4102, bytes(2), data_ranges=[dict(kind="zero_alignment", offset=0, size=2, boundary=4)]),
        ]

        def check(fixups, loader):
            return verify_storage(self.debug, self.spans, 0, self.sections, self.pubs, fixups,
                                  records=lambda addr, size: loader.get((addr, size), []),
                                  initialized_only=True)

        valid = {(4094, 4): records}
        self.assertEqual(check([ptr], valid), {2: 100})
        for off in (-1, 0, 1, 3, 6, 10):
            with self.subTest(offset=off), self.assertRaises(ValueError):
                check([ptr, replace(ptr, offset=off)], valid)
        for loader in ({}, {(4094, 4): records[:1]}, valid | {(4098, 4): records},
                       valid | {(4102, 2): records}):
            with self.subTest(loader=loader), self.assertRaises(ValueError):
                check([ptr], loader)
        for off in (0, 2, 6):
            with self.subTest(offset=off), self.assertRaises(ValueError):
                body = bytearray(pack("<HIHH", 7, 2, 8, 9))
                body[off] ^= 1
                self.sections[3]["data"] = body
                check([ptr], valid)

    def test_const_alignment_must_be_an_entire_pinned_zero_field(self):
        del self.spans["angle_table.asm"]
        self.sections[2].update(name="CONST", data=b"t\0")
        self.field["sha256"] = sha256(b"t\0").hexdigest()
        pad = dict(self.field, offset=102, source="padding.s", sha256=sha256(bytes(2)).hexdigest(),
                   data_ranges=[dict(kind="zero_alignment", offset=0, size=2, boundary=4)])
        self.spans["extra_object_sources"] = [self.field, pad]
        self.check()
        for change in (dict(offset=103), dict(size=1), dict(relocations=[1]), dict(data_ranges=[]),
                       dict(sha256=sha256(b"x\0").hexdigest()),
                       dict(data_ranges=[dict(pad["data_ranges"][0], boundary=8)])):
            self.spans["extra_object_sources"][1] = pad | change
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check()
        self.spans["extra_object_sources"][1] = pad
        self.sections[2]["name"] = "_DATA"
        with self.assertRaises(ValueError):
            self.check()
        self.sections[2]["name"] = "CONST"
        self.pubs[1] = (2, 2, "_d")
        self.debug.globals[0] = (102, 3, 5, 2, b"_d")
        with self.assertRaises(ValueError):
            self.check()

    def test_pointer_free_data_requires_a_pinned_contribution_gap(self):
        del self.spans["angle_table.asm"]
        self.sections[2]["data"] = b"te"
        pad = dict(self.field, offset=102, source="module_contribution_alignment.s",
                   sha256=sha256(bytes(2)).hexdigest(),
                   data_ranges=[dict(kind="zero_alignment", offset=0, size=2, boundary=4)])
        self.spans["extra_object_sources"] = [self.field, pad]
        self.check()
        for change in (dict(source="padding.s"), dict(offset=103), dict(relocations=[1]),
                       dict(sha256=sha256(b"t!").hexdigest()), dict(data_ranges=[]),
                       dict(data_ranges=[dict(pad["data_ranges"][0], boundary=8)])):
            self.spans["extra_object_sources"][1] = pad | change
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check()

    def test_reject_ambiguous_incomplete_or_relocated_data(self):
        for change in (dict(offset=99), dict(size=3), dict(relocations=[1])):
            self.spans["extra_object_sources"][0] = self.field | change
            with self.assertRaises(ValueError):
                self.check()
        self.spans["extra_object_sources"] = [self.field, self.field]
        with self.assertRaises(ValueError):
            self.check()
        self.spans["extra_object_sources"] = [self.field]
        del self.spans["angle_table.asm"]
        with self.assertRaises(ValueError):
            self.check()
