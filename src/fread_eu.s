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
    {disp32} jmp fread_at_01d4
fread_at_002a:
    imul ebx, edx
    test ebx, ebx
    jne fread_at_0038
    mov eax, ebx
    {disp32} jmp fread_at_01d4
fread_at_0038:
    cmp dword ptr [ecx + 8], 0
    jne fread_at_0045
    mov eax, ebp
    call __ioalloc_
fread_at_0045:
    xor esi, esi
    mov dl, byte ptr [ebp + 0xc]
    mov dword ptr [esp + 8], esi
    test dl, 0x40
    {disp32} je fread_at_0155
    mov dword ptr [esp + 0xc], ebx
fread_at_005b:
    mov edx, dword ptr [ebp + 4]
    test edx, edx
    je fread_at_00b6
    mov ebx, dword ptr [esp + 0xc]
    cmp edx, ebx
    jbe fread_at_006c
    mov edx, ebx
fread_at_006c:
    mov edi, dword ptr [esp + 4]
    mov ecx, edx
    {disp8} mov esi, dword ptr [ebp]
    mov ebx, dword ptr [esp + 8]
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
    mov eax, dword ptr [esp + 0xc]
    {disp8} mov ecx, dword ptr [ebp]
    lea esi, [edi + edx]
    add ebx, edx
    mov dword ptr [esp + 4], esi
    mov dword ptr [esp + 8], ebx
    mov edi, dword ptr [ebp + 4]
    add ecx, edx
    sub eax, edx
    sub edi, edx
    {disp8} mov dword ptr [ebp], ecx
    mov dword ptr [esp + 0xc], eax
    mov dword ptr [ebp + 4], edi
fread_at_00b6:
    mov ecx, dword ptr [esp + 0xc]
    test ecx, ecx
    {disp32} je fread_at_01c9
    cmp ecx, dword ptr [ebp + 0x14]
    jae fread_at_00d1
    test byte ptr [ebp + 0xd], 4
    {disp32} je fread_at_0141
fread_at_00d1:
    {noimm8s} mov dword ptr [ebp + 4], 0
    mov ebx, dword ptr [esp + 0xc]
    mov eax, dword ptr [ebp + 8]
    mov cl, byte ptr [ebp + 0xd]
    {disp8} mov dword ptr [ebp], eax
    test cl, 4
    jne fread_at_00f7
    {noimm8s} cmp ebx, 0x200
    jbe fread_at_00f7
    xor bl, bl
    and bh, 0xfe
fread_at_00f7:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [ebp + 0x10]
    call __qread_
    cmp eax, -1
    jne fread_at_0111
    or byte ptr [ebp + 0xc], 0x20
    {disp32} jmp fread_at_01c9
fread_at_0111:
    test eax, eax
    jne fread_at_011e
fread_at_0115:
    or byte ptr [ebp + 0xc], 0x10
    {disp32} jmp fread_at_01c9
fread_at_011e:
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 8]
    add edx, eax
    sub ebx, eax
    add ecx, eax
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0xc], ebx
    mov dword ptr [esp + 8], ecx
    {disp32} jmp fread_at_005b
fread_at_0141:
    mov eax, ebp
    call __fill_buffer_
    test eax, eax
    {disp32} je fread_at_01c9
    {disp32} jmp fread_at_005b
fread_at_0155:
    mov edx, dword ptr [esp + 4]
    add ebx, edx
fread_at_015b:
    cmp dword ptr [ebp + 4], 0
    jne fread_at_016c
    mov eax, ebp
    call __fill_buffer_
    test eax, eax
    je fread_at_01c9
fread_at_016c:
    mov ecx, dword ptr [ebp + 4]
    {disp8} mov eax, dword ptr [ebp]
    dec ecx
    lea esi, [eax + 1]
    mov dword ptr [ebp + 4], ecx
    {disp8} mov dword ptr [ebp], esi
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    cmp eax, 0xd
    jne fread_at_01b0
    cmp dword ptr [ebp + 4], 0
    jne fread_at_0199
    mov eax, ebp
    call __fill_buffer_
    test eax, eax
    je fread_at_01c9
fread_at_0199:
    mov edi, dword ptr [ebp + 4]
    {disp8} mov eax, dword ptr [ebp]
    dec edi
    lea esi, [eax + 1]
    mov dword ptr [ebp + 4], edi
    {disp8} mov dword ptr [ebp], esi
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
fread_at_01b0:
    cmp eax, 0x1a
    {disp32} je fread_at_0115
    mov byte ptr [edx], al
    mov eax, dword ptr [esp + 8]
    inc eax
    inc edx
    mov dword ptr [esp + 8], eax
    cmp edx, ebx
    jne fread_at_015b
fread_at_01c9:
    mov eax, dword ptr [esp + 8]
    mov esi, dword ptr [esp]
    xor edx, edx
    div esi
fread_at_01d4:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
