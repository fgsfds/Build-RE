; Adapted from Fate-RE 7ed10a02, src/runtime/dosio.inc.
; EAX = handle, CX:EBX = buffer, EDX = count. The stack holds the result pointer.
bits 32

; Declare before _TEXT so NASM uses the callee as the OMF frame.
extern __doserror_

segment _TEXT public use32 class=CODE align=2
global _dos_read_, _dos_write_

_dos_read_:
    push 0x3f00

transfer:
    push ds
    mov ds, cx
    mov ecx, edx
    mov edx, ebx
    mov ebx, eax
    mov eax, [esp + 4]
    int 0x21
    pop ds
    push ds
    jc short translate_status
    mov ebx, [esp + 12]
    mov [ebx], eax

translate_status:
    call __doserror_
    pop ds
    add esp, 4
    ret 4

_dos_write_:
    push 0x4000
    jmp short transfer

segment _DATA public use32 class=DATA align=2
