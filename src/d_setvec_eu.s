# Reconstructed d_setvec module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_dos_setvect_:
    push edx
    mov edx, ebx
    xor ebx, ebx
    mov bl, byte ptr [__Extender]
    cmp ebx, 2
    jl d_setvec_at_0023
    cmp ebx, 8
    jg d_setvec_at_0023
    push ds
    mov ds, ecx
    mov cl, al
    mov al, 4
    mov ah, 0x25
    int 0x21
    pop ds
    pop edx
    ret
d_setvec_at_0023:
    push ds
    mov ds, ecx
    mov ah, 0x25
    int 0x21
    pop ds
    pop edx
    ret
ps_module_end:
