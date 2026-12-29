bits 32

; Right-align the output and convert a binary64 value to formatted text.
runtime_float_3af65:
.branch_0:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 4
    mov edi, eax
    mov esi, edx
    cmp edx, ebx
    je short .branch_60
    mov dword [ebp - 4], edi
    mov ch, byte [eax + 1]
    lea edx, [ebx + eax]
    add eax, esi
.branch_1c:
    dec esi
    dec eax
    dec edx
    mov cl, byte [eax]
    dec ebx
    mov byte [edx], cl
    cmp eax, dword [ebp - 4]
    jne short .branch_1c
    cmp byte [edi], 0x2e
    jne short .branch_37
    dec ebx
    lea eax, [edi + ebx]
    mov byte [eax], 0x30
    jmp short .branch_54
.branch_37:
    cmp byte [edi], 0x2b
    je short .branch_41
    cmp byte [edi], 0x2d
    jne short .branch_54
.branch_41:
    cmp ch, 0x2e
    jne short .branch_54
    lea eax, [edi + ebx]
    dec ebx
    mov byte [eax], 0x30
    lea eax, [edi + ebx]
    mov dl, byte [edi]
    mov byte [eax], dl
.branch_54:
    mov edx, 0x20
    mov eax, edi
    call FUNCTION_236C3
.branch_60:
    leave
    pop edi
    pop esi
    pop ecx
    ret

; FtoS takes the conversion mode, field width and exponent character on the stack.
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 0x34
    mov edi, dword [ebp + 0x10]
    mov dword [ebp - 0x10], eax
    mov ch, cl
    lea eax, [ebp - 0x34]
    push eax
    push dword [edx + 4]
    push dword [edx]
    call FUNCTION_3B3DB
    test eax, eax
    je short .branch_a6
    mov eax, dword [ebp - 0x10]
    xor esi, esi
    jmp short .branch_9a
.branch_8e:
    cmp esi, edi
    jge short .branch_98
    mov dl, byte [ebp + esi - 0x34]
    mov byte [eax], dl
.branch_98:
    inc eax
    inc esi
.branch_9a:
    cmp byte [ebp + esi - 0x34], 0
    jne short .branch_8e
    jmp near .branch_233
.branch_a6:
    mov cl, byte [ebp + 0x20]
    cmp cl, 0x47
    jne short .branch_106
    fld qword [edx]
    fabs
    fstp qword [ebp - 0x20]
    fldz
    fcomp qword [ebp - 0x20]
    fnstsw ax
    sahf
    je short .branch_fd
    fld qword [ebp - 0x20]
    fldlg2
    fxch st1
    fyl2x
    fst qword [ebp - 0x20]
    call FUNCTION_309D0
    fistp dword [ebp - 4]
    cmp dword [ebp - 4], -4
    jl short .branch_de
    cmp ebx, dword [ebp - 4]
    jg short .branch_e2
.branch_de:
    mov cl, 0x45
    jmp short .branch_106
.branch_e2:
    fldz
    fcomp qword [ebp - 0x20]
    fnstsw ax
    sahf
    ja short .branch_ef
    inc dword [ebp - 4]
.branch_ef:
    mov dword [ebp + 0x14], 0
    mov cl, 0x46
    sub ebx, dword [ebp - 4]
    jmp short .branch_106
.branch_fd:
    mov dword [ebp + 0x14], 0
    mov cl, 0x46
.branch_106:
    cmp cl, 0x45
    jne short .branch_130
    mov eax, ebx
    neg eax
    cmp eax, dword [ebp + 0x14]
    jge short .branch_11c
    lea eax, [ebx + 2]
    cmp eax, dword [ebp + 0x14]
    jg short .branch_130
.branch_11c:
    mov eax, dword [ebp - 0x10]
    mov edx, 0x2a
    mov ebx, edi
    call FUNCTION_236C3
    jmp near .branch_247
.branch_130:
    mov esi, ebx
    cmp byte [ebp + 0x20], 0x45
    jne short .branch_14a
    cmp dword [ebp + 0x14], 0
    jle short .branch_143
    lea esi, [ebx + 1]
    jmp short .branch_14a
.branch_143:
    jge short .branch_14a
    mov esi, dword [ebp + 0x14]
    add esi, ebx
.branch_14a:
    mov eax, dword [edx]
    mov dword [ebp - 0x18], eax
    mov eax, dword [edx + 4]
    mov dword [ebp - 0x14], eax
    fldz
    fcomp qword [ebp - 0x18]
    fnstsw ax
    sahf
    je short .branch_17b
    cmp cl, 0x45
    je short .branch_17b
    cmp dword [ebp + 0x14], 0
    je short .branch_17b
    push dword [ebp + 0x14]
    push dword [ebp - 0x14]
    push dword [ebp - 0x18]
    call FUNCTION_3B48A
    fstp qword [ebp - 0x18]
.branch_17b:
    lea eax, [ebp - 0x34]
    push eax
    movzx eax, cl
    push eax
    lea eax, [ebp - 0xc]
    push eax
    lea eax, [ebp - 8]
    push eax
    push esi
    push dword [ebp - 0x14]
    push dword [ebp - 0x18]
    mov edx, dword [ebp - 0x10]
    call FUNCTION_3B55D
    lea eax, [edx + 1]
    cmp dword [ebp - 0xc], 0
    je short .branch_1a8
    mov byte [edx], 0x2d
    jmp short .branch_1af
.branch_1a8:
    test ch, ch
    je short .branch_1b1
    mov byte [edx], 0x2b
.branch_1af:
    mov edx, eax
.branch_1b1:
    cmp cl, 0x45
    jne short .branch_209
    mov ebx, dword [ebp + 0x14]
    mov ecx, esi
    mov eax, edx
    lea edx, [ebp - 0x34]
    sub ecx, dword [ebp + 0x14]
    call FUNCTION_3AEFE
    mov ebx, eax
    mov esi, eax
    mov edx, eax
    sub esi, dword [ebp - 0x10]
    cmp byte [ebp + 0x1c], 0
    je short .branch_1e4
    cmp esi, edi
    jge short .branch_1e4
    mov al, byte [ebp + 0x1c]
    inc esi
    lea edx, [ebx + 1]
    mov byte [ebx], al
.branch_1e4:
    fldz
    fcomp qword [ebp - 0x18]
    fnstsw ax
    sahf
    je short .branch_1f4
    mov eax, dword [ebp + 0x14]
    sub dword [ebp - 8], eax
.branch_1f4:
    mov ebx, dword [ebp + 0x18]
    mov ecx, edi
    mov eax, edx
    mov edx, dword [ebp - 8]
    sub ecx, esi
    call FUNCTION_3AE5C
    add esi, eax
    jmp short .branch_233
.branch_209:
    mov ebx, dword [ebp - 8]
    mov eax, edx
    inc ebx
    sub eax, dword [ebp - 0x10]
    add ebx, esi
    add eax, ebx
    cmp edi, eax
    jge short .branch_21f
    lea esi, [edi + 1]
    jmp short .branch_233
.branch_21f:
    mov ebx, dword [ebp - 8]
    mov ecx, esi
    mov eax, edx
    lea edx, [ebp - 0x34]
    call FUNCTION_3AEFE
    mov esi, eax
    sub esi, dword [ebp - 0x10]
.branch_233:
    cmp esi, edi
    jg near .branch_11c
    mov eax, dword [ebp - 0x10]
    mov edx, esi
    mov ebx, edi
    call .branch_0
.branch_247:
    leave
    pop edi
    pop esi
    ret 0x14
