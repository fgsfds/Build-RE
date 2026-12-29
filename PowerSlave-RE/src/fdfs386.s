# Reconstructed fdfs386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__FDFS:
    push ebx
    {noimm8s} test edx, 0x7ff00000
    je fdfs386_at_0048
    sub ebx, ebx
    add eax, eax
    adc edx, edx
    rcr ebx, 1
    {noimm8s} add eax, 0x20000000
    adc edx, 0
    je fdfs386_at_003f
    {noimm8s} cmp edx, 0x8fe00000
    jae fdfs386_at_003f
    {noimm8s} cmp edx, 0x70200000
    jb fdfs386_at_0048
    {noimm8s} sub edx, 0x70000000
    add eax, eax
    adc edx, edx
    add eax, eax
    adc edx, edx
    or edx, ebx
    mov eax, edx
    pop ebx
    ret
fdfs386_at_003f:
    {noimm8s} mov eax, 0x7f800000
    or eax, ebx
    pop ebx
    ret
fdfs386_at_0048:
    sub eax, eax
    pop ebx
    ret
ps_module_end:
