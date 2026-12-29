# Reconstructed gtime386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_dos_getdate_:
    push edx
    push ecx
    push ebx
    mov ebx, eax
    mov ah, 0x2a
    int 0x21
    mov word ptr [ebx + 2], cx
    mov byte ptr [ebx + 1], dh
    mov byte ptr [ebx], dl
    mov byte ptr [ebx + 4], al
    sub eax, eax
    pop ebx
    pop ecx
    pop edx
    ret
_dos_gettime_:
    push edx
    push ecx
    push ebx
    mov ebx, eax
    mov ah, 0x2c
    int 0x21
    mov byte ptr [ebx], ch
    mov byte ptr [ebx + 1], cl
    mov byte ptr [ebx + 2], dh
    mov byte ptr [ebx + 3], dl
    sub eax, eax
    pop ebx
    pop ecx
    pop edx
    ret
ps_module_end:
