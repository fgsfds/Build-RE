# Reconstructed isdigit module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
isdigit_:
    mov al, byte ptr [eax + __IsTable + 1]
    and al, 0x20
    {noimm8s} and eax, 0xff
    ret
ps_module_end:
