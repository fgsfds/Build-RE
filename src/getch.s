# Reconstructed getch module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
getch_:
    push edx
    xor edx, edx
    mov eax, dword ptr [__cbyte]
    mov dword ptr [__cbyte], edx
    test eax, eax
    jne getch_at_001b
    mov ah, 8
    int 0x21
    {noimm8s} and eax, 0xff
getch_at_001b:
    pop edx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
