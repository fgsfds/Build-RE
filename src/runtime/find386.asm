; Watcom 10.5 DOS file searches, adapted from Fate-RE 59df3ddd.
bits 32
extern __doserror_
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=4
group DGROUP _DATA
extern __Extender:wrt DGROUP
global _dos_findfirst_, _dos_findnext_, _dos_findclose_

; DOS search results use the 43-byte disk transfer area.
DTA_SIZE equ 43
X_INTEL equ 9

segment _TEXT
; EAX names the pattern, EDX holds attributes, EBX points to the search record.
_dos_findfirst_:
    push ecx
    push eax
    push edx
    mov edx,ebx
    mov ah,1ah
    int 21h
    pop ecx
    pop edx
    mov ah,4eh
    int 21h
    call __doserror_
    mov edx,ebx
    call read_dta
    pop ecx
    ret

_dos_findnext_:
    push edx
    mov edx,eax
    mov ah,1ah
    int 21h
    call write_dta
    mov ah,4fh
    int 21h
    call __doserror_
    call read_dta
    pop edx
    ret

_dos_findclose_:
    xor eax,eax
    ret

; The Intel extender keeps a separate DTA. Preserve the caller's
; registers, including the translated DOS status in EAX.
%macro transfer_dta 4
    cmp byte [__Extender],X_INTEL
    jne short %%finished
    push eax
    push ebx
    push ecx
    push esi
    push edi
    mov ah,2fh
    int 21h
    mov %1,%2
    mov %3,%4
    mov ecx,DTA_SIZE
    rep movsb
    pop edi
    pop esi
    pop ecx
    pop ebx
    pop eax
%%finished:
    ret
%endmacro

read_dta:
    transfer_dta esi,ebx,edi,edx
write_dta:
    transfer_dta edi,ebx,esi,edx
