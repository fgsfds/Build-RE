# Reconstructed set386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
memset_:
    push eax
    push ecx
    mov dh, dl
    shl edx, 8
    mov dl, dh
    shl edx, 8
    mov dl, dh
    mov ecx, ebx
    call __STOSB
    pop ecx
    pop eax
    ret
ps_module_end:
