# Reconstructed kbhit module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
kbhit_:
    cmp dword ptr [__cbyte], 0
    je kbhit_at_000f
    {noimm8s} mov eax, 1
    ret
kbhit_at_000f:
    mov ah, 0xb
    int 0x21
    movsx eax, al
    ret
ps_module_end:
