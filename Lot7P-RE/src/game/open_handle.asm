bits 32

; Forward the variable creation mode with default DOS sharing.
open_handle:
    push ebp
    mov ebp, esp
    lea eax, [ebp + 0x10]
    add eax, byte 4
    mov eax, [eax - 4]
    push eax
    push byte 0
    push dword [ebp + 0xc]
    push dword [ebp + 8]
    call OPEN_SHARED_HANDLE
    add esp, byte 16
    pop ebp
    ret
