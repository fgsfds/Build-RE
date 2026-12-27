"""Full engine objects, array relocations and independent code references."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


class EngineModules(unittest.TestCase):
    def test_exact_omf_order_and_external_names(self):
        self.assertEqual(set(omf.ENGINE_MODULES), set(qc.ENGINE_SPANS))
        for public, stem in omf.ENGINE_PUBLICS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], ("-4r", "-mf", "-s"))
                shape = omf.engine_record_shape(public)
                raw = module(shape)
                fragment = build_c.extract_compiled(raw, entry)
                mixed = stem in qc.ENGINE_RETURNS or stem in qc.ENGINE_TRANSFERS
                self.assertIs(type(fragment), omf.EngineExitFragment if mixed else omf.EngineFragment)
                self.assertEqual(omf.template_bytes(fragment), omf.ENGINE_MODULES[stem][0])
                inline = 43 if stem == "sector_and_input" else 0
                self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(fragment) - inline)
                self.assertEqual(build_c.c_byte_kinds(entry).count(3), inline)
                for index, (tag, data) in enumerate(shape):
                    if tag not in (0x91, 0x99, 0x8c, 0xa1, 0x9d):
                        continue
                    changed = shape.copy()
                    changed[index] = (tag, data[:-1] + bytes([data[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(changed), entry)
                for field, value in (("target_source", "wrong.asm"), ("define", "OTHER"),
                                     ("symbol", "other"), ("offset", 0.25)):
                    wrong = deepcopy(entry)
                    wrong["mixed32" if mixed else "abs32"][0][field] = value
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(raw, wrong)
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(raw, dict(entry, symbol="unknown_"))

    def test_sector_rotation_and_hardware_instruction_boundaries(self):
        entry = build_c.engine_entry("sector_and_input")
        code, _ = omf.ENGINE_MODULES["sector_and_input"]
        self.assertEqual([code[o:o+n].hex() for o, n in entry["inline_ranges"]],
                         ["f7eb0fadd0"] * 4 + ["66b80b00cd3366890e668917", "66b80500cd33668906", "cd05"])
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        for op in (b"imul ebx", b"int 33h", b"mov ax,5", b"int 5"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(op, b"nop"))
        for i in range(len(entry["inline_ranges"])):
            wrong = deepcopy(entry)
            wrong["inline_ranges"][i][0] += 1
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(wrong)

    def test_tail_contract_does_not_allow_an_inline_jump(self):
        for stem, (offset, symbol, owner, _) in qc.ENGINE_RETURNS.items():
            entry = build_c.engine_entry(stem)
            raw = module(omf.engine_record_shape(entry["symbol"]))
            actual = build_c.extract_compiled(raw, entry)
            self.assertEqual(actual.data[offset-1:offset+4], b"\xe9" + bytes(4))
            index, = [i for i, item in enumerate(actual.bindings) if item.offset == offset]
            self.assertEqual(actual.bindings[index].symbol, symbol)
            self.assertEqual(actual.bindings[index].target_source, f"src/game/{owner}.asm")
            for field, value in (("symbol", "wrong_"), ("offset", offset-1), ("kind", "abs32")):
                wrong = deepcopy(entry)
                wrong["mixed32"][index][field] = value
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(raw, wrong)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            for extra in (b"other aborts", b'= "jmp return_five" aborts'):
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source.replace(b"aborts", extra))

    def test_sprite_calls_and_two_public_records(self):
        entry = build_c.engine_entry("sprite_lists")
        shape = omf.engine_record_shape(entry["symbol"])
        pub = [d for t, d in shape if t == 0x91]
        self.assertEqual([d.count(b"lot7p_") for d in pub], [8, 1])
        self.assertTrue(pub[-1].endswith(b"lot7p_change_status_\x4f\x04\0\0\0"))
        raw = module(shape)
        fragment = build_c.extract_compiled(raw, entry)
        self.assertEqual(len(fragment.bindings), 81)
        self.assertEqual(len(qc.sprite_fields()), 72)
        code = fragment.bind({"MAP_VERSION": 0x90000, "SPRITES": 0x40000})
        for site, (name, offset) in qc.SPRITE_INTERNAL.items():
            pos, = [i for i, b in enumerate(fragment.bindings) if b.offset == site]
            self.assertEqual(fragment.bindings[pos].symbol, f"lot7p_{name}_")
            self.assertEqual(code[site-1], 0xe8)
            self.assertEqual(int.from_bytes(code[site:site+4], "little", signed=True)+site+4, offset)
            wrong = deepcopy(entry)
            wrong["mixed32"][pos]["symbol"] = "lot7p_unlink_sprite_"
            with self.assertRaises(ValueError):
                build_c.extract_compiled(raw, wrong)
        for drop in (0, 1):
            changed = [row for row in shape if row != (0x91, pub[drop])]
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(changed), entry)

    def test_registration_requires_both_publics(self):
        entry = build_c.engine_entry("animation_register")
        shape = omf.engine_record_shape(entry["symbol"])
        tag = next(i for i, (kind, _) in enumerate(shape) if kind == 0x91)
        publics = shape[tag][1]
        self.assertEqual(publics[-5:], b"\x2c\0\0\0\0")
        for changed in (publics[:-5] + bytes(5), publics[:publics.index(b"lot7p_set_animation_")-1]):
            shape[tag] = (0x91, changed)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(shape), entry)

    def test_exact_call_and_jump_targets_cannot_have_loader_writes(self):
        for opcode in (b"\xe8", b"\xe9"):
            transfer = opcode + b"\xfb\xff\xff\xff"
            qc.direct_transfer(transfer, [[]], 0, 0, opcode, 0)
            for code, pages, target in ((b"\x90" + transfer[1:], [[]], 0),
                                        (transfer, [[]], 1), (transfer, [[(4, 1, 0, 2)]], 0)):
                with self.assertRaises(ValueError):
                    qc.direct_transfer(code, pages, 0, 0, opcode, target)

    def test_word_inputs_do_not_authorize_instructions(self):
        entry = build_c.engine_entry("neighbor_height")
        for word in ("di", "si"):
            prefix = f"#pragma aux first = parm [{word}] value [e{word}] modify exact []"
            build_c.validate_inline_assembly(entry, prefix.encode())
            for other in (prefix.replace("= parm", '= "cwde" parm'), prefix + " nop",
                          prefix.replace(f"[{word}]", "[idx]")):
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, other.encode())

    def test_all_editions_resolve_their_own_array_members(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for image in manifest["images"][:4]:
            key = image["version"], image["program"]
            layout = qc.MAP_LOAD_LAYOUT[key]
            for stem, (_, size, sites) in qc.ENGINE_SPANS.items():
                with self.subTest(image=key, stem=stem):
                    assembly = f"src/game/{stem}.asm"
                    position, = [p for p in image["pieces"]
                                 if manifest["assemblies"][p["assembly"]]["source"] == assembly]
                    self.assertEqual((position["start"], position["size"]), (0, size))
                    definitions = manifest["assemblies"][position["assembly"]]["defines"]
                    fragment = omf.engine_type(stem)(*omf.ENGINE_MODULES[stem])
                    bound = omf.bind_replacement(fragment, definitions)
                    anchors = {"MAP_VERSION": layout[6], "SECTOR_COUNT": layout[8],
                               "SECTORS": layout[-2], "SPRITES": layout[-1]}
                    if stem == "tile_cache":
                        anchors["CACHE_BASE"] = qc.ENGINE_DATA_LAYOUT[key][0] + 0xc8
                    if stem == "load_tile":
                        anchors["OPEN_FILE"] = qc.TILE_OPEN_OFFSETS[key]
                    self.assertEqual(fragment.bind(anchors), bound)
                    for off, symbol, field in sites:
                        anchor, bias = qc.ENGINE_STATE[symbol][:2]
                        self.assertEqual(int.from_bytes(fragment.data[off:off+4], "little"), field)
                        self.assertEqual(int.from_bytes(bound[off:off+4], "little"), anchors[anchor] + bias + field)
                    with self.assertRaises(ValueError):
                        fragment.bind({})
                    with self.assertRaises(ValueError):
                        fragment.bind(definitions + definitions)
                    with self.assertRaises(ValueError):
                        fragment.bind(dict.fromkeys(anchors, -1))

    def test_fifo_stores_with_identical_instructions_must_keep_their_symbols(self):
        entry = build_c.engine_entry("tile_cache")
        shape = omf.engine_record_shape(entry["symbol"])
        external = next(i for i, (tag, _) in enumerate(shape) if tag == 0x8c)
        tag, names = shape[external]
        # A chained assignment to the three zeroed fields can leave the
        # exact same CODE bytes but reverse the first and last destinations.
        head = omf.named_record("_lot7p_fifo_head") + b"\0"
        cursor = omf.named_record("_lot7p_cache_cursor") + b"\0"
        self.assertLess(names.index(head), names.index(cursor))
        shape[external] = tag, names.replace(head, b"@").replace(cursor, head).replace(b"@", cursor)
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(shape), entry)

    def test_cache_targets_use_two_distinct_loader_record_widths(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["tile_cache"])
        for key, layout in qc.MAP_LOAD_LAYOUT.items():
            cache = qc.ENGINE_DATA_LAYOUT[key][0] + 0xc8
            code = fragment.bind({"MAP_VERSION": layout[6], "CACHE_BASE": cache})
            for off, target in ((14, cache + 4), (25, cache), (58, layout[6] + 12),
                                (64, layout[6] + 16), (70, layout[6] + 8)):
                self.assertEqual(code[off:off+4], target.to_bytes(4, "little"))
            for name in ("cache_base", "cache_size", "fifo_head", "fifo_tail", "cache_cursor"):
                self.assertEqual(qc.ENGINE_STATE[name][3], 2 if name in ("cache_base", "cache_size") else 4)
            with self.assertRaises(ValueError):
                fragment.bind({"MAP_VERSION": layout[6]})

    def test_tile_loader_runtime_and_conditional_exits(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["load_tile"])
        for key, distance in qc.TILE_OPEN_OFFSETS.items():
            anchors = {"MAP_VERSION": qc.MAP_LOAD_LAYOUT[key][6], "OPEN_FILE": distance}
            code = fragment.bind(anchors)
            for site, opcode, target in (
                    (24, b"\x0f\x8e", 0x9e35), (37, b"\x0f\x8d", 0x9e35),
                    (95, b"\xe8", distance + 0x339), (204, b"\xe8", distance),
                    (222, b"\xe8", -0x25d), (241, b"\xe8", distance + 0x5b3),
                    (265, b"\xe8", distance + 0x269), (276, b"\xe9", 0x9e35)):
                self.assertEqual(code[site-len(opcode):site], opcode)
                self.assertEqual(site + 4 + int.from_bytes(code[site:site+4], "little", signed=True), target)
            for bad in (None, True, 0, -1, 1 << 31, (1 << 31) - 1):
                with self.assertRaises(ValueError):
                    fragment.bind(dict(anchors, OPEN_FILE=bad))
        with self.assertRaises(ValueError):
            fragment.bind(["-DMAP_VERSION=963792"])

    def test_reject_inconsistent_geometry_labels_and_redirected_calls(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem in ("sprite_movement", "tile_copy"):
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            defines = next(e["defines"] for e in manifest["assemblies"] if e["source"] == f"src/game/{stem}.asm")
            for i, arg in enumerate(defines):
                with self.subTest(stem=stem, arg=arg):
                    name, value = arg.split("=")
                    changed = defines.copy()
                    changed[i] = f"{name}={int(value, 0) + 1}"
                    with self.assertRaises(ValueError):
                        fragment.bind(changed)
                    with self.assertRaises(ValueError):
                        fragment.bind(defines[:i] + defines[i+1:])

    def test_wall_return_register_and_condition(self):
        entry = build_c.engine_entry("drag_point")
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        for bad in (b"aborts parm [eax]", b'= "mov eax,ebx" aborts parm [ebx]'):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(b"aborts parm [ebx]", bad))
        jump = bytes.fromhex("0f8f12000000")
        qc.direct_transfer(jump, [[]], 0, 0, b"\x0f\x8f", 24)
        for opcode in (b"\x0f\x8d", b"\xe9"):
            with self.assertRaises(ValueError):
                qc.direct_transfer(jump, [[]], 0, 0, opcode, 24)

    def test_reject_other_valid_field_in_same_array(self):
        stem = "point_in_sector"
        entry = build_c.engine_entry(stem)
        shape = omf.engine_record_shape(entry["symbol"])
        i = next(i for i, (tag, _) in enumerate(shape) if tag == 0xa1)
        code = bytearray(shape[i][1])
        self.assertEqual(code[5+90], 8)
        code[5+90] = 4
        shape[i] = (0xa1, bytes(code))
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(shape), entry)

    def test_witness_requires_exact_le_record_and_instruction(self):
        blob = b"\x89\x14\xbd\x84\x91\0\0"
        site = 3
        record = (site, 2, 0x9184, 2)

        def check(records, code=blob):
            qc.data_reference(code, [records], 0, site, blob[:3], 0x9184, 2)

        check([record])
        for bad in ([], [record, record], [(site, 2, 0x9184, 4)], [(site, 1, 0x9184, 2)],
                    [(site, 2, 0x9188, 2)], [(site-1, 2, 0x9184, 2)]):
            with self.assertRaises(ValueError):
                check(bad)
        with self.assertRaises(ValueError):
            check([record], b"\x8b" + blob[1:])


if __name__ == "__main__":
    unittest.main()
