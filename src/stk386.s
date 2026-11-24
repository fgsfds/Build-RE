# Reconstructed stk386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__CHK:
    xchg dword ptr [esp + 4], eax
    call __STK
    mov eax, dword ptr [esp + 4]
    {noimm8s} ret 4
__GRO:
    {noimm8s} ret 4
__STK:
    cmp eax, esp
    jae stk386_at_0024
    sub eax, esp
    neg eax
    cmp eax, dword ptr [__STACKLOW]
    jbe stk386_at_0024
    ret
stk386_at_0024:
    mov ax, ss
    cmp ax, word ptr [__iomode + 4]
    je __STKOVERFLOW_
    ret
__STKOVERFLOW_:
    {noimm8s} mov eax, OFFSET FLAT:__iomode + 6
    {noimm8s} mov edx, 1
    call __fatal_runtime_error_
ps_module_end:
