# Reconstructed isatt module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
isatty_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    mov al, 0
    mov ah, 0x44
    int 0x21
    rcl edx, 1
    ror edx, 1
    test dl, 0x80
    setne al
    {noimm8s} and eax, 0xff
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
