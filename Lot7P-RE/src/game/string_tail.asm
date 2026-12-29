bits 32

find_char:
    push ebx
    mov ebx, edx
.next:
    xor edx, edx
    mov dl, [eax]
    cmp edx, ebx
    je short .done
    mov edx, eax
    inc eax
    cmp byte [edx], 0
    jne short .next
    xor eax, eax
.done:
    pop ebx
    ret

string_length:
    push ecx
    push edi
    mov edi, eax
    push es
    mov eax, ds
    mov es, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb
    not ecx
    dec ecx
    pop es
    mov eax, ecx
    pop edi
    pop ecx
    ret

string_append:
    push ecx
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    push es
    mov eax, ds
    mov es, eax
    push edi
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb
    dec edi
.copy:
    lodsw
    test al, al
    jz short .terminate
    stosw
    test ah, ah
    jz short .done
    lodsw
    test al, al
    jz short .terminate
    stosw
    test ah, ah
    jnz short .copy
    ; The TEST consumes the STOSB opcode when AH is already zero.
    db 0xa8
.terminate:
    stosb
.done:
    pop edi
    pop es
    mov eax, edi
    pop edi
    pop esi
    pop ecx
    ret
