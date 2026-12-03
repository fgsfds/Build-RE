; Watcom near-procedure init/fini layout, reconstructed from inirt386 consumers.
; The startup state byte is zero; walkers set it to two after calling a routine.
bits 32
org CODE_ORG

%macro near_record 2
    db 0, %1                       ; near procedure, priority
    dd %2                          ; relocated object-1 routine offset
%endmacro

initializers_begin:
    near_record 32, __Init_Argv_
    near_record 32, __clock_init_
    near_record 32, __setEFGfmt_
    near_record 1, __init_387_emulator
    near_record 2, __chk8087_
    near_record 32, __InitFiles_
    near_record 32, initialize_stack_selector
    near_record 32, __setenvp_
%if HAS_FDIV
    near_record 3, verify_pentium_fdiv_bug_
%endif

finalizers_begin:
    near_record 1, __fini_387_emulator
    db 0, 32
%if TERMINAL_HIGH_ZERO
    ; LE supplies one implicit high zero after the final stored payload byte.
    %if (__full_io_exit_ >> 24) != 0
        %error Terminal routine offset does not fit three stored bytes
    %endif
    dw __full_io_exit_ & 0xffff
    db (__full_io_exit_ >> 16) & 0xff
%else
    dd __full_io_exit_
%endif
finalizers_end:
%if TERMINAL_HIGH_ZERO == 0
    ; Minimal DWORD alignment after finalizers_end (___xibend) before chipd32_data.asm.
    times ((-($ - $$ + CODE_ORG)) & 3) db 0
%endif
