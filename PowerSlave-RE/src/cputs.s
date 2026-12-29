# Reconstructed cputs module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
cputs_:
    push edx
    mov edx, eax
cputs_at_0003:
    xor eax, eax
    mov al, byte ptr [edx]
    inc edx
    test eax, eax
    je cputs_at_0013
    call putch_
    jmp cputs_at_0003
cputs_at_0013:
    pop edx
    ret
ps_module_end:
