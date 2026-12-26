; Watcom near setjmp and longjmp. Store the stack position above
; the caller's return address and make that address a separate field.
bits 32
; Declare the external before DGROUP to retain its target-relative frame.
extern ___longjmp_handler
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global _setjmp_, longjmp_
segment _TEXT

struc jump_buffer
    .ebx: resd 1
    .ecx: resd 1
    .edx: resd 1
    .esi: resd 1
    .edi: resd 1
    .ebp: resd 1
    .ip:  resd 1
    .sp:  resd 1
    .es:  resw 1
    .ds:  resw 1
    .cs:  resw 1
    .fs:  resw 1
    .gs:  resw 1
    .ss:  resw 1
endstruc

_setjmp_:
    mov [eax + jump_buffer.ebx], ebx
    mov [eax + jump_buffer.ecx], ecx
    mov [eax + jump_buffer.edx], edx
    mov [eax + jump_buffer.esi], esi
    mov [eax + jump_buffer.edi], edi
    mov [eax + jump_buffer.ebp], ebp
    pop dword [eax + jump_buffer.ip]
    mov [eax + jump_buffer.sp], esp
    push dword [eax + jump_buffer.ip]
    o16 mov [eax + jump_buffer.es], es
    o16 mov [eax + jump_buffer.ds], ds
    o16 mov [eax + jump_buffer.cs], cs
    o16 mov [eax + jump_buffer.fs], fs
    o16 mov [eax + jump_buffer.gs], gs
    o16 mov [eax + jump_buffer.ss], ss
    sub eax, eax
    ret

; A saved selector may no longer describe a readable segment.
%macro restore_selector 1
    mov dx, [eax + jump_buffer.%1]
    verr dx
    jz %%valid
    sub edx, edx
%%valid:
    mov %1, dx
%endmacro

longjmp_:
    push eax
    push edx
    mov dx, [eax + jump_buffer.ss]
    mov eax, [eax + jump_buffer.sp]
    call [___longjmp_handler]
    pop edx
    pop eax
    mov ss, [eax + jump_buffer.ss]
    mov esp, [eax + jump_buffer.sp]
    push dword [eax + jump_buffer.ip]
    or edx, edx
    jnz .nonzero
    inc edx
.nonzero:
    push edx
    mov ebx, [eax + jump_buffer.ebx]
    mov ecx, [eax + jump_buffer.ecx]
    mov esi, [eax + jump_buffer.esi]
    mov edi, [eax + jump_buffer.edi]
    mov ebp, [eax + jump_buffer.ebp]
    restore_selector es
    restore_selector fs
    restore_selector gs
    mov edx, [eax + jump_buffer.edx]
    mov ds, [eax + jump_buffer.ds]
    pop eax
    ret
