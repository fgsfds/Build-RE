"""The two timing unit entries, their callers, and the shared callee-pop exit."""

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
import verify_native as native
from test_c_note_field import module


STEM = "timing_and_box_test"
UNIT = omf.ENGINE_FLAT_UNITS[STEM]
PUBLICS = (("lot7p_reset_timing_counters_", 0), ("lot7p_segment_crosses_box_", 52))


def caller_image(key):
    campaign = key[1] == "LAART000.DAT"
    retail = key[0] == "retail-1.00"
    start = 0x1000
    pos = {STEM: start, "report_profile": start - 500, "screen_capture": start + 365,
           "main_initialize": 0x2000, "engine_display_init": 0x3000, "early_interface_controls": 0x4000,
           "campaign_game_logic": 0x6000, "prologue_sector_tags": 0x6000, "prologue_input": 0x12000 - 1159,
           "timer": 0x12000 + (1683 if retail else 1641) + 97}
    calls = [(0x3000 + 1017, 0)]
    if campaign:
        calls.extend(((0x2000 + (352 if retail else 345), 0), (0x4000 + (461 if retail else 420), 0)))
        sites = (15487, 16009) if retail else (15353, 15875)
    else:
        calls.extend(((0x2000 + 37, 0), (0x12000 + 52, 0), (0x12000 + (1216 if retail else 1195), 0)))
        sites = (2586, 3108)
    calls.extend((0x6000 + site, 52) for site in sites)
    renderers = ("draw_atlas_text", "draw_number", "draw_world_sprite", "draw_screen_tile",
                 "draw_vga_line", "draw_map_grid", "draw_automap", "draw_projected_sprite")
    for i, (owner, site) in enumerate(zip(renderers, (605, 466, 2019, 991, 1455, 713, 3107, 1398))):
        pos[owner] = 0x14000 + i * 4096
        calls.append((pos[owner] + site, 359))
    blob = bytearray(0x1c000)
    for at, entry in calls:
        blob[at] = 0xe9 if entry == 359 else 0xe8
        blob[at+1:at+5] = (start + entry - at - 5).to_bytes(4, "little", signed=True)
    blob[start+359:start+365] = bytes.fromhex("5d5f5ec20400")
    return blob, calls, pos


class TimingAndBox(unittest.TestCase):
    def test_real_digest_is_required_before_binding_synthetic_data(self):
        entry = build_c.engine_entry(STEM)
        self.assertEqual(entry, build_c.REPLACEMENTS[f"src/game/{STEM}.asm"])
        self.assertEqual(UNIT.publics, PUBLICS)
        self.assertEqual((UNIT.size, UNIT.cuts, UNIT.headers), (365, (172, 346), ("serial.h",)))
        self.assertEqual(omf.ENGINE_EXPORTS[STEM], dict(PUBLICS))
        code = bytes(365)
        obj = module(omf.flat_unit_records(UNIT, code))
        with self.assertRaises(ValueError):
            build_c.extract_compiled(obj, entry)
        with self.assertRaises(ValueError):
            omf.EngineFragment(code, UNIT.bindings).bind(qc.engine_layout(qc.DOS_ORDER[0], STEM))

    def test_reject_displaced_public_wrong_chunk_order_and_changed_operands(self):
        code = bytes(365)
        fixture = replace(UNIT, digest=sha256(code).hexdigest())
        with patch.dict(omf.ENGINE_FLAT_UNITS, {STEM: fixture}):
            entry = build_c.engine_entry(STEM)
            obj = module(omf.flat_unit_records(fixture, code))
            result = build_c.extract_compiled(obj, entry)
            self.assertEqual(result, omf.EngineFragment(code, UNIT.bindings))
            for bad in (replace(fixture, publics=(PUBLICS[0], (PUBLICS[1][0], 53))),
                        replace(fixture, cuts=(171, 346)), replace(fixture, headers=("ipxbuf.h",)),
                        replace(fixture, bindings=UNIT.bindings[:-1])):
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(omf.flat_unit_records(bad, code)), entry)
            for i in range(6):
                wrong = deepcopy(entry)
                wrong["abs32"][i]["offset"] += 1
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(obj, wrong)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(omf.flat_unit_records(fixture, code[:-1]+b"\1")), entry)

    def test_native_state_counters_and_unaligned_tick_pointers(self):
        state = native.state_symbols(native.ENGINE_BASE)
        fields = ("profile_counts", "frame_count", "tick", "animation_tick", "serial_tick", "last_receive")
        sites = (8, 20, 26, 32, 37, 44)
        symbols = ["_lot7p_" + name for name in fields]
        self.assertEqual([native.STATE[name] for name in symbols], [40, 4, 4, 4, 4, 4])
        fragment = omf.EngineFragment(bytes(365), UNIT.bindings)
        operands, writes = native.engine_targets(fragment, 900, state, {})
        self.assertEqual(operands, tuple((site, name, state[name]) for site, name in zip(sites, symbols)))
        self.assertEqual(writes, [(900 + site, state[name]) for site, name in zip(sites, symbols)])
        for name in symbols:
            with self.assertRaises(ValueError):
                native.engine_targets(fragment, 900, {k: v for k, v in state.items() if k != name}, {})

    def test_both_entry_points_and_eight_jumps_into_the_return(self):
        for key in qc.DOS_ORDER:
            blob, calls, pos = caller_image(key)
            pages = [[] for _ in range(len(blob)//4096)]

            def check():
                qc.timing_edges(blob, pages, 0, lambda name, size: pos[name], key, pos[STEM])

            check()
            for at, _ in calls + [(pos[STEM] + 359, 0)]:
                with self.subTest(key=key, at=at):
                    blob[at+1] ^= 1
                    with self.assertRaises(ValueError):
                        check()
                    blob[at+1] ^= 1
                    pages[at//4096].append((at % 4096, 1, 0, 4))
                    with self.assertRaises(ValueError):
                        check()
                    pages[at//4096].clear()
            for owner in ("report_profile", "screen_capture"):
                pos[owner] += 1
                with self.assertRaises(ValueError):
                    check()
                pos[owner] -= 1
            check()
