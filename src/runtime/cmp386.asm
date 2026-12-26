; Watcom strcmp checks four dwords per pass. EAX and EDX point at the strings.
bits 32

segment _TEXT public use32 class=CODE align=16
global strcmp_

; Detect a zero byte with (word - 0x01010101) & ~word & 0x80808080.
%macro compare_word 1
    mov eax, [ebx + %1]
    mov ecx, [edx + %1]
    cmp ecx, eax
    jne short .bytes
%if %1 = 12
    add ebx, 16
    add edx, 16
%endif
    not ecx
    add eax, 0xfefefeff
    and eax, ecx
    and eax, 0x80808080
%if %1 = 12
    je short .loop
%else
    jne short .equal
%endif
%endmacro

strcmp_:
    push ebx
    push ecx
    mov ebx, eax
    cmp eax, edx
    je short .equal
.loop:
    compare_word 0
    compare_word 4
    compare_word 8
    compare_word 12
.equal:
    sub eax, eax
    pop ecx
    pop ebx
    ret

; Compare in address order. A terminator can precede the first unequal byte.
.bytes:
    cmp al, cl
    jne short .sign
    cmp al, 0
    je short .equal
    cmp ah, ch
    jne short .sign
    cmp ah, 0
    je short .equal
    shr eax, 16
    shr ecx, 16
    cmp al, cl
    jne short .sign
    cmp al, 0
    je short .equal
    cmp ah, ch
.sign:
    sbb eax, eax
    or al, 1
    pop ecx
    pop ebx
    ret

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
