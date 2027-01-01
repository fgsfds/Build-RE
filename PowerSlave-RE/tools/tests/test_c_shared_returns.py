"""Assemble both orders of small public functions with shared Watcom-style exits."""
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_shared_returns as exits


SOURCE = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
owner_:
    push ebx
common:
    pop ebx
    ret
gap_:
    nop
    ret
caller_:
    push ebx
    {disp32} jmp common
ps_module_end:
"""
OWNER = b"\x53\x5b\xc3"
REF = OWNER + b"\x90\xc3\x53\xe9" + pack("<i", -10)
OBJ = OWNER + b"\x53\xe9" + pack("<i", -8)
PUBLICS = [(0, "owner_"), (3, "gap_"), (5, "caller_")]
ENTRIES = [(0, "owner_"), (3, "caller_")]


def check(source=SOURCE, reference=REF, raw=OBJ, fixups=(), origin=0x123, count=1, entries=ENTRIES):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "fixture.s"
        path.write_text(source, encoding="ascii")
        return exits.verify(path, {"CODE_ORG": origin}, reference, PUBLICS, raw, entries,
                            fixups, ["owner_", "caller_"], count)


class SharedReturns(unittest.TestCase):
    def test_exact_encoding_in_each_order(self):
        self.assertNotEqual(REF[5:], OBJ[3:])
        for origin in (1, 0x12345):
            proven = check(origin=origin)
            self.assertEqual(proven, {"caller_": [(1, OBJ[4:])]})
            self.assertTrue(exits.compare(OBJ[3:], REF[5:], proven["caller_"]))
            self.assertFalse(exits.compare(OBJ[3:], REF[5:], ()))
            self.assertFalse(exits.compare(b"\x52" + OBJ[4:], REF[5:], proven["caller_"]))
            self.assertFalse(exits.compare(REF[5:], REF[5:], proven["caller_"]))

    def test_conditional_exit_needs_correct_target_and_fallthrough(self):
        source = SOURCE.replace("jmp common", "jne common\n    pop ebx\n    ret")
        ref = REF[:6] + b"\x0f\x85" + pack("<i", -11) + OWNER[1:]
        raw = OBJ[:4] + b"\x0f\x85" + pack("<i", -9) + OWNER[1:]
        proof = check(source, ref, raw)
        self.assertTrue(exits.compare(raw[3:], ref[5:], proof["caller_"]))
        je = source.replace("jne common", "je common")
        je_ref = ref.replace(b"\x0f\x85", b"\x0f\x84")
        je_obj = raw.replace(b"\x0f\x85", b"\x0f\x84")
        self.assertEqual(check(je, je_ref, je_obj)["caller_"][0][1], je_obj[4:10])
        with self.assertRaises(ValueError):
            check(je, je_ref, raw)
        for offset in (5, 6, 10):
            bad = bytearray(raw)
            bad[offset] ^= 1
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                check(source, ref, bad)

    def test_signed_range_exits_preserve_condition_and_boundaries(self):
        for condition, opcode in (("jl", 0x8c), ("jge", 0x8d), ("jle", 0x8e)):
            with self.subTest(condition=condition):
                source = SOURCE.replace("jmp common", condition + " common\n    pop ebx\n    ret")
                prefix = bytes((0x0f, opcode))
                ref = REF[:6] + prefix + pack("<i", -11) + OWNER[1:]
                raw = OBJ[:4] + prefix + pack("<i", -9) + OWNER[1:]
                proof = check(source, ref, raw)
                self.assertEqual(proof["caller_"], [(1, raw[4:10])])
                for byte in (5, 6, 10):
                    changed = bytearray(raw)
                    changed[byte] ^= 1
                    with self.assertRaises(ValueError):
                        check(source, ref, changed)

    def test_rejects_relocated_branches_and_returns(self):
        for offset in (0, 1, 4, 5):
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError, "overlaps"):
                check(fixups=[SimpleNamespace(offset=offset, width=4)])

    def test_cannot_substitute_another_body_or_register(self):
        for changes in (dict(reference=REF[:-1] + b"\x01"), dict(raw=OBJ[:1] + b"\x58" + OBJ[2:]),
                        dict(raw=OBJ[:5] + pack("<i", -7)), dict(source=SOURCE.replace("jmp", "jne")),
                        dict(count=0), dict(count=2), dict(entries=ENTRIES + [(3, "second_")]),
                        dict(entries=[(0, "owner_"), (4, "caller_")])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)

    def test_distinct_pops_and_aligned_stack_cleanup(self):
        exits.check_return(bytes.fromhex("83 c4 0c 5d 5f 5e c2 0c 00"))
        exits.check_return(bytes.fromhex("5f 5e 5a 59 5b c3"))
        for bad in ("5c c3", "5b 5b c3", "83 c4 01 5d c3", "83 c4 fc 5d c3",
                    "5d c2 00 00", "5d c2 06 00", "5d c3 90", "5d 90 c3"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                exits.check_return(bytes.fromhex(bad))

    def test_menu_data_is_verified_in_both_orders(self):
        from map_menu_data import packed_records
        prefix = packed_records()
        include = '    .include "map_menu.generated.inc"\n'
        text = SOURCE.replace('owner_:\n', include + 'owner_:\n')
        publics = [(len(prefix) + site, name) for site, name in PUBLICS]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.s"
            def verify(header, data, starts):
                path.write_text(header, encoding="ascii")
                return exits.verify(path, {"CODE_ORG": 0x125}, data + REF, starts, OBJ,
                                    ENTRIES, (), ["owner_", "caller_"], 1)
            self.assertEqual(verify(text, prefix, publics), check())
            for args in ((text, bytes(len(prefix)), publics),
                         (text, prefix, [(a + 1, n) for a, n in publics]),
                         (SOURCE, prefix, publics)):
                with self.subTest(case=args[2]), self.assertRaises(ValueError):
                    verify(*args)

    def test_unmoved_tail_call_keeps_exact_jump(self):
        from map_menu_data import packed_records
        prefix = packed_records()
        source = SOURCE.replace('owner_:\n', '    .include "map_menu.generated.inc"\nowner_:\n')
        source = source.replace('common:\n', 'common:\n    call after\nafter:\n')
        source = source.replace('gap_:\n    nop\n    ret\n', '')
        owner = b"\x53\xe8" + pack("<i", 0) + b"\x5b\xc3"
        raw = owner + b"\x53\xe9" + pack("<i", -13)
        entries = [(0, "owner_"), (len(owner), "caller_")]
        starts = [(len(prefix) + site, name) for site, name in entries]
        call = SimpleNamespace(offset=2, width=4, location=9, relative=True,
                               target=(2, 1), displacement=0)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.s"
            path.write_text(source, encoding="ascii")
            def verify(body, fixups):
                return exits.verify(path, {"CODE_ORG": 0x123}, prefix + raw, starts, body,
                                    entries, fixups, ["owner_", "caller_"], 1)
            self.assertEqual(verify(raw, [call]), {})
            with self.assertRaises(ValueError):
                verify(raw, ())
            bad_calls = [SimpleNamespace(**(vars(call) | change)) for change in
                         ({"relative": False}, {"target": (0, 1)}, {"location": 1},
                          {"displacement": 1})]
            for fixups in [[call, call], *[[bad] for bad in bad_calls]]:
                with self.subTest(fixups=fixups), self.assertRaises(ValueError):
                    verify(raw, fixups)
            for offset in range(1, len(raw)):
                altered = raw[:offset] + bytes([raw[offset] ^ 1]) + raw[offset + 1:]
                with self.subTest(offset=offset), self.assertRaises(ValueError):
                    verify(altered, [call])
                if offset == len(owner):  # caller's push is outside the shared transfer
                    continue
                bad = SimpleNamespace(offset=offset, width=1, location=0, relative=False)
                with self.subTest(relocated=offset), self.assertRaises(ValueError):
                    verify(raw, [call, bad])

    def test_public_names_beginning_with_capital_l(self):
        text = SOURCE.replace("owner_", "LoadOwner_").replace("caller_", "LoadCaller_")
        entries = [(0, "LoadOwner_"), (3, "LoadCaller_")]
        starts = [(0, "LoadOwner_"), (3, "gap_"), (5, "LoadCaller_")]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.s"
            path.write_text(text, encoding="ascii")
            result = exits.verify(path, {"CODE_ORG": 0x123}, REF, starts, OBJ, entries, (),
                                  ["LoadOwner_", "LoadCaller_"], 1)
        self.assertEqual(result["LoadCaller_"], check()["caller_"])
