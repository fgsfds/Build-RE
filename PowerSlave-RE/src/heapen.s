# Reconstructed heapen module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_heapenable_:
    push edx
    mov edx, eax
    mov eax, dword ptr [___heap_enabled]
    mov dword ptr [___heap_enabled], edx
    pop edx
    ret
ps_module_end:
