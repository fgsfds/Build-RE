# Reconstructed log87e module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__log87_err_:
    push ebp
    mov ebp, esp
    push eax
    push ebx
    push edx
    mov eax, dword ptr [ebp + 0x10]
    and eax, 0x1f
    cmp eax, 8
    je log87e_at_0029
    mov edx, dword ptr [ebp + 0xc]
    mov ebx, dword ptr [ebp + 8]
    {noimm8s} test edx, 0x7fffffff
    jne log87e_at_0029
    test ebx, ebx
    jne log87e_at_0029
    {noimm8s} or ax, 0x1080
    jmp log87e_at_002d
log87e_at_0029:
    {noimm8s} or ax, 0x1040
log87e_at_002d:
    lea edx, [ebp + 8]
    call __math1err_
    pop edx
    pop ebx
    pop eax
    pop ebp
    {noimm8s} ret 0xc
ps_module_end:
