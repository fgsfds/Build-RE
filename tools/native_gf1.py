"""Publics and operand checks for the GF1 modules in the standalone Watcom link."""

from hashlib import sha256
from struct import pack

from omf_leaf import (GF1_SHARED, VOICE_INIT_BINDINGS, Mixed32Binding, Mixed32Fragment,
                      named_record, read_legacy_flat_records)


# Initialized state is emitted before either module's BSS. The DMA table
# shares its parent with the saved vectors and MIDI tables in both builds.
GF_DATA = {
    "_lot7p_voice_ports": 0, "_lot7p_voice_status_port": 2,
    "_lot7p_midi_status_port": 12, "_lot7p_midi_data_port": 14, "_lot7p_voice_page_port": 16,
    "_lot7p_voice_select_port": 18, "_lot7p_voice_address_port": 20, "_lot7p_voice_data_port": 22,
    "_lot7p_voice_state": 26, "_lot7p_voice_busy": 28, "_lot7p_dma_page_bytes": 32,
    "_lot7p_voice_init_data": 820, "_lot7p_voice_interrupt_depth": 824, "_lot7p_voice_callback_words": 828,
}
GF_BSS = {
    "_lot7p_voice_records": 0, "_lot7p_voice_count": 7072, "_lot7p_voice_critical_depth": 7076,
    "_lot7p_voice_transfer": 7080, "_lot7p_voice_dma_state": 7096, "_lot7p_voice_slots": 7100,
    "_lot7p_active_voices": 7484, "_lot7p_voice_dma": 7488, "_lot7p_voice_selector_first": 7522,
    "_lot7p_voice_selector_second": 7523, "_lot7p_midi_irq": 7524, "_lot7p_gf1_irq": 7525,
    "_lot7p_voice_io_state": 7528,
}
GF_STORED, GF_ZERO = 872, 7532
TABLE_SHA256 = "904efa13f318574af13730498c834dddfff916cdd46d4e2a4a01bba8ab1f78af"


def state_symbols(data, bss):
    return {**{k: data + v for k, v in GF_DATA.items()}, **{k: bss + v for k, v in GF_BSS.items()}}


def initial_state(blob):
    records = read_legacy_flat_records(blob, ())
    if len(records) != 11 or records[9][0] != 0xa0 or len(records[9][1]) != GF_STORED + 3:
        raise ValueError("Incomplete GF1 DATA")
    data = records[9][1][3:]
    ports = (544, 550, 552, 553, 555, 559, 800, 801, 802, 803, 804, 805, 807)
    if (data[:32] != pack("<14HI", *ports, 0, 1) or data[820:] != bytes(GF_STORED - 820)
            or sha256(data[32:820]).hexdigest() != TABLE_SHA256):
        raise ValueError("Incorrect GF1 initial ports, flags or lookup tables")
    return data


def port_field(site):
    return Mixed32Binding("abs32", site, "_lot7p_voice_ports", "VOICE_DELAY_PORT",
                          "src/game/runtime_voice_music_fpu_data.asm")


# The shared includes use the original short branches and retain the
# four-byte NOP gaps in the port relocation loop. All operands are still symbolic in OMF.
ASSEMBLED = {
    "src/game/voice_support_35b89.asm": Mixed32Fragment(
        bytes.fromhex("5152b915000000668b1500000000ece0fd5a59c3"), (port_field(10),)),
    "src/game/voice_support_35b9d.asm": Mixed32Fragment(
        bytes.fromhex("5351563d100200007237909090903d60020000772c909090900fb71d000000002bc3741690909090"
                      "be00000000b90d00000066010683c602e2f833c0eb08909090b8010000005e595bc3"),
        (port_field(28), port_field(41))),
    "src/game/voice_support_35c03.asm": Mixed32Fragment(
        bytes.fromhex("669cfa66833d0000000000750ce800000000b801000000eb0233c0669dc3"),
        (Mixed32Binding("abs32", 6, "_lot7p_voice_critical_depth", "VOICE_CRITICAL_DEPTH",
                        "src/game/voice_support_35bfb.asm"),
         Mixed32Binding("rel32", 14, "lot7p_increment_voice_critical_depth_", "FUNCTION_35BFB",
                        "src/game/voice_support_35bfb.asm"))),
}
ASM_MODULES = {
    "gfports": {"lot7p_voice_io_delay_": ("voice_support_35b89", 0),
                "lot7p_rebase_voice_ports_": ("voice_support_35b9d", 20)},
    "gfenter": {"lot7p_try_enter_voice_": ("voice_support_35c03", 0)},
}


def assembly_records(module):
    pieces = ASM_MODULES[module]
    code = b"".join(ASSEMBLED[f"src/game/{stem}.asm"].data for stem, _ in pieces.values())
    external = (("_lot7p_voice_ports",) if module == "gfports"
                else ("_lot7p_voice_critical_depth", "lot7p_increment_voice_critical_depth_"))
    records = [
        (0x80, named_record(module + ".asm")),
        (0x96, b"\0\4FLAT\4CODE\5_TEXT\4DATA\5_DATA"),
        (0x99, b"\x69" + pack("<I", len(code)) + b"\4\3\1"),
        (0x99, b"\xa9" + bytes(4) + b"\6\5\1"),
        (0x9a, b"\2"),
        (0x8c, b"".join(named_record(k) + b"\0" for k in external)),
        (0x90, b"\0\1" + b"".join(named_record(k) + pack("<HB", v, 0) for k, (_, v) in pieces.items())),
        (0x88, b"\0\xa2\1"),
    ]
    # WASM closes the current LEDATA after each explicitly encoded SUB
    # or XOR. The relocation positions restart at the next piece.
    groups = (((54, "e40a160101e430160101"), (80, "e4075601"), (94, "")) if module == "gfports"
              else ((27, "e406160101a40e5602"), (30, "")))
    previous = 0
    for stop, fields in groups:
        records.append((0xa0, pack("<BH", 1, previous) + code[previous:stop]))
        if fields:
            records.append((0x9d, bytes.fromhex(fields)))
            records.append((0x88, b"\x80\xfds\1" + pack("<HH", stop - 2, stop)))
        previous = stop
    return records + [(0x8a, b"\0")]


C_MODULES = {
    "gfdma": {**GF1_SHARED["gf1_dma"][0], "lot7p_voice_dma_remaining_end_": 576},
    "gfstop": {"lot7p_stop_voice_dma_": 0},
    "gfxsetup": {"lot7p_start_dram_transfer_": 0, "lot7p_start_dram_transfer_end_": 180},
    "gfxnext": {"lot7p_voice_startup_callback_": 0},
    "gfclear": {"lot7p_clear_voice_interrupts_": 0, "lot7p_clear_voice_interrupts_end_": 224},
    "gfreset": {"lot7p_reset_voice_card_": 0},
    "gfctrl": {"lot7p_update_voice_control_": 0, "lot7p_update_voice_control_end_": 340},
    "gfmidi": {"lot7p_process_midi_interrupt_": 0},
    "gfpoll": {"lot7p_poll_voice_irq_": 0, "lot7p_poll_voice_irq_end_": 60},
    "gfinit": {"lot7p_initialize_voice_callbacks_": 0, "lot7p_voice_init_end_": 92},
    "gfidle": {"lot7p_voice_is_idle_": 0, "lot7p_voice_idle_end_": 24},
    "gfpic": {"lot7p_acknowledge_pic_": 0},
    "gfslots": {"lot7p_gf1_voice_init_": 0, "lot7p_gf1_voice_init_end_": 76},
    "gfdepth": {"lot7p_reset_voice_critical_state_": 0, "lot7p_increment_voice_critical_depth_": 20},
}


def code_symbols(symbols):
    # The DMA transfer and count reader use both ports of the GF1 detector.
    expected = {**C_MODULES, "outbyte": {"lot7p_write_port_byte_": 0},
                "inbyte": {"lot7p_read_port_byte_": 0, "lot7p_port_read_end_": 8},
                "outword": {"lot7p_write_port_word_": 0},
                "half": {"lot7p_voice_support_35a80_": 0, "lot7p_voice_address_half_end_": 28}}
    expected.update({m: {s: v for s, (_, v) in entries.items()} for m, entries in ASM_MODULES.items()})
    targets = {}
    for module, exports in expected.items():
        owners = symbols.get(module, {})
        begin = owners.get(next(iter(exports)))
        if type(begin) is not int or begin < 7 or owners != {k: begin + v for k, v in exports.items()}:
            raise ValueError(f"Incorrect GF1 public in {module}")
        targets.update(owners)
    return targets


def check_companions(code, targets):
    # Check padding and trailing helpers before excluding them from coverage.
    filler = targets["lot7p_reset_voice_critical_state_"] + 19
    tails = (targets["lot7p_gf1_voice_init_end_"], targets["lot7p_voice_dma_remaining_end_"],
             targets["lot7p_start_dram_transfer_end_"], targets["lot7p_clear_voice_interrupts_end_"],
             targets["lot7p_update_voice_control_end_"], targets["lot7p_poll_voice_irq_end_"],
             targets["lot7p_voice_idle_end_"])
    zero = targets["lot7p_voice_init_end_"]
    if code[zero:zero+9] != bytes.fromhex("5589e531c089ec5dc3"):
        raise ValueError("Incorrect GF1 callback initializer companion")
    if code[filler:filler+1] != b"\x90" or any(code[p:p+7] != bytes.fromhex("5589e589ec5dc3") for p in tails):
        raise ValueError("Incorrect GF1 alignment or companion")


def operands(fragment, start, state, targets):
    result, fixups = [], []
    for binding in fragment.bindings:
        site, name = binding.offset, binding.symbol
        addend = int.from_bytes(fragment.data[site:site+4], "little")
        if getattr(binding, "kind", "abs32") == "rel32":
            if name not in targets or addend or fragment.data[site-1] != 0xe8:
                raise ValueError("Invalid GF1 call target")
            value = targets[name] - (start + site + 4)
        else:
            members = {"_lot7p_voice_slots": (0, 4), "_lot7p_voice_dma_state": (0, 1),
                       "_lot7p_voice_transfer": (0, 2, 4, 8, 12),
                       "_lot7p_voice_callback_words": range(0, 44, 4)}
            # The older initializer normalizes the OMF addend into the
            # binding. The MIDI dispatcher keeps it in the instruction.
            if name == "_lot7p_voice_callback_words" and fragment.bindings == VOICE_INIT_BINDINGS:
                if addend or site not in range(8, 69, 6):
                    raise ValueError("Unexpected callback initializer operand")
                addend = 4 * ((site - 8) // 6)
            if (name not in state or addend not in members.get(name, (0,))
                    or addend != getattr(binding, "symbol_addend", 0)):
                raise ValueError("Invalid GF1 data operand")
            value = state[name] + addend
            fixups.append((start + site, value))
        result.append((site, name, value))
    return tuple(result), fixups
