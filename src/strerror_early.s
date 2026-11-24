# Reconstructed strerror module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strerror_:
    test eax, eax
    jl strerror_at_0009
    cmp eax, 0xf
    jle strerror_at_000f
strerror_at_0009:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25819
    ret
strerror_at_000f:
    mov eax, dword ptr [eax*4 + _sys_errlist]
    ret
ps_module_end:
