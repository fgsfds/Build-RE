# Reconstructed segread module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
segread_:
    push edx
    mov edx, eax
    mov eax, cs
    mov word ptr [edx + 2], ax
    mov eax, ds
    mov word ptr [edx + 6], ax
    mov eax, es
    mov word ptr [edx], ax
    mov eax, ss
    mov word ptr [edx + 4], ax
    mov eax, fs
    mov word ptr [edx + 8], ax
    mov eax, gs
    mov word ptr [edx + 0xa], ax
    pop edx
    ret
ps_module_end:
