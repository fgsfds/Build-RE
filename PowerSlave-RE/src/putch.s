# Reconstructed putch module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
putch_:
    push ebx
    push edx
    mov ebx, eax
    mov ah, 6
    mov edx, ebx
    int 0x21
    mov eax, ebx
    pop edx
    pop ebx
    ret
ps_module_end:
