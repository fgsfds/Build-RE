# Reconstructed stack386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
stackavail_:
    mov eax, esp
    sub eax, dword ptr [__STACKLOW]
    ret
ps_module_end:
