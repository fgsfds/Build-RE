# Reconstructed aistuff.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitTimeSlot_:
    push ebx
    push edx
    xor eax, eax
    jmp aistuff_at_0010
aistuff_at_0006:
    xor ebx, ebx
    inc eax
    mov dword ptr [edx*4 + _TimeSlot], ebx
aistuff_at_0010:
    movsx edx, ax
    cmp edx, 0x10
    jl aistuff_at_0006
    pop edx
    pop ebx
    ret
GrabTimeSlot_:
    {noimm8s} mov eax, 0xffffffff
    ret
ps_module_end:
