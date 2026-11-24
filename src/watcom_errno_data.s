# Reconstructed 2026-11-24 from the historical Watcom strerror contribution.
# Declaration comparison (c) 2017-2025 The Open Watcom Contributors, and
# portions copyright (c) 1983-2002 Sybase, Inc. See licenses/SYBASE-OPEN-WATCOM.txt.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
_sys_nerr:
    .long 15  # Inclusive highest index.
_sys_errlist:
    .long errno_ok_message
    .long errno_enoent_message
    .long errno_e2big_message
    .long errno_enoexec_message
    .long errno_ebadf_message
    .long errno_enomem_message
    .long errno_eacces_message
    .long errno_eexist_message
    .long errno_exdev_message
    .long errno_einval_message
    .long errno_enfile_message
    .long errno_emfile_message
    .long errno_enospc_message
    .long errno_edom_message
    .long errno_erange_message
    .long errno_edeadlk_message
ps_module_end:
