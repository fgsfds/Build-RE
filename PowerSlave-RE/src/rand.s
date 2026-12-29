# Reconstructed rand module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
initrandnext_:
    {noimm8s} mov eax, OFFSET FLAT:_next
    ret
rand_:
    push edx
    call initrandnext_
    test eax, eax
    je rand_at_0028
    {noimm8s} imul edx, dword ptr [eax], 0x41c64e6d
    {noimm8s} add edx, 0x3039
    mov dword ptr [eax], edx
    mov eax, edx
    shr eax, 0x10
    {noimm8s} and eax, 0x7fff
rand_at_0028:
    pop edx
    ret
srand_:
    push edx
    mov edx, eax
    call initrandnext_
    test eax, eax
    je rand_at_0038
    mov dword ptr [eax], edx
rand_at_0038:
    pop edx
    ret
ps_module_end:
