bits 32

ascii_uppercase:
    push ebx
    push edx
    mov ebx, eax
.next:
    mov dl, [eax]
    test dl, dl
    jz short .done
    sub dl, 'a'
    cmp dl, 'z' - 'a'
    ja short .advance
    add dl, 'A'
    mov [eax], dl
.advance:
    inc eax
    jmp short .next
.done:
    mov eax, ebx
    pop edx
    pop ebx
    ret

compare_prefix:
    push ecx
.next:
    test ebx, ebx
    jnz short .compare
.equal:
    xor eax, eax
    jmp short .done
.compare:
    mov cl, [eax]
    cmp cl, [edx]
    je short .matched
    movzx eax, byte [eax]
    movzx edx, byte [edx]
    sub eax, edx
    jmp short .done
.matched:
    cmp byte [eax], 0
    je short .equal
    dec ebx
    inc edx
    inc eax
    jmp short .next
.done:
    pop ecx
    ret
