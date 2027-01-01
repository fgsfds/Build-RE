"""Native heap public aliases, relocations and initialized LE pages."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from struct import pack, pack_into, unpack_from
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import omf_leaf as omf
import verify_native as native
from test_c_note_field import module


def heap_map():
    # Public positions in a test link, independent of the original layouts.
    return {
        "hpstate": dict(native.HEAP_STATE),
        "memalloc": {"__MemAllocator": 16, "__MemFree": 192},
        "erraddr": {"lot7p_errno_address_": 700},
        "heapinit": {"lot7p_initialize_heap_growth_": 720},
        "heaptail": {"lot7p_heap_tail_size_": 1100},
        "dpmialoc": {"lot7p_allocate_dpmi_region_": 1300},
        "rtbrk": {"lot7p_allocate_runtime_region_": 2000, "lot7p_adjust_program_break_": 2150},
        "growheap": {"lot7p_grow_heap_": 3200},
        "malloc": {"lot7p_allocate_memory_": 3900},
        "free": {"lot7p_release_memory_": 4200},
        "nomem": {"lot7p_need_memory_": 4400},
    }


class NativeHeap(unittest.TestCase):
    def test_exact_initialized_and_zero_fill_globals(self):
        self.assertEqual(native.HEAP_STATE["_lot7p_heap_block_head"], native.HEAP_STATE["_lot7p_heap_anchor"])
        self.assertEqual(native.HEAP_STATE["_lot7p_heap_last_free_block"], native.HEAP_STATE["_lot7p_heap"] + 32)
        self.assertEqual(unpack_from("<10I", native.HEAP_INITIAL, 12),
                         (0, 0, 40, 0, 0xffffffff, 0, 0, 0, 40, 40))
        self.assertEqual(native.ENGINE_BASE, 12628)
        engine = native.state_symbols(native.ENGINE_BASE)
        self.assertEqual(engine["_lot7p_channel_steps"], 12628)
        self.assertEqual(engine["_lot7p_last_tile"], 177212)
        self.assertEqual(engine["_lot7p_packet_checksum_table"], 180636)
        records = native.heap_state_records()
        omf.check_legacy_flat_records(module(records), records, ())
        for i, (kind, body) in enumerate(records):
            for j in range(len(body)):
                broken = records.copy()
                broken[i] = kind, body[:j] + bytes([body[j] ^ 1]) + body[j+1:]
                with self.assertRaises(ValueError):
                    omf.check_legacy_flat_records(module(broken), records, ())

    def test_heap_calls_resolve_only_from_their_own_modules(self):
        symbols = heap_map()
        for owner, public in (("memalloc", "__MemFree"), ("rtbrk", "lot7p_adjust_program_break_"),
                              ("hpstate", "_lot7p_heap_anchor"), ("hpstate", "_lot7p_heap_last_free_block")):
            wrong = deepcopy(symbols)
            wrong[owner][public] += 1
            with self.assertRaises(ValueError):
                native.heap_symbols(wrong)
        for owner in symbols:
            wrong = deepcopy(symbols)
            del wrong[owner]
            with self.assertRaises(ValueError):
                native.heap_symbols(wrong)
        targets = native.heap_symbols(symbols)
        for unit in ("allocate_memory", "release_memory", "allocate_dpmi_region",
                     "runtime_break", "heap_retry_allocation"):
            fragment = omf.Mixed32Fragment(*omf.SUPPORT_UNITS[unit])
            operands, writes = native.heap_operands(fragment, 6000, targets)
            linked = bytearray(fragment.data)
            for (site, public, value), binding in zip(operands, fragment.bindings, strict=True):
                if binding.kind == "rel32":
                    self.assertEqual(6000 + site + 4 + value, targets[public])
                else:
                    self.assertIn((6000 + site, value), writes)
                    self.assertEqual(value, symbols["hpstate"][public] + binding.symbol_addend)
                pack_into("<I", linked, site, value & 0xffffffff)
            self.assertTrue(native.LinkedSpan(6000, linked, operands).agrees(fragment))
            for site, _, _ in operands:
                wrong = linked.copy()
                wrong[site] ^= 1
                self.assertFalse(native.LinkedSpan(6000, wrong, operands).agrees(fragment))
            for binding in fragment.bindings:
                changed = replace(binding, symbol="unrecognized_")
                with self.assertRaises(ValueError):
                    native.heap_operands(replace(fragment, bindings=(changed,)), 6000, targets)

    def test_heap_data_and_separate_code_pages(self):
        # A small CODE object with one wide loader record, then three
        # internal sentinel pointers in DATA. Three trailing zeros are implicit.
        state_size = 0x10004
        writes = [(5, 0x10000)]
        data = native.HEAP_INITIAL
        image = bytearray(0x1200)
        image.extend(data[:65])
        image[:2] = b"MZ"
        pack_into("<I", image, 60, 0x40)
        image[0x40:0x42] = b"LE"
        fields = {0x14: 2, 0x18: 1, 0x20: 3, 0x24: 4096, 0x28: 4096, 0x2c: 65,
                  0x40: 0xc4, 0x44: 3, 0x48: 0x10c, 0x68: 0x120, 0x6c: 0x12c,
                  0x70: 0x14a, 0x78: 0x14a, 0x80: 0x200}
        for offset, value in fields.items():
            pack_into("<I", image, 0x40+offset, value)
        pack_into("<18I", image, 0x104, 32, 0x10000, 0x2045, 1, 1, 0,
                  state_size, 0x20000, 0x2043, 2, 1, 0, 4096, 0x40000, 0x2043, 3, 0, 0)
        image[0x14e], image[0x152] = 1, 2
        image[0x160:0x18a] = bytes.fromhex("00000000 09000000 1e000000 071005000200000100 "
                                          "07001400022800 07002c00022800 07003000022800")
        args = writes, state_size, data, native.HEAP_LINKS
        self.assertEqual(native.trial_code(image, *args), bytes(32))
        for off in (0x10c, 0x11c, 0x12c, 0x152, 0x164, 0x178, 0x187, 0x220, 0x11ff, 0x1214, 0x1240):
            changed = image.copy()
            changed[off] ^= 1
            with self.assertRaises(ValueError):
                native.trial_code(changed, *args)
        for wrong in (native.HEAP_LINKS[1:], ((20, 44), (44, 40), (48, 40)), ((62, 0),)):
            with self.assertRaises(ValueError):
                native.trial_code(image, writes, state_size, data, wrong)
        with self.assertRaises(ValueError):
            native.loader_records([(33, 0)], 32, state_size, 65, native.HEAP_LINKS)


if __name__ == "__main__":
    unittest.main()
