# Reconstructed nmsize module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_msize_:
    mov eax, dword ptr [eax - 4]
    and al, 0xfe
    sub eax, 4
    ret
ps_module_end:
