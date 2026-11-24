# PowerSlave-RE reconstruction of typed DOS DGROUP data.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP.md and DOS-DGROUP-NOTICE.txt.
# Source-family license: licenses/SYBASE-OPEN-WATCOM.txt (Sybase Open Watcom Public License 1.0).
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_state_start
.set ps_module_end, dg_state_end

.equ dg_unused, 0
.equ dg_read, 1
.equ dg_write, 2
.equ dg_read_write, dg_read | dg_write

# 16-bit Watcom FILE: cursor, count, buffer base, flags, handle, capacity, pushback.
.macro dg_file cursor, count, base, flags, handle, capacity, pushback
    .word \cursor
    .word \count
    .word \base
    .word \flags
    .word \handle
    .word \capacity
    .word \pushback
.endm

dg_state_start:
    # Load offset 0x2810.

dg_environ_pointer:
    .word 0

dg_environment_storage_pointer:
    .word 0

dg_current_break:
    .word 0

dg_psp_segment:
    .word 0

dg_dos_version_major:
    .byte 0

dg_dos_version_minor:
    .byte 0

dg_dos_mode:
    .byte 0

dg_huge_pointer_shift:
    .byte 12

dg_stack_low:
    .word 0

dg_stack_top:
    .word 0

dg_console_character:
    .word 0

dg_spawned_child:
    .word 0

dg_no87_environment:
    .word 0

dg_get_overlay_stack:
    .word 0  # offset
    .word 0  # segment

dg_restore_overlay_stack:
    .word 0  # offset
    .word 0  # segment

dg_close_overlay_file:
    .word 0  # offset
    .word 0  # segment

dg_fpe_handler:
    .word 0  # offset
    .word 0  # segment

dg_command_line_pointer:
    .word 0  # offset
    .word 0  # segment

dg_program_name_pointer:
    .word 0  # offset
    .word 0  # segment

dg_stream_stdin:
    dg_file 0, 0, 0, dg_read, 0, 0, 0

dg_stream_stdout:
    dg_file 0, 0, 0, dg_write, 1, 0, 0

dg_stream_stderr:
    dg_file 0, 0, 0, dg_write, 2, 0, 0

dg_stream_stdaux:
    dg_file 0, 0, 0, dg_read_write, 3, 0, 0

dg_stream_stdprn:
    dg_file 0, 0, 0, dg_write, 4, 0, 0

dg_stream_unused_5:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_6:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_7:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_8:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_9:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_10:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_11:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_12:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_13:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_14:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_15:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_16:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_17:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_18:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_stream_unused_19:
    dg_file 0, 0, 0, dg_unused, 0, 0, 0

dg_state_end:
