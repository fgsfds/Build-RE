# Reconstructed inp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
inp_:
    push edx
    mov edx, eax
    sub eax, eax
    in al, dx
    pop edx
    ret
ps_module_end:
