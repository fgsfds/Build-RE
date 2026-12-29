.386p
name find386
_TEXT segment word public use32 'CODE'
extrn __doserror_:near
_TEXT ends
_DATA segment dword public use32 'DATA'
extrn __Extender:byte
_DATA ends
DGROUP group _DATA

public _dos_findfirst_, _dos_findnext_, _dos_findclose_
assume cs:_TEXT, ds:DGROUP

; DOS search results use the 43-byte disk transfer area.
DTA_SIZE equ 43
X_INTEL equ 9

_TEXT segment word public use32 'CODE'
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
transfer_dta macro first_reg, first_value, second_reg, second_value
    local finished
    cmp byte ptr __Extender,X_INTEL
    jne short finished
    push eax
    push ebx
    push ecx
    push esi
    push edi
    mov ah,2fh
    int 21h
    mov first_reg,first_value
    mov second_reg,second_value
    mov ecx,DTA_SIZE
    rep movsb
    pop edi
    pop esi
    pop ecx
    pop ebx
    pop eax
finished:
    ret
endm

read_dta:
    transfer_dta esi,ebx,edi,edx
write_dta:
    transfer_dta edi,ebx,esi,edx
extrn __doserror_:near
_TEXT ends
end
