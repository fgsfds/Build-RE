# PowerSlave-RE reconstruction of typed DOS DGROUP data.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP.md and DOS-DGROUP-NOTICE.txt.
# Source-family license: licenses/SYBASE-OPEN-WATCOM.txt (Sybase Open Watcom Public License 1.0).
# Modified 2026-11-25: ___p_overlay declaration; see DOS-RUNTIME-95-PROVENANCE.md.
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_exec_start
.set ps_module_end, dg_exec_end

.equ dg_exec_offset, CODE_ORG - 0x2620

.equ dg_unused, 0
.equ dg_read, 1
.equ dg_write, 2
.equ dg_read_write, dg_read | dg_write

.equ dg_near_call, 0
.equ dg_argv_priority, 1
.equ dg_library_priority, 32

# XI/YI record: call kind byte, priority byte, CS-relative word and segment word.
.macro dg_near_priority_record priority, target
    .byte dg_near_call
    .byte \priority
    .word \target
    .word 0  # near records carry no segment
.endm

dg_exec_start:
    # Load offset 0x298e. Historical ___p_overlay declaration precedes EXEC.

dg_overlay_execution_mode:
    .word 2

dg_exec_reservation_paragraphs:
    .word 0x13

dg_exec_jump_pointer:
    .word 0  # offset
    .word 0  # segment

dg_exec_parameter_size:
    .word 0

dg_exec_routine_pointer:
    .word 0

dg_heap_enabled:
    .word 0x1

dg_creation_permission_mask:
    .word 0

dg_handle_limit:
    .word 0x14

dg_handle_mode_0:
dg_handle_modes:
    .word dg_read

dg_handle_mode_1:
    .word dg_write

dg_handle_mode_2:
    .word dg_write

dg_handle_mode_3:
    .word dg_read_write

dg_handle_mode_4:
    .word dg_write

dg_handle_mode_5:
    .word dg_unused

dg_handle_mode_6:
    .word dg_unused

dg_handle_mode_7:
    .word dg_unused

dg_handle_mode_8:
    .word dg_unused

dg_handle_mode_9:
    .word dg_unused

dg_handle_mode_10:
    .word dg_unused

dg_handle_mode_11:
    .word dg_unused

dg_handle_mode_12:
    .word dg_unused

dg_handle_mode_13:
    .word dg_unused

dg_handle_mode_14:
    .word dg_unused

dg_handle_mode_15:
    .word dg_unused

dg_handle_mode_16:
    .word dg_unused

dg_handle_mode_17:
    .word dg_unused

dg_handle_mode_18:
    .word dg_unused

dg_handle_mode_19:
    .word dg_unused

dg_handle_mode_pointer:
    .word dg_exec_offset + (dg_handle_modes - dg_exec_start)

dg_init_initialize_argv:
    dg_near_priority_record dg_argv_priority, cs_offset_initialize_argv

dg_init_initialize_environment:
    dg_near_priority_record dg_library_priority, cs_offset_initialize_environment

dg_init_initialize_streams:
    dg_near_priority_record dg_library_priority, cs_offset_initialize_streams

dg_init_initialize_stack_segment:
    dg_near_priority_record dg_library_priority, cs_offset_initialize_stack_segment

dg_init_initialize_exec_pointer:
    dg_near_priority_record dg_library_priority, cs_offset_initialize_exec_pointer

dg_fini_finalize_streams:
    dg_near_priority_record dg_library_priority, cs_offset_finalize_streams

dg_exec_end:
