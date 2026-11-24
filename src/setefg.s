# Reconstructed setefg module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__setEFGfmt_:
    push ebx
    push edx
    {noimm8s} mov edx, OFFSET FLAT:_EFG_Format_
    {noimm8s} mov ebx, OFFSET FLAT:__cnvs2d_
    mov dword ptr [___EFG_printf], edx
    mov dword ptr [___EFG_scanf], ebx
    pop edx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
