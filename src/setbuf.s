# Reconstructed setbuf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
setbuf_:
    push ebx
    push ecx
    {noimm8s} mov ebx, 0x100
    test edx, edx
    jne setbuf_at_0010
    {noimm8s} mov ebx, 0x400
setbuf_at_0010:
    {noimm8s} mov ecx, 0x1000
    call setvbuf_
    pop ecx
    pop ebx
    ret
ps_module_end:
