"""Runtime accessor, port I/O and independent link rejection cases."""

from copy import deepcopy
import hashlib
from pathlib import Path
from struct import pack_into
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module
from verify import ENGINE_HELPER_LAYOUTS
from verify_native import linked_symbols, trial_code


def entry(source):
    return build_c.REPLACEMENTS[f"src/game/{source}.asm"]


def layout(source):
    return next(row for row in ENGINE_HELPER_LAYOUTS if row["source"] == source)


class RuntimeTests(unittest.TestCase):
    def test_scalar_public_operand_and_instruction_identity(self):
        for source in qc.RUNTIME_GETTERS:
            item = entry(source)
            public = item["symbol"]
            shape = omf.errno_address_record_shape(public)
            raw = module(shape)
            code = omf.extract_absolute_leaf(raw, public, item["abs32"])
            b, = code.bindings
            opcode = 0xa1 if source == "shared_library_2dda3" else 0xb8
            self.assertEqual(code.bind({b.define: 0x18004}), bytes([opcode, 4, 128, 1, 0, 195]))
            with self.assertRaises(ValueError):
                omf.extract_absolute_leaf(raw, omf.ERRNO_ADDRESS_PUBLIC, item["abs32"])
            for key, value in (("symbol", "_other"), ("offset", 2), ("target_source", "wrong.asm")):
                with self.assertRaises(ValueError):
                    omf.extract_absolute_leaf(raw, public, [dict(item["abs32"][0], **{key: value})])
            for i, (tag, payload) in enumerate(shape):
                if tag in (0x91, 0x8c, 0x9d, 0xa1):
                    altered = bytearray(payload)
                    altered[-1] ^= 1
                    changed = [*shape[:i], (tag, bytes(altered)), *shape[i+1:]]
                    with self.assertRaises(ValueError):
                        omf.extract_absolute_leaf(module(changed), public, item["abs32"])

    def test_slots_come_from_the_data_parent_or_bss_constructor(self):
        for source in qc.RUNTIME_GETTERS:
            index, public, size, member, init = qc.RUNTIME_GETTERS[source]
            binding, template = omf.SCALAR_GETTERS[public]
            row = layout(source)
            edition = row["editions"][0]
            key = edition["version"], edition["name"]
            start = qc.RUNTIME_HELPER_STARTS[key][index]
            slot = edition["values"][binding.define]
            fragment = omf.Abs32Fragment(template, (binding,))
            code_size = 0x40000
            data = bytearray(code_size + 4 * 4096)
            parent = code_size + slot - (member or 0)
            if size:
                data[parent+member:parent+member+4] = init.to_bytes(4, "little")
            digest = hashlib.sha256(data).hexdigest()
            pieces = [dict(start=0, assembly=0, offset=start, size=6)]
            image = dict(version=key[0], program=key[1], size=len(data), sha256=digest, pieces=pieces)
            manifest = dict(format=1, images=[image], assemblies=[
                dict(source=f"src/game/{source}.asm", size=6),
                dict(source=binding.target_source, size=size)])
            if size:
                pieces.append(dict(start=0, assembly=1, offset=parent, size=size))
            header = SimpleNamespace(code_pages=64, code_size=code_size, data_pages=4,
                                     final_page_size=4096, data_size=0x110000)

            def resolve(candidate=edition):
                return qc.runtime_helper_targets(fragment, row, candidate, start, *key, {}, data)

            with patch.dict(qc.TARGETS, {key: digest}), patch.object(qc, "parse", return_value=(header, [], 0)), \
                    patch.object(qc, "runtime_errno_target", return_value=slot-4), \
                    patch.object(qc.json, "loads", return_value=manifest):
                self.assertEqual(resolve()[0], {1: (2, slot, 2 if size else 4)})
                with self.assertRaises(ValueError):
                    resolve(dict(edition, values={binding.define: slot+4}))
                with self.assertRaises(ValueError):
                    resolve(dict(edition, fields=[dict(row["fields"][0], width=4 if size else 2)]))
                pieces[-1]["offset"] += 4
                with self.assertRaises(ValueError):
                    resolve()

    def test_all_editions_and_no_slicing(self):
        for source in (*qc.RUNTIME_GETTERS, *qc.PORT_WRITERS):
            row = layout(source)
            qc.require_runtime_editions(row)
            for mode in ("duplicate", "short", "absent"):
                changed = deepcopy(row)
                versions = changed["editions"]
                if mode == "duplicate":
                    versions[-1] = versions[0]
                elif mode == "short":
                    versions[0]["size"] = row["size"] - 1
                else:
                    versions.pop()
                with self.assertRaises(ValueError):
                    qc.require_runtime_editions(changed)

    def test_port_writes_use_intrinsics(self):
        for source, offset, opcode in (("write_port_byte", 10, b"\xee"), ("write_port_word", 7, b"\x66\xef")):
            item = entry(source)
            self.assertEqual(build_c.inline_assembly_ranges(item), [])
            self.assertEqual(qc.PORT_WRITERS[source][1][offset:offset + len(opcode)], opcode)
            self.assertEqual(build_c.c_byte_kinds(item).count(1), item["size"])
            src = (build_c.ROOT / item["source"]).read_bytes()
            build_c.validate_inline_assembly(item, src)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(item, src.replace(b"intrinsic(outp", b"intrinsic(inp"))
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(item, src + b'\n#pragma aux write = "out dx,al"')
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(dict(item, inline_ranges=[[offset-1, len(opcode)]]))


class NativeTrialTests(unittest.TestCase):
    def test_map_rejects_duplicate_modules_or_publics(self):
        heading = "Module: abc.obj(LEAF.C)\n"
        symbol = "0001:00000012* test_\n"
        self.assertEqual(linked_symbols(heading+symbol), {"abc": {"test_": 18}})
        for text in (symbol, heading*2, heading+symbol*2):
            with self.assertRaises(ValueError):
                linked_symbols(text)

    def test_trial_rejects_relocations_and_wrong_page(self):
        b = bytearray(0x220)
        b[:2] = b"MZ"
        pack_into("<I", b, 60, 0x40)
        b[0x40:0x42] = b"LE"
        for key, value in ((0x14, 1), (0x18, 1), (0x20, 3), (0x24, 4096),
                           (0x28, 4096), (0x2c, 32), (0x40, 0xc4), (0x70, 0x122), (0x78, 0x122),
                           (0x44, 3), (0x48, 0x10c), (0x68, 0x11a), (0x6c, 0x122), (0x80, 0x200)):
            pack_into("<I", b, 0x40+key, value)
        pack_into("<18I", b, 0x104, 32, 0x10000, 0x2045, 1, 1, 0,
                  0, 0x20000, 0x2043, 2, 0, 0, 4096, 0x20000, 0x2043, 2, 0, 0)
        b[0x14e] = 1
        self.assertEqual(trial_code(bytes(b)), bytes(32))
        for at in (0x40, 0x54, 0x58, 0x6c, 0xc0, 0x104, 0x14e, 0x15a, 0x15e):
            changed = bytearray(b)
            changed[at] ^= 1
            with self.assertRaises(ValueError):
                trial_code(bytes(changed))


if __name__ == "__main__":
    unittest.main()
