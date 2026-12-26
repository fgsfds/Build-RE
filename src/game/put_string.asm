bits 32

; Write a terminated string and restore the original buffering mode.
put_string:
.branch_0:
    push ebx
    push ecx
    push esi
    push edi
    mov ecx, eax
    mov ebx, edx
    cmp dword [edx + 8], 0
    jne short .branch_15
    mov eax, edx
    call FUNCTION_26552
.branch_15:
    xor edi, edi
    test byte [ebx + 0xd], 4
    je short .branch_2a
    and byte [ebx + 0xd], 0xfb
    mov edi, 1
    or byte [ebx + 0xd], 2
.branch_2a:
    xor esi, esi
.branch_2c:
    xor eax, eax
    mov al, byte [ecx]
    inc ecx
    test eax, eax
    je short .branch_43
    mov edx, ebx
    call FUNCTION_2E64E
    cmp eax, -1
    jne short .branch_2c
    mov esi, eax
.branch_43:
    test edi, edi
    je short .branch_5c
    and byte [ebx + 0xd], 0xfd
    or byte [ebx + 0xd], 4
    test esi, esi
    jne short .branch_5c
    mov eax, ebx
    call FUNCTION_2649B
    mov esi, eax
.branch_5c:
    mov eax, esi
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
