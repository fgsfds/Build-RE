# Reconstructed noefgfmt module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_no_support_loaded_:
    push edx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25308
    {noimm8s} mov edx, 1
    call __fatal_runtime_error_
    pop edx
    ret
ps_module_end:
