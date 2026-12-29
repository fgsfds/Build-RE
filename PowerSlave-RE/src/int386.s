# Reconstructed int386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
int386_:
    push ecx
    sub esp, 0xc
    mov ecx, eax
    mov eax, esp
    call segread_
    mov eax, ecx
    mov ecx, esp
    call int386x_
    add esp, 0xc
    pop ecx
    ret
ps_module_end:
