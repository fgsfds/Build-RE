# PowerSlave-RE reconstruction of typed DOS DGROUP data.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP.md and DOS-DGROUP-NOTICE.txt.
# Source-family license: licenses/SYBASE-OPEN-WATCOM.txt (Sybase Open Watcom Public License 1.0).
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_strings_start
.set ps_module_end, dg_strings_end

.equ dg_strings_offset, CODE_ORG - 0x2620

.equ dg_null_sentinel_word, 0x0101

dg_strings_start:
    # Load offset 0x2620.

dg_watcom_null_area:
    .rept 16
        .word dg_null_sentinel_word
    .endr

dg_watcom_null_character:
    .word 0

dg_dos4gpath_variable:
    .asciz "DOS4GPATH"

dg_path_variable:
    .asciz "PATH"

dg_exe_suffix:
    .asciz ".exe"

dg_dos4gw_filename:
    .asciz "dos4gw.exe"

dg_exec_error_text:
    .asciz "Stub exec failed:"

dg_errno_string_contribution_alignment:
    .zero 1

dg_errno_ok_message:
    .asciz "Error 0"

dg_errno_enoent_message:
    .asciz "No such file or directory"

dg_errno_e2big_message:
    .asciz "Argument list too big"

dg_errno_enoexec_message:
    .asciz "Exec format error"

dg_errno_ebadf_message:
    .asciz "Bad file number"

dg_errno_enomem_message:
    .asciz "Not enough memory"

dg_errno_eacces_message:
    .asciz "Permission denied"

dg_errno_eexist_message:
    .asciz "File exists"

dg_errno_exdev_message:
    .asciz "Cross-device link"

dg_errno_einval_message:
    .asciz "Invalid argument"

dg_errno_enfile_message:
    .asciz "File table overflow"

dg_errno_emfile_message:
    .asciz "Too many open files"

dg_errno_enospc_message:
    .asciz "No space left on device"

dg_errno_edom_message:
    .asciz "Argument too large"

dg_errno_erange_message:
    .asciz "Result too large"

dg_errno_edeadlk_message:
    .asciz "Resource deadlock would occur"

dg_unknown_errno_text:
    .asciz "unknown error"

dg_exec_search_contribution_alignment:
    .zero 1

dg_exec_path_variable:
    .asciz "PATH"

dg_exec_extension_contribution_alignment:
    .zero 1

dg_exec_com_suffix:
    .asciz ".com"

dg_exec_exe_suffix:
    .asciz ".exe"

dg_exec_memory_error:
    .asciz "Not enough memory on exec\r\n"

dg_path_variables_first:
    .word dg_strings_offset + (dg_dos4gpath_variable - dg_strings_start)

dg_path_variables_second:
    .word dg_strings_offset + (dg_path_variable - dg_strings_start)

dg_strings_end:
