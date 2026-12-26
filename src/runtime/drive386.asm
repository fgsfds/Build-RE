; DOS numbers drives from zero. The runtime numbers drives from one.
bits 32

segment _TEXT public use32 class=CODE align=2
global _dos_getdrive_, _dos_setdrive_

_dos_getdrive_:
    push ebx
    mov ebx, eax
    sub eax, eax
    mov ah, 0x19
    int 0x21
    inc ax
    mov ah, 0
    mov [ebx], eax
    sub ax, ax
    pop ebx
    ret

_dos_setdrive_:
    push ebx
    mov ebx, edx
    mov edx, eax
    dec edx
    sub eax, eax
    mov ah, 0x0e
    int 0x21
    mov ah, 0
    mov [ebx], eax
    sub eax, eax
    pop ebx
    ret

segment _DATA public use32 class=DATA align=2
