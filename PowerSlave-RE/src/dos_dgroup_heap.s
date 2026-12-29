# PowerSlave-RE reconstruction of typed DOS DGROUP data.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP.md and DOS-DGROUP-NOTICE.txt.
# Source-family license: licenses/SYBASE-OPEN-WATCOM.txt (Sybase Open Watcom Public License 1.0).
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_heap_start
.set ps_module_end, dg_heap_end

.equ dg_heap_offset, CODE_ORG - 0x2620

.equ dg_errno_ok, 0
.equ dg_errno_einval, 9
.equ dg_errno_enoent, 1
.equ dg_errno_emfile, 11
.equ dg_errno_eacces, 6
.equ dg_errno_ebadf, 4
.equ dg_errno_enomem, 5
.equ dg_errno_e2big, 2
.equ dg_errno_enoexec, 3
.equ dg_errno_unknown, -1
.equ dg_errno_eexist, 7
.equ dg_errno_exdev, 8

dg_heap_start:
    # Load offset 0x295c.

dg_dos_error_success:
    .byte dg_errno_ok

dg_dos_error_invalid_function:
    .byte dg_errno_einval

dg_dos_error_file_absent:
    .byte dg_errno_enoent

dg_dos_error_path_absent:
    .byte dg_errno_enoent

dg_dos_error_too_many_handles:
    .byte dg_errno_emfile

dg_dos_error_access_denied:
    .byte dg_errno_eacces

dg_dos_error_invalid_handle:
    .byte dg_errno_ebadf

dg_dos_error_destroyed_memory_chain:
    .byte dg_errno_enomem

dg_dos_error_not_enough_memory:
    .byte dg_errno_enomem

dg_dos_error_invalid_memory_block:
    .byte dg_errno_enomem

dg_dos_error_invalid_environment:
    .byte dg_errno_e2big

dg_dos_error_invalid_format:
    .byte dg_errno_enoexec

dg_dos_error_invalid_access_code:
    .byte dg_errno_unknown

dg_dos_error_invalid_data:
    .byte dg_errno_unknown

dg_dos_error_file_exists_translation:
    .byte dg_errno_eexist

dg_dos_error_invalid_drive:
    .byte dg_errno_exdev

dg_dos_error_remove_current_directory:
    .byte dg_errno_eacces

dg_dos_error_different_device:
    .byte dg_errno_exdev

dg_dos_error_no_more_files:
    .byte dg_errno_enoent

dg_dos_error_unmapped:
    .byte dg_errno_unknown

dg_heap_first_region:
    .word 0

dg_heap_region_cursor:
    .word 0

dg_near_heap_length:
    .word 0

dg_near_heap_prev:
    .word 0

dg_near_heap_next:
    .word 0

dg_near_heap_rover:
    .word dg_heap_offset + (dg_near_heap_freehead - dg_heap_start)

dg_near_heap_largest_before_rover:
    .word 0

dg_near_heap_search_limit:
    .word 0xffff

dg_near_heap_allocation_count:
    .word 0

dg_near_heap_free_count:
    .word 0

dg_near_heap_freehead_length:
dg_near_heap_freehead:
    .word 0

dg_near_heap_freehead_prev:
    .word dg_heap_offset + (dg_near_heap_freehead - dg_heap_start)

dg_near_heap_freehead_next:
    .word dg_heap_offset + (dg_near_heap_freehead - dg_heap_start)

dg_heap_growth_minimum:
    .word 0x10

dg_saved_stack_segment:
    .word 0

dg_heap_end:
