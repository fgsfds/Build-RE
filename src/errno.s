# Reconstructed errno module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__get_errno_ptr_:
    {noimm8s} mov eax, OFFSET FLAT:_errno
    ret
__get_doserrno_ptr_:
    {noimm8s} mov eax, OFFSET FLAT:__doserrno
    ret
ps_module_end:
