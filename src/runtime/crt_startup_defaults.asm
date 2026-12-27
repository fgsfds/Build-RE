; Alignment after the static streams, CRT startup fields and FPE callback.
BITS 32
ORG 0x14465

null_fpe_handler equ 0x63414
code_base equ 0x10000

    times 0x40 db 0
    dd null_fpe_handler - code_base
    times 0x4f db 0             ; Timer state begins in timer_state.c.
