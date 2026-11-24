# Reconstructed outp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
outp_:
    push ebx
    mov ebx, eax
    mov al, dl
    mov edx, ebx
    out dx, al
    pop ebx
    ret
ps_module_end:
