"""WMAKE inputs for a source-only Watcom runtime and engine link, independent of game placement."""

from pathlib import Path
import hashlib
import re

from build_c import (LEGACY_TOOL_HASHES, RUNTIME_TOOL_HASHES, TOOL_HASHES, compiler_slot,
                     stage_compiler, check_diagnostics, run_dosbox)

ROOT = Path(__file__).resolve().parents[1]
NATIVE = {
    "WMAKE.EXE": "2d4c45ea2cea86f1fb9e601a3ec09e1d0c3fb797291ffd0e9e9d9664e47cc535",
    "WLINK.EXE": "a0f1162b3e68a80bdee2cf6d10db9b33235fb1f074146e3d0a08f928f4a1685c",
    "WLINK.LNK": "41698b441c9d5fed7f985077d95a919751b5a6fd640981335b3a6cbd22d46286",
    "WLSYSTEM.LNK": "98c3b63e490e53a3518da65fd5611d96ed731edec2ee27854f6bf20cd756b0e2",
    "WSTUB.EXE": "78e532cf0a7461b07e901779bdf2257bfb058a8ab3a416ed4edcbf66edd3ad18",
    "DOS4GW.EXE": "b8265123ac8a189637448618409ef3ecd2e9f3e1a47062c685a02240f688dec1",
    "WASM.EXE": "06c5bb2488d3b5f936d01c1006712ba618c8c802e1cecb8372db16d5e75adad8",
}

# DOS filenames and compiler options. No addresses, original image or placement tables.
UNITS = {
    "w105": ("-3r -mf -s -os", {
        "dmatab": "dma_channel_descriptors",
        "rngaddr": "random_state_address", "srand": "random_seed", "rand": "random_next",
        "erraddr": "errno_address", "dosaddr": "dos_error_address",
        "remove": "remove_file", "tempseed": "temp_name_seed",
        "absi": "absolute", "hex": "hex_digit", "upper": "ascii_uppercase",
        "zero": "runtime_zero_result", "empty": "empty_callback", "forward": "runtime_zero_forward",
    }),
    "w901": ("-4r -ms -fpc -s -or", {
        "caldelay": "calibrate_delay", "delay": "delay_milliseconds", "delayjmp": "delay_milliseconds_thunk",
        "itoa": "signed_integer_to_string", "utoa": "unsigned_integer_to_string",
        "ltoa": "signed_long_to_string", "ultoa": "unsigned_long_to_string",
        "fmtfixed": "format_fixed_point", "fputc": "write_stream_character",
        "fputs": "put_string", "fmtemit": "format_emit_byte",
        "strstr": "find_substring",
        "strhead": "runtime_strings", "strcpy": "string_copy", "strtail": "string_tail",
        "fillbyte": "fill_bytes", "fmtparse": "format_parse_specifier", "farlen": "far_string_length",
        "lower": "ascii_lowercase", "emit": "buffer_emit_byte",
        "stricmp": "compare_strings_ignore_case", "strnicmp": "compare_string_prefix_ignore_case",
        "strncpy": "copy_string_padded", "strget": "scan_string_read_byte",
        "strunget": "scan_string_unread_byte",
        "radix": "radix_value", "fmtupper": "format_uppercase",
        "badarg": "invalid_argument_error", "strto": "string_to_integer", "intwrap": "integer_wrappers",
        "atoi": "ascii_to_integer", "scanopt": "scan_parse_specifier",
        "fopen": "open_stream", "fsopen": "open_shared_stream", "opnstrm": "open_stream_handle",
        "newslot": "allocate_stream_slot", "getflags": "get_handle_flags", "filelen": "handle_length",
        "fread": "read_stream_items", "fgets": "read_stream_line", "fgetc": "read_stream_byte",
        "readtxt": "read_text_byte", "getbyte": "read_unbuffered_byte", "refill": "refill_stream",
        "fflush": "flush_stream", "flushall": "flush_streams_with_flags", "ftell": "tell_stream",
        "fseek": "seek_stream", "fclose": "close_stream", "closestr": "close_stream_internal",
        "tempname": "make_temp_name",
        "strmode": "initialize_stream_mode", "strbuf": "allocate_stream_buffer",
        "mode": "parse_stream_mode", "strslot": "release_stream_slot",
    }),
    "w901-386": ("-3r -ms -fpc -s -or", {
        "getenv": "find_environment_value", "buildarg": "build_command_arguments",
        "stdfiles": "initialize_standard_streams", "sopen": "open_shared_handle",
        "openfd": "open_handle",
        "setflags": "set_handle_flags", "rawmode": "set_handle_raw_mode", "doserr": "set_dos_error",
        "readfd": "read_handle", "rawread": "read_stream_handle", "rawwrite": "raw_write_handle",
        "seekfd": "seek_handle", "tellfd": "tell_handle", "closefd": "close_handle",
        "freopen": "reopen_stream", "dropfile": "delete_file", "closeall": "close_runtime_streams_from",
        "int386": "dos_interrupt", "int386x": "dos_interrupt_segments",
        "scanskip": "scan_skip_whitespace", "matherr": "math_errno",
        "readcon": "read_console_input", "conbyte": "read_console_byte",
        "conavail": "console_input_available", "getvect": "get_interrupt_vector",
        "heaptail": "heap_tail_size", "dpmialoc": "allocate_dpmi_region",
        "rtbrk": "runtime_break", "malloc": "allocate_memory", "free": "release_memory",
        "copybyte": "copy_bytes", "nomem": "heap_expand",
        "floatout": "copy_floating_result", "fmtexp": "format_exponent", "limit": "scan_read_limited",
        "scanhex": "scan_decode_hex_digit", "segread": "save_segment_registers", "isatty": "is_terminal", "splitarg": "parse_command_arguments",
    }),
    "w95": ("-3r -mf -s -ot -or", {
        "dmaerr": "dma_error_message", "dmacheck": "dma_validate_channel",
        "heapinit": "initialize_heap_growth", "gfdepth": "voice_critical_state",
        "inbyte": "read_port_byte",
        "outbyte": "write_port_byte", "outword": "write_port_word", "inword": "read_port_word",
    }),
    "w95-audio": ("-5r -mf -s -omaxnet", {
        "dmaports": "dma_ports",
        "llman": "audio_list", "miditrk": "midi_tracks", "mpu401": "mpu401",
    }),
    "w95-clip": ("-4r -mf -s -oa", {"cliptest": "clip_trace"}),
    "w95-engine": ("-4r -mf -s", {
        "tileoff": "tile_animation_offset", "crc": "packet_checksum",
        "timing": "timing_and_box_test", "intersct": "intersect_segments",
        "cansee": "can_see", "loadmap": "load_map",
        "inside": "point_in_sector", "adjacent": "neighbor_height",
        "animreg": "animation_register", "animstep": "animation_advance",
        "crcinit": "init_packet_checksum", "sprites": "sprite_lists",
        "drag": "drag_point", "sectinp": "sector_and_input",
        "artcache": "tile_cache", "engstate": "engine_state", "gfboots": "gf1_initializers",
        "angle": "angle_and_sqrt", "pltext": "draw_planar_text", "screen": "screen_text_and_projection",
        "vgaline": "draw_vga_line", "mapgrid": "draw_map_grid", "keys": "keyboard_axes",
        "vgamodes": "vga_modes", "remap": "remap_palette", "effect": "setup_effect_palette",
        "retrace": "measure_retrace", "vidcopy": "copy_display_buffer", "vesa": "set_vesa_mode",
        "dosmem": "dos_memory_and_interrupt", "ipxnodes": "ipx_nodes", "rstvec": "restore_serial_vectors",
        "netqueue": "ipx_and_serial_send", "sendpkt": "send_game_packet",
        "controls": "control_packets", "stopcom": "serial_shutdown",
        "window": "view_window", "span": "project_wall_span",
        "loadtile": "load_tile", "artinit": "initialize_art", "atlas": "draw_atlas_text",
        "drawnum": "draw_number", "tilecopy": "tile_copy", "readmap": "load_map_file",
        "sndchan": "start_sample_channel", "sndload": "load_sample_file",
        "snddma": "audio_dma", "sndmix": "mix_audio_samples",
    }),
    "w95-frame": ("-3r -mf -s -ot -or -of+", {
        "patchsek": "patch_file_seek",
        "half": "voice_support_35a80", "midi": "music_operation_316c4",
        "vecget": "runtime_vector_get", "tmroff": "music_operation_320a8",
        "tmron": "register_music_callback",
        "gfdma1": "voice_support_35c70", "gfdma2": "voice_support_35c94",
        "gfinit": "initialize_voice_callbacks", "gfidle": "voice_is_idle",
        "gfslots9": "gf1_callbacks", "gfflags": "voice_operation_30140",
        "gfpatch": "music_operation_33940",
        "gfrblock": "voice_read_block", "gfwblock": "voice_write_block", "gffree": "release_voice",
        "callback": "set_voice_callback", "altcb": "set_voice_callback_alternate",
    }),
    "w95-frame4": ("-4r -mf -s -ot -or -of+", {
        "gfdinit": "voice_support_35cbc",
        "gfread": "voice_read", "gfwrite": "voice_write", "gfprio": "add_voice_priority",
    }),
    "w105-gf1": ("-5r -mf -s -of+ -otexan", {
        "gfiface": "set_voice_interface",
        "gf1detct": "gf1_detect_card", "gf1pack": "make_physical_address",
        "gfdma": "gf1_dma", "gfstop": "stop_voice_dma", "gfpic": "acknowledge_pic",
        "gfxsetup": "start_dram_transfer", "gfxnext": "voice_startup_callback",
        "gfclear": "clear_voice_interrupts", "gfctrl": "update_voice_control",
        "gfmidi": "process_midi_interrupt", "gfpoll": "poll_voice_irq", "gftimers": "gf1_timers",
        "gfxfer": "transfer_voice_data", "gfaddr": "gf1_set_address", "gfaddrs": "write_voice_addresses",
        "gfstart": "start_voice", "gfsetpan": "gf1_set_pan", "gfpan": "pan_voice",
        "gfavol": "apply_volume", "gfvol": "set_voice_volume",
        "gfwave": "gf1_update_waveform", "gffreq": "update_frequency",
        "gfrate": "set_voice_frequency", "gfhalt": "stop_voice",
        "gfvcalc": "calculate_vibrato", "gfchange": "change_voice_volume",
        "gfvolirq": "note_volume_handler",
        "gfcalc": "calculate_frequency", "gfnstop": "stop_note_voice", "gfnirq": "note_voice_handler",
    }),
    "w105-gf1-loop": ("-5r -mf -s -of+ -ot -or", {
        "gfmem": "gf1_memory", "gfunload": "unload_patch",
        "gfslots": "gf1_voice_init", "gfreset": "reset_voice_card", "gfntinit": "gf1_note_init",
        "gfdsp": "process_interrupt", "gfwait": "wait_voice_dma", "gfup": "upload_voice_data",
        "gfrdown": "ramp_down_voices", "gfsplit": "split_stereo", "gfbuf": "reset_voice_buffers",
        "gfncheck": "note_voice_active", "gfnstat": "note_active", "gfnwait": "wait_note_voice",
        "gfbal": "set_channel_balance", "gftcalc": "calculate_tremolo",
        "gfsil": "silence_patch_notes",
        "gfmbend": "midi_pitch_bend", "gfvset": "set_vibrato",
        "gfchan": "change_channel_volume", "gfsynth": "change_synth_volume",
        "gfvib": "do_note_vibrato", "gfbend": "channel_pitch_bend", "gfscale": "scaled_frequency",
        "gfnoff": "stop_note", "gfdrop": "forget_patch", "gfmute": "silence_channel",
    }),
    "w901-loop": ("-4r -ms -fpc -s -or -ol", {
        "fmthex": "format_hex_field", "growheap": "heap_retry_allocation", "setenvp": "copy_environment",
    }),
    "w95-loops": ("-4r -mf -s -ot -or -ol", {
        "checkopt": "has_command_line_option", "getopt": "command_line_option_value",
    }),
}
HEADERS = ("sigtostr.h", "utostr.h", "heapreg.h", "dpmireg.h", "dosheap.h", "dosregs.h", "doswrite.h", "floatfmt.h", "fmtstate.h", "formatcb.h", "scanctx.h", "maptypes.h", "animlist.h",
           "artio.h", "dsp.h", "gameaud.h", "mapio.h", "netnodes.h", "vectors.h", "serial.h", "ipxbuf.h",
           "stream.h", "strglob.h", "engtabs.h", "palettes.h", "sprlist.h", "tileart.h", "voiceio.h", "voiceirq.h", "gfslots.h", "gf1irq.h", "gf1xfer.h", "gf1card.h", "gf1drv.h", "gfvoice.h", "gf1note.h", "gfscan.h")
ASSEMBLY = {
    "dosgtime": ("get_dos_date", "get_dos_time"),
    "idigits": ("_lot7p_integer_digits",), "ldigits": ("_lot7p_long_digits",),
    "memalloc": ("__MemAllocator", "__MemFree"),
    "chp": ("__CHP",), "ini87386": ("__init_80x87",),
    "amodf": ("lot7p_split_fraction_", "lot7p_digits_to_double_", "lot7p_normalize_binary64_"),
    "intdec": ("lot7p_digit_count_", "lot7p_round_integer_", "lot7p_digits_string_", "lot7p_get_powers_"),
    "rtfill": ("fill_pattern", "fill_pattern_dwords", "lot7p_fill_pattern_"),
    "rtcmp": ("compare_strings_words",),
    "int386xa": ("lot7p_execute_interrupt_", "lot7p_execute_extended_interrupt_",
                 "interrupt_stubs", "interrupt_breakpoint"),
    "restregs": ("lot7p_return_six_", "lot7p_return_five_",
                 "lot7p_return_screen_text_", "lot7p_return_palette_", "lot7p_return_grid_",
                 "lot7p_return_map_", "lot7p_return_text_", "lot7p_return_node_", "lot7p_return_vesa_",
                 "lot7p_disable_interrupts_", "lot7p_enable_interrupts_", "lot7p_return_trace_",
                 "lot7p_return_nudge_", "lot7p_return_span_", "lot7p_return_visibility_"),
    "wallret": ("lot7p_return_wall_",), "sampret": ("lot7p_channel_return_",),
    "gfports": ("lot7p_voice_io_delay_", "lot7p_rebase_voice_ports_"),
    "gfenter": ("lot7p_try_enter_voice_",),
    "gfleave": ("lot7p_leave_voice_critical_",),
    "gfdram": ("lot7p_test_voice_memory_",),
}
MODULE_INCLUDES = {
    "dosgtime": ("dosdate", "dostime"),
    "idigits": ("digits",), "ldigits": ("digits",),
    "int386xa": ("intcall", "intregs", "intrcall", "intrregs", "intslot"),
    "restregs": ("restregs", "textret", "palret", "gridret", "intoff", "inton", "nudgeend"),
    "memalloc": ("alloc386", "free386"),
    "gfports": ("gfdelay", "gfports"),
    "amodf": ("modf386", "zbuf386"), "intdec": ("i64ts386", "powers"),
}
VECTOR_MACRO = """vector_four macro v
    int v
    ret
    int v + 1
    ret
    int v + 2
    ret
    int v + 3
    ret
endm
vector_row macro v
    vector_four v
    vector_four v + 4
    vector_four v + 8
    vector_four v + 12
endm
"""


def text(path, value):
    path.write_text(value, encoding="ascii", newline="\r\n")


def stage(directory, config):
    directory.mkdir(parents=True, exist_ok=False)
    binw = directory / "BINW"
    binw.mkdir()
    for name, expected in NATIVE.items():
        data = (config["native"] / "BINW" / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Unqualified Watcom 10.5 link tool {name}")
        (binw / name).write_bytes(data)
    default = {k: v for k, v in TOOL_HASHES.items() if k != "dosbox.exe"}
    stage_compiler(config["wcc386"], default, directory / "w105")
    stage_compiler(config["wcc386_901"], RUNTIME_TOOL_HASHES, directory / "w901")
    stage_compiler(config["wcc386_95b"], LEGACY_TOOL_HASHES, directory / "w95")
    for header in HEADERS:
        (directory / header).write_bytes((ROOT / "src/c" / header).read_bytes())
    for name in ("hpstate.asm", "gfstate.asm", "rtstate.asm", "iostate.asm"):
        (directory / name).write_bytes((ROOT / "src/conventional" / name).read_bytes())
    for name in ("gfdmatab.inc", "ctype.inc", "dosmap.inc", "ioslots.inc"):
        (directory / name).write_bytes((ROOT / "src/game" / name).read_bytes())
    objects = ["hpstate.obj", "gfstate.obj", "rtstate.obj", "iostate.obj"]
    rules = ["hpstate.obj : hpstate.asm", "    wasm -q hpstate.asm",
             "gfstate.obj : gfstate.asm gfdmatab.inc", "    wasm -q gfstate.asm",
             "rtstate.obj : rtstate.asm ctype.inc", "    wasm -q rtstate.asm",
             "iostate.obj : iostate.asm dosmap.inc ioslots.inc", "    wasm -q iostate.asm"]
    for module, publics in ASSEMBLY.items():
        parts = [f"{part}.inc" for part in MODULE_INCLUDES.get(module, (module,))]
        for include in parts:
            (directory / include).write_bytes((ROOT / "src/game" / include).read_bytes())
        includes = "\n".join("include " + part for part in parts)
        if module == "restregs":
            # Share the exact register restores and interrupt gates. The
            # original callers own these bytes. The trial takes no credit.
            includes = """include restregs.inc
lot7p_return_map_:
lot7p_return_trace_:
    include textret.inc
    include palret.inc
lot7p_return_text_:
    include gridret.inc
lot7p_return_node_:
    add esp, 4
    jmp short lot7p_return_six_
lot7p_return_vesa_:
    add esp, 28h
    jmp short lot7p_return_five_
lot7p_disable_interrupts_:
    include intoff.inc
lot7p_enable_interrupts_:
    include inton.inc
lot7p_return_nudge_:
    include nudgeend.inc
lot7p_return_span_:
    add esp, 24h
    jmp short lot7p_return_palette_
lot7p_return_visibility_:
    pop ebp
    pop edi
    pop esi
    ret 16"""
        # WLINK can place these exits together. The exact game jumps from
        # the EBP restore at the end of initialize_art to the serial exit.
        prefix = {"idigits": "_lot7p_integer_digits:\n", "ldigits": "_lot7p_long_digits:\n",
                  "rtfill": "lot7p_fill_pattern_:\n",
                  "int386xa": VECTOR_MACRO, "restregs": "lot7p_return_six_:\n    pop ebp\n"}.get(module, "")
        floating = ".387\n" if module in ("chp", "ini87386") else ""
        declarations = {"gfports": "extrn _lot7p_voice_ports:word\n",
                        "gfdram": "extrn lot7p_voice_read_:near\nextrn lot7p_voice_write_:near\n",
                        "gfenter": "extrn _lot7p_voice_critical_depth:word\n"
                                   "extrn lot7p_increment_voice_critical_depth_:near\n",
                        "gfleave": "extrn _lot7p_voice_critical_depth:word\n"
                                   "extrn _lot7p_voice_pending_flags:word\n"
                                   "extrn lot7p_process_interrupt_:near\n"}.get(module, "")
        # A single PUBLIC line can exceed the DOS assembler's line buffer.
        exports = "\n".join(f"public {name}" for name in publics)
        text(directory / f"{module}.asm", f""".386
{floating}.model flat
{declarations}_TEXT segment para public use32 'CODE'
{exports}
{prefix}{includes}
_TEXT ends
end
""")
        objects.append(f"{module}.obj")
        rules.extend([f"{module}.obj : {module}.asm {' '.join(parts)}", f"    wasm -q {module}.asm"])
    for profile, (flags, sources) in UNITS.items():
        tool = profile.split("-")[0]
        for name, unit in sources.items():
            (directory / f"{name}.c").write_bytes((ROOT / f"src/c/{unit}.c").read_bytes())
            obj = f"{name}.obj"
            objects.append(obj)
            rules.extend([f"{obj} : {name}.c", f"    copy {name}.c LEAF.C",
                          f"    {tool}\\binw\\wcc386.exe LEAF.C {flags} -fo={obj} >{name}.log"])
    text(directory / "start.asm", """.386
.model flat
.stack 4096
.code
public trial_start
trial_start:
    mov eax, 4c00h
    int 21h
end trial_start
""")
    text(directory / "makefile", "trial.exe : start.obj &\n    " + " &\n    ".join(objects) +
         "\n    wlink @trial.rsp\nstart.obj : start.asm\n    wasm -q start.asm\n" +
         "\n".join(rules) + "\n")
    text(directory / "trial.rsp", "system dos4g\nname trial.exe\noption map=trial.map\n"
         "option verbose\noption nodefaultlibs\nfile start.obj\n" +
         "".join(f"file {name}\n" for name in objects))
    text(directory / "build.bat", r"""@echo off
set WATCOM=C:
set PATH=C:\BINW;C:\w105\BINW;C:\w901\BINW;C:\w95\BINW;Z:\
wmake -h >build.log
if errorlevel 1 goto end
echo OK>done.txt
:end
exit
""")


def link(directory, config):
    stage(directory, config)
    dosbox = config["dosbox"]
    if hashlib.sha256(dosbox.read_bytes()).hexdigest() != TOOL_HASHES["dosbox.exe"]:
        raise ValueError("Unqualified DOSBox Staging")
    with compiler_slot(dosbox):
        run_dosbox(dosbox, directory, timeout=180)
    marker, log = directory / "DONE.TXT", directory / "BUILD.LOG"
    if not marker.exists() or marker.read_text(encoding="ascii").strip() != "OK":
        raise ValueError(f"WMAKE failed, inspect {log}")
    diagnostics = log.read_text(encoding="ascii")
    if ("WATCOM Linker Version 10.5" not in diagnostics or
            re.search(r"(?im)^(?:fatal )?(?:warning|error)\b", diagnostics)):
        raise ValueError(f"Unexpected WLINK diagnostics, inspect {log}")
    for _, sources in UNITS.values():
        for unit in sources:
            check_diagnostics(directory / (unit.upper() + ".LOG"))
