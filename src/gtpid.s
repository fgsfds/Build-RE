# Reconstructed gtpid module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
getpid_:
    mov eax, dword ptr [__psp]
    ret
ps_module_end:
