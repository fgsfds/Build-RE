"""The complete animation object and the separately linked stream decoder."""
from dataclasses import replace
import struct
from unittest import TestCase

import animlib_layout as layout
from omf_fixups import Fixup
import verify_control as control


class AnimationTests(TestCase):
    def test_whole_unit_and_standalone_decoder(self):
        roots = [control.ROOT / "src" / (name + ".c") for name in layout.ENTRIES]
        flags = {name: control.compiler_flags(name) for name in layout.ENTRIES}
        shared = control.shared_c_objects(roots, flags, control.C_COMPILE_INCLUDE_FILES)
        self.assertEqual(shared, {n: layout.OWNER for n in control.ANIMLIB_UNITS if n != layout.OWNER})
        self.assertNotIn(layout.DECODER, shared)
        self.assertIn("/otxan", flags[layout.OWNER])
        self.assertIn("/otexan", flags[layout.DECODER])
        self.assertEqual(sum(size for _, size, _ in control.ANIMLIB_SPANS.values()), 1027)
        self.assertEqual(sum(len(refs) for _, _, refs in control.ANIMLIB_SPANS.values()), 31)
        self.assertEqual(control.C_SYMBOL_BINDINGS["anim_load"]["mc_checked_copy_"], (1, 0x4e9ab))
        self.assertEqual(control.C_SYMBOL_BINDINGS[layout.OWNER]["Error_"], (1, 0x4a77c))

    def test_companions_and_neighboring_storage(self):
        parts = [None]
        for name, size in (("_TEXT", 1043), ("CONST", 139), ("CONST2", 0), ("_DATA", 8), ("_BSS", 0)):
            parts.append(dict(name=name, cls="DATA", data=bytes(size), initialized=b"\1" * size))
        compiled = (b"", [], [], parts, [])
        text, state = layout.data_spans(compiled)
        self.assertEqual((text[1], text[1] + len(text[2])), (0xa3a00, 0xa3a8b))
        self.assertEqual((state[1], state[1] + len(state[2])), (0xa9df4, 0xa9dfc))
        for _, start, payload, _ in control.static_data_spans():
            for _, addr, data, _ in (text, state):
                self.assertTrue(start + len(payload) <= addr or addr + len(data) <= start)
        parts[4]["data"] = bytes(7) + b"\1"
        with self.assertRaisesRegex(ValueError, "extra animation data"):
            layout.data_spans(compiled)
        parts[4]["data"] = bytes(8)
        parts[2]["initialized"] = bytes(139)
        with self.assertRaisesRegex(ValueError, "extent"):
            layout.data_spans(compiled)

    def test_check_all_fields_and_alignment_when_selecting_one_entry(self):
        code = bytearray(layout.SIZE)
        labels = [(1, pos, key) for _, key, pos in layout.GROUP]
        labels.extend([(4, 0, "_anim"), (4, 4, "_anim_started")])
        fixes, symbols = [], [None]

        def field(site, symbol, relative):
            if symbol:
                symbols.append(symbol)
                target = (2, len(symbols) - 1)
            else:
                target = (0, 2)
            fixes.append(Fixup(1, site, 4, 9, relative, (1, 2), target, 0))

        for site, symbol in layout.CALLS.items():
            code[site-1] = 0xe8
            field(site, symbol, True)
        for name, (addr, size, refs) in control.ANIMLIB_SPANS.items():
            start = addr - layout.BASE
            gap = control.ALIGNMENTS.get(name + "_padding")
            if gap and gap.compiler:
                code[start+size:start+size+len(gap.payload)] = gap.payload
            for address, (_, _, _, target) in refs.items():
                index = address - layout.BASE
                symbol = {0x9df4: "_anim", 0x9df8: "_anim_started"}.get(target)
                if not symbol:
                    struct.pack_into("<I", code, index, target - 0x3a00)
                field(index, symbol, False)
        fixes.sort(key=lambda f: f.offset)

        def select():
            blob = code, fixes, symbols, [], labels
            return layout.split("find_page", blob, control.ANIMLIB_SPANS, control.ALIGNMENTS)

        body, fields = select()
        self.assertEqual((len(body), [f.offset for f in fields]), (95, [10, 15, 76]))
        original = fixes[-1]
        for change in (dict(frame=(1, 1)), dict(target=(0, 2)), dict(width=2),
                       dict(offset=1040), dict(relative=True), dict(displacement=4)):
            fixes[-1] = replace(original, **change)
            with self.assertRaisesRegex(ValueError, "operand"):
                select()
        fixes[-1] = original
        for pos in (14, 18, 30, 1020):
            code[pos] ^= 1
            with self.assertRaisesRegex(ValueError, "operand|alignment"):
                select()
            code[pos] ^= 1
        labels[-1] = (4, 0, "_anim_started")
        with self.assertRaisesRegex(ValueError, "publics"):
            select()
