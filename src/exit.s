# Reconstructed exit module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__null_int23_exit_:
    ret
exit_:
    push edx
    mov edx, eax
    call dword ptr [___atexit]
    call dword ptr [___int23_exit]
    mov eax, edx
    call _exit_
    pop edx
    ret
_exit_:
    push edx
    mov edx, eax
    call dword ptr [___int23_exit]
    call dword ptr [___FPE_handler_exit]
    mov eax, edx
    {disp32} jmp __exit_
ps_module_end:
