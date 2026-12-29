# Reconstructed fread module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fread_:
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    push edx
    mov ebp, ecx
    test byte ptr [ecx + 0xc], 1
    jne fread_at_002a
    {noimm8s} mov eax, 4
    call __set_errno_
    mov dh, byte ptr [ecx + 0xc]
    or dh, 0x20
    xor eax, eax
    mov byte ptr [ecx + 0xc], dh
    {disp32} jmp fread_at_01c3
fread_at_002a:
    imul ebx, edx
    test ebx, ebx
    jne fread_at_0038
    mov eax, ebx
    {disp32} jmp fread_at_01c3
fread_at_0038:
    cmp dword ptr [ecx + 8], 0
    jne fread_at_0045
    mov eax, ebp
    call __ioalloc_
fread_at_0045:
    xor esi, esi
    mov dl, byte ptr [ebp + 0xc]
    mov dword ptr [esp + 0xc], esi
    test dl, 0x40
    {disp32} je fread_at_0144
    mov dword ptr [esp + 8], ebx
fread_at_005b:
    mov edx, dword ptr [ebp + 4]
    test edx, edx
    je fread_at_00b6
    mov ebx, dword ptr [esp + 8]
    cmp edx, ebx
    jbe fread_at_006c
    mov edx, ebx
fread_at_006c:
    mov edi, dword ptr [esp + 4]
    mov ecx, edx
    {disp8} mov esi, dword ptr [ebp]
    mov ebx, dword ptr [esp + 0xc]
    push es
    mov eax, ds
    mov es, eax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    pop es
    mov eax, dword ptr [esp + 8]
    {disp8} mov ecx, dword ptr [ebp]
    lea esi, [edi + edx]
    add ebx, edx
    mov dword ptr [esp + 4], esi
    mov dword ptr [esp + 0xc], ebx
    mov edi, dword ptr [ebp + 4]
    add ecx, edx
    sub eax, edx
    sub edi, edx
    {disp8} mov dword ptr [ebp], ecx
    mov dword ptr [esp + 8], eax
    mov dword ptr [ebp + 4], edi
fread_at_00b6:
    mov ecx, dword ptr [esp + 8]
    test ecx, ecx
    {disp32} je fread_at_01b8
    cmp ecx, dword ptr [ebp + 0x14]
    jae fread_at_00cd
    test byte ptr [ebp + 0xd], 4
    je fread_at_0130
fread_at_00cd:
    mov cl, byte ptr [ebp + 0xd]
    mov ebx, dword ptr [esp + 8]
    test cl, 4
    jne fread_at_00e6
    {noimm8s} cmp ebx, 0x200
    jbe fread_at_00e6
    and bh, 0xfe
    xor bl, bl
fread_at_00e6:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [ebp + 0x10]
    call __qread_
    cmp eax, -1
    jne fread_at_0100
    or byte ptr [ebp + 0xc], 0x20
    {disp32} jmp fread_at_01b8
fread_at_0100:
    test eax, eax
    jne fread_at_010d
fread_at_0104:
    or byte ptr [ebp + 0xc], 0x10
    {disp32} jmp fread_at_01b8
fread_at_010d:
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 0xc]
    add edx, eax
    sub ebx, eax
    add ecx, eax
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 8], ebx
    mov dword ptr [esp + 0xc], ecx
    {disp32} jmp fread_at_005b
fread_at_0130:
    mov eax, ebp
    call __fill_buffer_
    test eax, eax
    {disp32} je fread_at_01b8
    {disp32} jmp fread_at_005b
fread_at_0144:
    mov edx, dword ptr [esp + 4]
    add ebx, edx
fread_at_014a:
    cmp dword ptr [ebp + 4], 0
    jne fread_at_015b
    mov eax, ebp
    call __fill_buffer_
    test eax, eax
    je fread_at_01b8
fread_at_015b:
    mov ecx, dword ptr [ebp + 4]
    {disp8} mov eax, dword ptr [ebp]
    dec ecx
    lea esi, [eax + 1]
    mov dword ptr [ebp + 4], ecx
    {disp8} mov dword ptr [ebp], esi
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    cmp eax, 0xd
    jne fread_at_019f
    cmp dword ptr [ebp + 4], 0
    jne fread_at_0188
    mov eax, ebp
    call __fill_buffer_
    test eax, eax
    je fread_at_01b8
fread_at_0188:
    mov edi, dword ptr [ebp + 4]
    {disp8} mov eax, dword ptr [ebp]
    dec edi
    lea esi, [eax + 1]
    mov dword ptr [ebp + 4], edi
    {disp8} mov dword ptr [ebp], esi
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
fread_at_019f:
    cmp eax, 0x1a
    {disp32} je fread_at_0104
    mov byte ptr [edx], al
    mov eax, dword ptr [esp + 0xc]
    inc eax
    inc edx
    mov dword ptr [esp + 0xc], eax
    cmp edx, ebx
    jne fread_at_014a
fread_at_01b8:
    mov eax, dword ptr [esp + 0xc]
    mov esi, dword ptr [esp]
    xor edx, edx
    div esi
fread_at_01c3:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
