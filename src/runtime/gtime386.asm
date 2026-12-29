; Watcom 10.5 DOS date and time. Adapted from PowerSlave-RE 17bb5665.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global _dos_getdate_, _dos_gettime_

segment _TEXT
_dos_getdate_:
    push edx
    push ecx
    push ebx
    mov ebx, eax
    mov ah, 0x2a
    int 0x21
    mov word [ebx + 2], cx
    mov byte [ebx + 1], dh
    mov byte [ebx], dl
    mov byte [ebx + 4], al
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
    mov byte [ebx], ch
    mov byte [ebx + 1], cl
    mov byte [ebx + 2], dh
    mov byte [ebx + 3], dl
    sub eax, eax
    pop ebx
    pop ecx
    pop edx
    ret
