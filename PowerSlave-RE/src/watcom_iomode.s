# Reconstructed 2026-11-24 from the protected-mode iomode data contribution.
# Initializers follow Open Watcom v2 iomode.c at ea9d6d3f47b163555dc12174dd367316c18a168b.
# Copyright (c) 2017-2025 The Open Watcom Contributors. All Rights Reserved.
# Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
# See docs/DOS-DGROUP-NOTICE.txt and licenses/SYBASE-OPEN-WATCOM.txt.
.code32
.text
.globl ps_module_start, ps_module_end

.equ file_handle_count, 20
.equ standard_handle_count, 5
.equ file_read, 1
.equ file_write, 2
.equ file_read_write, file_read | file_write

ps_module_start:
___NFiles:
    .long file_handle_count

___init_mode:
stdin_mode:
    .long file_read
stdout_mode:
    .long file_write
stderr_mode:
    .long file_write
stdaux_mode:
    .long file_read_write
stdprn_mode:
    .long file_write
    .rept file_handle_count - standard_handle_count
        .long 0
    .endr

__iomode:
    .long CODE_ORG + (___init_mode - ps_module_start)
ps_module_end:
