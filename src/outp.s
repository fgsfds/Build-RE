# Reconstructed outp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
outp_:
    push ebx
    push ecx
    mov ebx, eax
    mov ecx, edx
    mov edx, eax
    mov al, cl
    out dx, al
    pop ecx
    pop ebx
    ret
ps_module_end:
