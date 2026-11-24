# Reconstructed gtche module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
getche_:
    push edx
    xor edx, edx
    mov eax, dword ptr [__cbyte]
    mov dword ptr [__cbyte], edx
    test eax, eax
    jne gtche_at_001b
    mov ah, 1
    int 0x21
    {noimm8s} and eax, 0xff
gtche_at_001b:
    pop edx
    ret
ps_module_end:
