"""Publics and operand checks for the GF1 modules in the standalone Watcom link."""

from hashlib import sha256
from struct import pack

from omf_leaf import (GF1_SHARED, NOTE_FIELD_TEMPLATE, VOICE_CALLBACK_EXPORTS, VOICE_CALLBACK_SLOTS, VOICE_INIT_BINDINGS,
                      GF1_MODULES, GF1_NOTE_INIT, GF1_NOTE_HANDLER, GF1_VOLUME_HANDLER,
                      GF1_VIBRATO_TICK, MUSIC_REGISTER_BINDINGS, MUSIC_REGISTER_TEMPLATE,
                      VOICE_STARTUP_BINDINGS, VOICE_STARTUP_TEMPLATE,
                      Mixed32Binding, Mixed32Fragment, Rel32Fragment,
                      flat_records, named_record, read_legacy_flat_records)


# Initialized state is emitted before either module's BSS. The DMA table
# shares its parent with the saved vectors and MIDI tables in both builds.
GF_DATA = {
    "_lot7p_voice_ports": 0, "_lot7p_mixer_port": 0, "_lot7p_voice_status_port": 2,
    "_lot7p_timer_control": 4, "_lot7p_timer_data": 6, "_lot7p_irq_dma_port": 8, "_lot7p_control_port": 10,
    "_lot7p_midi_status_port": 12, "_lot7p_midi_data_port": 14, "_lot7p_voice_page_port": 16,
    "_lot7p_voice_select_port": 18, "_lot7p_voice_address_port": 20, "_lot7p_voice_data_port": 22,
    "_lot7p_voice_value_port": 24, "_lot7p_voice_index_bytes": 26, "_lot7p_voice_interrupt_depth": 36,
    "_lot7p_voice_callback_words": 40, "_lot7p_gf1_rates": 84, "_lot7p_voice_state": 88,
    "_lot7p_voice_startup_state": 152, "_lot7p_voice_busy": 152,
    "_lot7p_irq_latch": 156, "_lot7p_dma_page_bytes": 172,
    "_lot7p_gf1_volume_table": 324,
    "_lot7p_voice_startup_active": 960, "_lot7p_timer_init_data": 961, "_lot7p_voice_init_data": 962,
    "_lot7p_gf1_note_init_data": 963, "_lot7p_gf1_log_table": 964, "_lot7p_gf1_linear_volumes": 1012,
    "_lot7p_gf1_scale_table": 1464, "_lot7p_pbs_msb": 1016, "_lot7p_midi_service_depth": 1976,
    "_lot7p_voice_memory_initialized": 1980,
}
GF_BSS = {
    "_lot7p_voice_records": 0, "_lot7p_dma_voice": 7072,
    "_lot7p_voice_runtime_flag_0": 7074, "_lot7p_voice_runtime_flag_1": 7075,
    "_lot7p_voice_count": 7076, "_lot7p_voice_pending_flags": 7078, "_lot7p_voice_critical_depth": 7080,
    "_lot7p_voice_transfer": 7084, "_lot7p_voice_dma_state": 7100, "_lot7p_voice_slots": 7104,
    "_lot7p_active_voices": 7488, "_lot7p_voice_dma": 7492, "_lot7p_mixer_mask": 7526,
    "_lot7p_voice_selector_first": 7527, "_lot7p_voice_selector_second": 7528,
    "_lot7p_midi_irq": 7529, "_lot7p_gf1_irq": 7530,
    "_lot7p_voice_io_state": 7532, "_lot7p_adlib_control": 7532, "_lot7p_timer_mask": 7536,
    "_lot7p_voice_banks": 7082,
    "_lot7p_note_voices": 7540, "_lot7p_layer_voices": 8596, "_lot7p_note_status": 8852,
    "_lot7p_note_channels": 8980, "_lot7p_gf1_synth_volume": 9556, "_lot7p_vibrato_voice_count": 9560,
}
GF_STORED, GF_ZERO = 1984, 9564
GF_DATA_CUT = 1012   # WASM starts another LEDATA at the volume flag.
TABLE_SHA256 = "904efa13f318574af13730498c834dddfff916cdd46d4e2a4a01bba8ab1f78af"


INIT_ENTRIES = ("lot7p_voice_support_35cbc_", "lot7p_gf1_voice_init_", "lot7p_gf1_timer_init_")
INIT_TABLE = "_lot7p_gf1_startup_tail"
INIT_SIZE = 6 * len(INIT_ENTRIES)


def initializer_records():
    """The three zero-priority entries are in _DATA. Each imports one CODE public."""
    body = [(0x8c, b"".join(named_record(name) + b"\0" for name in INIT_ENTRIES)),
            (0xa1, b"\4" + bytes(4 + INIT_SIZE)),
            (0x9d, bytes.fromhex("e402160201 e408160202 e40e160203")),
            (0x91, b"\1\4" + named_record(INIT_TABLE) + bytes(5))]
    return flat_records(0, 0x29, (b"C:\\LEAF.C",), body, data_size=INIT_SIZE)


def startup_table(base, targets):
    initial = b"".join(pack("<BBI", 0, 0, targets[name]) for name in INIT_ENTRIES)
    links = tuple((base + 6 * i + 2, targets[name]) for i, name in enumerate(INIT_ENTRIES))
    return initial, links


def state_symbols(data, bss):
    return {**{k: data + v for k, v in GF_DATA.items()}, **{k: bss + v for k, v in GF_BSS.items()}}


def check_rates(data):
    # The two alignment bytes belong to DATA, outside the 33 indexed words.
    expected = pack("<28x19H2x", *(617400 // n for n in range(14, 33)))
    if data != expected:
        raise ValueError("Incorrect GF1 rate table or alignment")


def check_pitch_tables(data):
    # The linear volume flag follows the Q10 ratios as in music_defaults.asm.
    # The frequency table truncates at one millihertz,
    # followed by note 127 and the initial MIDI service depth.
    ratios = [round(1024 * 2**(i / 12)) for i in range(12)]
    scale = [int(440000 * 2**((i - 69) / 12)) for i in range(127)]
    channels = [value for value in (2, 0, 0, 0, 100, 127, 16) for _ in range(16)]
    if data != pack("<254I", *ratios, 1, *channels, *scale, 0, 0):
        raise ValueError("Incorrect GF1 pitch, channel defaults or note frequency table")


def initial_state(blob):
    records = read_legacy_flat_records(blob, ())
    if len(records) != 12:
        raise ValueError("Incomplete GF1 DATA")
    data = b""
    for (tag, record), end in zip(records[9:11], (GF_DATA_CUT, GF_STORED)):
        if (tag != 0xa0 or record[:3] != pack("<BH", 2, len(data))
                or len(record) != end - len(data) + 3):
            raise ValueError("Displaced or truncated GF1 DATA")
        data += record[3:]
    ports = (544, 550, 552, 553, 555, 559, 800, 801, 802, 803, 804, 805, 807)
    dma = bytes((0, 1, 0, 2, 0, 3, 4, 5))
    irq = bytes((0, 0, 1, 3, 0, 2, 0, 4, 0, 0, 0, 5, 6, 0, 0, 7))
    if (data[:84] != pack("<13H", *ports) + dma + bytes(50)
            or data[152:172] != pack("<I", 1) + irq or data[960:964] != bytes(4)
            or sha256(data[172:960]).hexdigest() != TABLE_SHA256):
        raise ValueError("Incorrect GF1 initial ports, flags or lookup tables")
    check_rates(data[84:152])
    check_pitch_tables(data[964:1980])
    if data[1980:] != bytes(4):
        raise ValueError("Incorrect GF1 memory flags")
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
    "src/game/voice_support_35c22.asm": Mixed32Fragment(
        bytes.fromhex("669cfa66ff0d0000000066833d0000000000751f90909090f6050000000006741290909090"
                      "802500000000fde800000000ebe5669dc3"),
        (Mixed32Binding("abs32", 6, "_lot7p_voice_critical_depth", "VOICE_CRITICAL_DEPTH",
                        "src/game/voice_support_35bfb.asm"),
         Mixed32Binding("abs32", 13, "_lot7p_voice_critical_depth", "VOICE_CRITICAL_DEPTH",
                        "src/game/voice_support_35bfb.asm"),
         Mixed32Binding("abs32", 26, "_lot7p_voice_pending_flags", "VOICE_PENDING_FLAGS",
                        "src/game/voice_support_35c22.asm"),
         Mixed32Binding("abs32", 39, "_lot7p_voice_pending_flags", "VOICE_PENDING_FLAGS",
                        "src/game/voice_support_35c22.asm"),
         Mixed32Binding("rel32", 45, "lot7p_process_interrupt_", "FUNCTION_357E0",
                        "src/game/voice_support_357e0.asm"))),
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
    "gfleave": {"lot7p_leave_voice_critical_": ("voice_support_35c22", 0)},
    "gfdram": {"lot7p_test_voice_memory_": ("voice_support_36544", 0)},
}


DRAM_READ = (16, 37, 66, 105, 149, 193, 301, 327)
DRAM_WRITE = (50, 59, 86, 98, 133, 142, 177, 186, 229, 241, 311, 320, 343, 355, 380, 398, 410)
DRAM_SITES = tuple(sorted(DRAM_READ + DRAM_WRITE))


def dram_fragment(blob):
    """The shared probe still comes from assembly. Reject changed instructions
    before using the fresh LEDATA as the template for the native comparison.
    """
    rows = read_legacy_flat_records(blob, ())
    if len(rows) != 11 or rows[8][0] != 0xa0:
        raise ValueError("Incomplete WASM memory probe")
    code = rows[8][1][3:]
    if sha256(code).hexdigest() != "53828889f47faec4657f710f1db19753c4a71a9be7de04b861b71024ccbc6e37":
        raise ValueError("Unexpected GF1 memory probe instructions")
    bindings = []
    for site in DRAM_SITES:
        name, suffix = ("read", "36370") if site in DRAM_READ else ("write", "363ec")
        bindings.append(Mixed32Binding("rel32", site, f"lot7p_voice_{name}_", "FUNCTION_" + suffix.upper(),
                                       f"src/game/voice_support_{suffix}.asm"))
    return Mixed32Fragment(code, tuple(bindings))


def assembly_records(module, dram=None):
    pieces = ASM_MODULES[module]
    if module == "gfdram":
        if not isinstance(dram, Mixed32Fragment) or len(dram.data) != 426:
            raise ValueError("Missing GF1 memory probe")
        code = dram.data
    else:
        code = b"".join(ASSEMBLED[f"src/game/{stem}.asm"].data for stem, _ in pieces.values())
    external = {
        "gfports": ("_lot7p_voice_ports",),
        "gfdram": ("lot7p_voice_read_", "lot7p_voice_write_"),
        "gfenter": ("_lot7p_voice_critical_depth", "lot7p_increment_voice_critical_depth_"),
        "gfleave": ("_lot7p_voice_critical_depth", "_lot7p_voice_pending_flags", "lot7p_process_interrupt_"),
    }[module]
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
    # The 25 near calls occupy one LEDATA. The high two bits of the
    # site share the LOCAT byte with the self-relative 32-bit type.
    calls = b"".join(pack(">HBB", 0xa400 | site, 0x56, 1 if site in DRAM_READ else 2)
                     for site in DRAM_SITES) if module == "gfdram" else b""
    groups = {
        "gfdram": ((426, calls.hex()),),
        "gfports": ((54, "e40a160101e430160101"), (80, "e4075601"), (94, "")),
        "gfenter": ((27, "e406160101a40e5602"), (30, "")),
        "gfleave": ((54, "e406160101e40d160101e41a160102e427160102a42d5603"),),
    }[module]
    previous = 0
    for stop, fields in groups:
        records.append((0xa0, pack("<BH", 1, previous) + code[previous:stop]))
        if fields:
            records.append((0x9d, bytes.fromhex(fields)))
        if stop < len(code):
            records.append((0x88, b"\x80\xfds\1" + pack("<HH", stop - 2, stop)))
        previous = stop
    return records + [(0x8a, b"\0")]


C_MODULES = {
    "gfmem": GF1_SHARED["gf1_memory"][0],
    "gfunload": {"lot7p_unload_patch_": 0, "lot7p_unload_patch_end_": 112},
    "gfiface": {"lot7p_set_voice_interface_": 0, "lot7p_set_voice_interface_end_": 404},
    "gfdma1": {"lot7p_voice_configure_first_": 0, "lot7p_voice_configure_first_end_": 36},
    "gfdma2": {"lot7p_voice_configure_second_": 0, "lot7p_voice_configure_second_end_": 40},
    "gfdinit": {"lot7p_voice_support_35cbc_": 0, "lot7p_voice_startup_end_": 96},
    "gfvcalc": {"lot7p_calculate_vibrato_": 0, "lot7p_calculate_vibrato_end_": 360},
    "gfvib": {"lot7p_do_note_vibrato_": 16, "lot7p_do_note_vibrato_end_": 336},
    "gftcalc": {"lot7p_calculate_tremolo_": 0, "lot7p_tremolo_end_": 296},
    "gfchange": {"lot7p_change_voice_volume_": 0, "lot7p_voice_volume_end_": 1080},
    "gfmbend": {"lot7p_midi_pitch_bend_": 0},
    "gfsil": {"lot7p_silence_patch_notes_": 0, "lot7p_silence_patch_notes_end_": 248},
    "gfvset": {"lot7p_set_vibrato_": 0, "lot7p_set_vibrato_end_": 352},
    "gfchan": {"lot7p_change_channel_volume_": 0, "lot7p_channel_volume_end_": 128},
    "gfsynth": {"lot7p_change_synth_volume_": 0, "lot7p_synth_volume_end_": 168},
    "gfbal": {"lot7p_set_channel_balance_": 0, "lot7p_balance_end_": 164},
    "gfbend": {"lot7p_channel_pitch_bend_": 0, "lot7p_channel_pitch_bend_end_": 212},
    "gfscale": {"lot7p_scaled_frequency_": 0, "lot7p_scaled_frequency_end_": 120},
    "gfcalc": {"lot7p_calculate_frequency_": 0, "lot7p_calculate_frequency_end_": 64},
    "gfnstop": {"lot7p_stop_note_voice_": 0},
    "gfntinit": {"lot7p_gf1_note_init_": 0, "lot7p_gf1_note_init_end_": 216},
    "gfvolirq": {"lot7p_note_volume_handler_": 0, "lot7p_note_volume_handler_end_": 1004},
    "gfnirq": {"lot7p_note_voice_handler_": 0, "lot7p_note_voice_handler_end_": 152},
    "gfncheck": {"lot7p_note_voice_active_": 0},
    "gfnstat": {"lot7p_note_active_": 0, "lot7p_note_active_end_": 80},
    "gfnwait": {"lot7p_wait_note_voice_": 0, "lot7p_wait_note_voice_end_": 252},
    "gfnoff": {"lot7p_stop_note_": 0, "lot7p_stop_note_end_": 124},
    "gfdrop": {"lot7p_forget_patch_": 0, "lot7p_forget_patch_end_": 56},
    "gfpatch": {"lot7p_music_operation_33940_": 0},
    "gfmute": {"lot7p_silence_channel_": 0},
    "gfslots9": {**VOICE_CALLBACK_EXPORTS, "lot7p_callback_slots_end_": 332},
    "gftimers": GF1_SHARED["gf1_timers"][0],
    "tmron": {"lot7p_register_music_callback_": 0, "lot7p_music_register_end_": 28},
    "tmroff": {"lot7p_music_operation_320a8_": 0},
    "gfflags": {"lot7p_set_voice_runtime_flag_1_": 0, "lot7p_voice_flag_end_": 16},
    "gfwave": {"lot7p_gf1_update_waveform_": 0},
    "gffreq": {"lot7p_update_frequency_": 0, "lot7p_update_frequency_end_": 220},
    "gfrate": {"lot7p_set_voice_frequency_": 0, "lot7p_set_voice_frequency_end_": 68},
    "gfbuf": {"lot7p_reset_voice_buffers_": 0, "lot7p_reset_voice_buffers_end_": 180},
    "gfsplit": {"lot7p_split_stereo_": 0, "lot7p_split_stereo_end_": 124},
    "gfhalt": {"lot7p_stop_voice_": 0, "lot7p_stop_voice_end_": 200},
    "gfdsp": {"lot7p_process_interrupt_": 0},
    "gfwait": {"lot7p_wait_voice_dma_": 0, "lot7p_wait_voice_dma_end_": 124},
    "gfup": {"lot7p_upload_voice_data_": 0},
    "gfrdown": {"lot7p_ramp_down_voices_": 0, "lot7p_ramp_down_voices_end_": 412},
    "gfxfer": {"lot7p_transfer_voice_data_": 0, "lot7p_transfer_voice_data_end_": 280},
    "gfaddr": {"lot7p_gf1_set_address_": 0},
    "gfaddrs": {"lot7p_write_voice_addresses_": 0},
    "gfstart": {"lot7p_start_voice_": 0},
    "gfsetpan": {"lot7p_gf1_set_pan_": 0, "lot7p_pan_end_": 88},
    "gfpan": {"lot7p_pan_voice_": 0},
    "gfavol": {"lot7p_apply_volume_": 0, "lot7p_apply_volume_end_": 476},
    "gfvol": {"lot7p_set_voice_volume_": 0, "lot7p_set_voice_volume_end_": 96},
    "gfread": {"lot7p_voice_read_": 0},
    "gfwrite": {"lot7p_voice_write_": 0, "lot7p_voice_write_tail_": 128},
    "gfprio": {"lot7p_add_voice_priority_": 0},
    "gfrblock": {"lot7p_voice_read_block_": 0, "lot7p_read_voice_tail_": 56},
    "gfwblock": {"lot7p_voice_write_block_": 0, "lot7p_write_voice_tail_": 60},
    "gffree": {"lot7p_release_voice_": 0, "lot7p_release_voice_tail_": 56},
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
                "rtfill": {"fill_pattern": 0, "fill_pattern_dwords": 49, "lot7p_fill_pattern_": 0},
                "outword": {"lot7p_write_port_word_": 0},
                "inword": {"lot7p_read_port_word_": 0, "lot7p_word_read_end_": 12},
                "callback": {"lot7p_set_voice_callback_": 0, "lot7p_callback_store_end_": 40},
                "altcb": {"lot7p_set_voice_callback_alternate_": 0, "lot7p_callback_other_end_": 40},
                "half": {"lot7p_voice_support_35a80_": 0, "lot7p_voice_address_half_end_": 28}}
    expected.update({m: {s: v for s, (_, v) in entries.items()} for m, entries in ASM_MODULES.items()})
    targets = {}
    for module, exports in expected.items():
        owners = symbols.get(module, {})
        first = next(iter(exports))
        entry = owners.get(first)
        # do_note_vibrato starts after its four relocated phase targets.
        if type(entry) is not int or entry < 7 + exports[first]:
            raise ValueError(f"Missing GF1 entry in {module}")
        begin = entry - exports[first]
        if owners != {k: begin + v for k, v in exports.items()}:
            raise ValueError(f"Incorrect GF1 public in {module}")
        targets.update(owners)
    return targets


def check_companions(code, targets):
    # Check padding and trailing helpers before excluding them from coverage.
    filler = targets["lot7p_reset_voice_critical_state_"] + 19
    # The older installer and callback companions return zero. The others only restore EBP.
    startup = targets["lot7p_voice_startup_end_"]
    if code[startup-4:startup] != bytes.fromhex("8d442000"):
        raise ValueError("Incorrect DMA initializer alignment")
    zero_modules = {"tmron", "gfinit", "gfflags", "gfdma1", "gfdma2", "gfdinit"}
    tails = [targets[public] for module, exports in C_MODULES.items() if module not in zero_modules
             for public in exports if public.endswith(("_end_", "_tail_"))]
    word = targets["lot7p_word_read_end_"]
    if code[word-3:word+3] != bytes.fromhex("8d400031c0c3"):
        raise ValueError("Incorrect GF1 word read alignment or companion")
    for symbol in ("lot7p_music_register_end_", "lot7p_voice_init_end_", "lot7p_voice_flag_end_", "lot7p_voice_startup_end_",
                   "lot7p_voice_configure_first_end_", "lot7p_voice_configure_second_end_",
                   "lot7p_callback_store_end_", "lot7p_callback_other_end_"):
        zero = targets[symbol]
        if code[zero:zero+9] != bytes.fromhex("5589e531c089ec5dc3"):
            raise ValueError("Incorrect GF1 zero-return companion")
    if code[filler:filler+1] != b"\x90" or any(code[p:p+7] != bytes.fromhex("5589e589ec5dc3") for p in tails):
        raise ValueError("Incorrect GF1 alignment or companion")


def operands(fragment, start, state, targets, code_fixups=None):
    result, fixups = [], []
    for binding in fragment.bindings:
        site, name = binding.offset, binding.symbol
        addend = int.from_bytes(fragment.data[site:site+4], "little", signed=True)
        if type(fragment) is Rel32Fragment or getattr(binding, "kind", "abs32") == "rel32":
            if name not in targets or addend or fragment.data[site-1] != 0xe8:
                raise ValueError("Invalid GF1 call target")
            value = targets[name] - (start + site + 4)
        elif name in (GF1_VOLUME_HANDLER, GF1_NOTE_HANDLER):
            # The initializer passes two absolute CODE pointers in EAX.
            # The following calls to the registration routines are relative.
            template, bindings, _ = GF1_MODULES[GF1_NOTE_INIT]
            if (code_fixups is None or type(fragment) is not Mixed32Fragment
                    or fragment.bindings != bindings or fragment.data != template
                    or site != (173 if name == GF1_VOLUME_HANDLER else 187)
                    or name not in targets or name in state):
                raise ValueError("Incorrect GF1 note callback operand")
            value = targets[name]
            code_fixups.append((start + site, value))
        elif name == GF1_VIBRATO_TICK:
            # Pass the callable entry, sixteen bytes beyond the phase table.
            # WLINK supplies exactly one absolute CODE operand for the installer.
            if (code_fixups is None or type(fragment) is not Mixed32Fragment or site != 10
                    or fragment.bindings != MUSIC_REGISTER_BINDINGS or fragment.data != MUSIC_REGISTER_TEMPLATE
                    or name not in targets or name in state):
                raise ValueError("Incorrect GF1 vibrato timer callback")
            value = targets[name]
            code_fixups.append((start + site, value))
        elif name == "lot7p_voice_startup_callback_":
            # The pointer passed in EAX to the callback installer is an
            # absolute CODE reference. The installer's own CALL is relative.
            if (code_fixups is None or type(fragment) is not Mixed32Fragment or site != 61
                    or fragment.bindings != VOICE_STARTUP_BINDINGS or fragment.data != VOICE_STARTUP_TEMPLATE
                    or name not in targets or name in state):
                raise ValueError("Incorrect GF1 DMA callback operand")
            value = targets[name]
            code_fixups.append((start + site, value))
        else:
            members = {"_lot7p_voice_slots": (0, 4), "_lot7p_voice_dma_state": (0, 1),
                       "_lot7p_voice_transfer": (0, 2, 4, 8, 12),
                       "_lot7p_voice_callback_words": range(0, 44, 4),
                       "_lot7p_layer_voices": (-2,), "_lot7p_note_voices": (0, 19),
                       "_lot7p_note_status": (0, 1), "_lot7p_note_channels": (0, 1, 2, 6, 10, 11, 14),
                       "_lot7p_gf1_scale_table": (0, 4, 508), "_lot7p_gf1_synth_volume": (-2, 0)}
            # 9.5b normalizes the patch, initializer and installer addends
            # into bindings. The 10.5 objects keep them in the code.
            if name == "_lot7p_note_channels" and binding.symbol_addend == 6:
                if site != 18 or fragment.data != NOTE_FIELD_TEMPLATE:
                    raise ValueError("Unexpected patch setter operand")
                addend = 6
            elif name == "_lot7p_voice_callback_words" and fragment.bindings == VOICE_INIT_BINDINGS:
                if addend or site not in range(8, 69, 6):
                    raise ValueError("Unexpected callback initializer operand")
                addend = 4 * ((site - 8) // 6)
            elif name == "_lot7p_voice_callback_words" and fragment.bindings in VOICE_CALLBACK_SLOTS.values():
                if addend:
                    raise ValueError("Duplicate callback slot addend")
                addend = binding.symbol_addend
            if (name not in state or addend not in members.get(name, (0,))
                    or addend != getattr(binding, "symbol_addend", 0)):
                raise ValueError("Invalid GF1 data operand")
            value = state[name] + addend
            fixups.append((start + site, value))
        result.append((site, name, value))
    return tuple(result), fixups
