# Reconstructed int386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
int386_:
    push ecx
    push esi
    sub esp, 0xc
    mov esi, eax
    mov eax, esp
    mov ecx, esp
    call segread_
    mov eax, esi
    call int386x_
    add esp, 0xc
    pop esi
    pop ecx
    ret
ps_module_end:
