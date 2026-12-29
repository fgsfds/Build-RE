bits 32

string_copy:
    push ecx
    push eax
.next:
    mov cl, [edx]
    mov [eax], cl
    cmp cl, 0
    je short .done
    mov cl, [edx + 1]
    add edx, byte 2
    mov [eax + 1], cl
    add eax, strict dword 2
    cmp cl, 0
    jne short .next
.done:
    pop eax
    pop ecx
    ret
