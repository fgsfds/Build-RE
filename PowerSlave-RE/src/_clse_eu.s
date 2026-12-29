# Reconstructed _clse module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__close_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    mov ebx, eax
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
    test eax, eax
    jl _clse_at_0022
    mov eax, ecx
    xor edx, edx
    call __SetIOMode_
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
_clse_at_0022:
    {noimm8s} mov eax, 4
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
