bits 32

; Convert a DOS string to a double with optional exponent and end pointer.
parse_floating_text:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 0x28
    push edx
    mov dword [ebp - 0xc], eax
.branch_25b:
    mov dl, byte [eax]
    cmp dl, 0x20
    je short .branch_26c
    cmp dl, 9
    jb short .branch_26f
    cmp dl, 0xd
    ja short .branch_26f
.branch_26c:
    inc eax
    jmp short .branch_25b
.branch_26f:
    lea ebx, [eax + 1]
    xor cl, cl
    cmp dl, 0x2b
    je short .branch_280
    cmp dl, 0x2d
    jne short .branch_282
    mov cl, 1
.branch_280:
    mov eax, ebx
.branch_282:
    mov bl, 0x30
    xor edx, edx
    xor esi, esi
.branch_288:
    mov bh, byte [eax]
    mov byte [ebp - 4], bh
    inc eax
    cmp bh, 0x2e
    jne short .branch_29d
    test cl, 8
    jne short .branch_2c7
    or cl, 8
    jmp short .branch_288
.branch_29d:
    cmp bh, 0x30
    jb short .branch_2c7
    cmp bh, 0x39
    ja short .branch_2c7
    test cl, 8
    je short .branch_2ad
    inc esi
.branch_2ad:
    or bl, byte [ebp - 4]
    cmp bl, 0x30
    je short .branch_2c2
    cmp edx, 0x11
    jge short .branch_2c1
    mov bh, byte [ebp - 4]
    mov byte [ebp + edx - 0x28], bh
.branch_2c1:
    inc edx
.branch_2c2:
    or cl, 4
    jmp short .branch_288
.branch_2c7:
    xor ebx, ebx
    test cl, 4
    je near .branch_341
    cmp byte [ebp - 4], 0x65
    je short .branch_2ea
    cmp byte [ebp - 4], 0x45
    je short .branch_2ea
    cmp byte [ebp - 4], 0x64
    je short .branch_2ea
    cmp byte [ebp - 4], 0x44
    jne short .branch_33d
.branch_2ea:
    lea edi, [eax - 1]
    mov dword [ebp - 8], edi
    lea edi, [eax + 1]
    mov ch, byte [eax]
    cmp ch, 0x2b
    je short .branch_302
    cmp ch, 0x2d
    jne short .branch_304
    or cl, 2
.branch_302:
    mov eax, edi
.branch_304:
    and cl, 0xfb
.branch_307:
    mov ch, byte [eax]
    cmp ch, 0x30
    jb short .branch_32c
    cmp ch, 0x39
    ja short .branch_32c
    cmp ebx, strict dword 0x3e8
    jge short .branch_326
    imul ebx, ebx, 0xa
    movzx edi, ch
    add ebx, edi
    sub ebx, 0x30
.branch_326:
    or cl, 4
    inc eax
    jmp short .branch_307
.branch_32c:
    test cl, 2
    je short .branch_333
    neg ebx
.branch_333:
    test cl, 4
    jne short .branch_33e
    mov eax, dword [ebp - 8]
    jmp short .branch_33e
.branch_33d:
    dec eax
.branch_33e:
    mov dword [ebp - 0xc], eax
.branch_341:
    sub ebx, esi
    cmp edx, 0x11
    jle short .branch_352
    sub edx, 0x11
    add ebx, edx
    mov edx, 0x11
.branch_352:
    test edx, edx
    jle short .branch_361
    cmp byte [ebp + edx - 0x29], 0x30
    jne short .branch_361
    dec edx
    inc ebx
    jmp short .branch_352
.branch_361:
    test edx, edx
    jne short .branch_370
    mov dword [ebp - 0x14], edx
    mov dword [ebp - 0x10], edx
    jmp near .branch_3e0
.branch_370:
    mov byte [ebp + edx - 0x28], 0
    lea eax, [ebp - 0x28]
    lea edx, [ebp - 0x14]
    call FUNCTION_3B778
    cmp ebx, strict dword 0x134
    jle short .branch_3ac
    call FUNCTION_3B81D
    test cl, 1
    je short .branch_39a
    fld qword [STATE_15AC]
    jmp short .branch_3db
.branch_39a:
    mov eax, dword [STATE_15AC]
    mov dword [ebp - 0x14], eax
    mov eax, dword [STATE_15B0]
.branch_3a7:
    mov dword [ebp - 0x10], eax
    jmp short .branch_3e0
.branch_3ac:
    cmp ebx, strict dword 0xfffffebb
    jge short .branch_3c0
    call FUNCTION_3B81D
    xor eax, eax
    mov dword [ebp - 0x14], eax
    jmp short .branch_3a7
.branch_3c0:
    test ebx, ebx
    je short .branch_3d3
    push ebx
    push dword [ebp - 0x10]
    push dword [ebp - 0x14]
    call FUNCTION_3B48A
    fstp qword [ebp - 0x14]
.branch_3d3:
    test cl, 1
    je short .branch_3e0
    fld qword [ebp - 0x14]
.branch_3db:
    fchs
    fstp qword [ebp - 0x14]
.branch_3e0:
    cmp dword [ebp - 0x2c], 0
    je short .branch_3ee
    mov edx, dword [ebp - 0x2c]
    mov eax, dword [ebp - 0xc]
    mov dword [edx], eax
.branch_3ee:
    fld qword [ebp - 0x14]
    leave
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
