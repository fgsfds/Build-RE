# Reconstructed cinit module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__CommonInit_:
    {noimm8s} mov dword ptr [__amblksiz], 0x8000
    ret
ps_module_end:
