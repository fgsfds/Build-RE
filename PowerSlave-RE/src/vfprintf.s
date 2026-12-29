# Reconstructed vfprintf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
vfprintf_:
    {disp32} jmp __fprtf_
ps_module_end:
