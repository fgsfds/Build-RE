# PowerSlave-RE reconstruction of typed DOS DGROUP data.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP.md and DOS-DGROUP-NOTICE.txt.
# Source-family license: licenses/SYBASE-OPEN-WATCOM.txt (Sybase Open Watcom Public License 1.0).
# Modified 2026-11-25: historical argv reserved segment word; see DOS-RUNTIME-95-PROVENANCE.md.
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_pointers_start
.set ps_module_end, dg_pointers_end

dg_pointers_start:
    # Load offset 0x27e4.

dg_errno_pointer_ok:
    .word ds_offset_errno_ok_message

dg_errno_pointer_enoent:
    .word ds_offset_errno_enoent_message

dg_errno_pointer_e2big:
    .word ds_offset_errno_e2big_message

dg_errno_pointer_enoexec:
    .word ds_offset_errno_enoexec_message

dg_errno_pointer_ebadf:
    .word ds_offset_errno_ebadf_message

dg_errno_pointer_enomem:
    .word ds_offset_errno_enomem_message

dg_errno_pointer_eacces:
    .word ds_offset_errno_eacces_message

dg_errno_pointer_eexist:
    .word ds_offset_errno_eexist_message

dg_errno_pointer_exdev:
    .word ds_offset_errno_exdev_message

dg_errno_pointer_einval:
    .word ds_offset_errno_einval_message

dg_errno_pointer_enfile:
    .word ds_offset_errno_enfile_message

dg_errno_pointer_emfile:
    .word ds_offset_errno_emfile_message

dg_errno_pointer_enospc:
    .word ds_offset_errno_enospc_message

dg_errno_pointer_edom:
    .word ds_offset_errno_edom_message

dg_errno_pointer_erange:
    .word ds_offset_errno_erange_message

dg_errno_pointer_edeadlk:
    .word ds_offset_errno_edeadlk_message

dg_exit_hook_first:
    .word cs_offset_empty_exit_hook

dg_exit_hook_shared:
    .word cs_offset_empty_exit_hook

dg_exit_hook_final:
    .word cs_offset_empty_exit_hook

dg_argv_entry_count:
    .word 0

dg_argument_buffer_pointer:
    .word 0

dg_argument_buffer_reserved_segment:
    # Historical argcargv shares a four-byte argv allocation across models.
    # The small-model initializer uses its offset word only.
    .word 0

dg_pointers_end:
