# Reconstructed abort module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
abort_:
    call dword ptr [___abort]
__terminate_:
    push edx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25836
    {noimm8s} mov edx, 0xff
    call __fatal_runtime_error_
    pop edx
    ret
ps_module_end:
