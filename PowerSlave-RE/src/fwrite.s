# Reconstructed fwrite module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fwrite_:
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    push edx
    mov ebp, ecx
    test byte ptr [ecx + 0xc], 2
    jne fwrite_at_0025
    {noimm8s} mov eax, 4
    call __set_errno_
    or byte ptr [ecx + 0xc], 0x20
    xor eax, eax
    {disp32} jmp fwrite_at_01e0
fwrite_at_0025:
    imul ebx, edx
    test ebx, ebx
    jne fwrite_at_0033
    mov eax, ebx
    {disp32} jmp fwrite_at_01e0
fwrite_at_0033:
    cmp dword ptr [ecx + 8], 0
    jne fwrite_at_0040
    mov eax, ebp
    call __ioalloc_
fwrite_at_0040:
    mov eax, dword ptr [ebp + 0xc]
    mov dl, byte ptr [ebp + 0xc]
    xor esi, esi
    and eax, 0x30
    and dl, 0xcf
    mov dword ptr [esp + 0xc], esi
    mov dword ptr [esp + 8], eax
    mov byte ptr [ebp + 0xc], dl
    test dl, 0x40
    {disp32} je fwrite_at_015c
    mov dword ptr [esp + 0x10], ebx
fwrite_at_0066:
    cmp dword ptr [ebp + 4], 0
    jne fwrite_at_00be
    mov eax, dword ptr [esp + 0x10]
    cmp eax, dword ptr [ebp + 0x14]
    jb fwrite_at_00be
    and ah, 0xfe
    xor al, al
    mov dword ptr [esp + 0x14], eax
    test eax, eax
    jne fwrite_at_008a
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x14], eax
fwrite_at_008a:
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0x14]
    mov eax, dword ptr [ebp + 0x10]
    call write_
    cmp eax, -1
    jne fwrite_at_00a8
fwrite_at_009f:
    or byte ptr [ebp + 0xc], 0x20
    {disp32} jmp fwrite_at_0128
fwrite_at_00a8:
    cmp eax, dword ptr [esp + 0x14]
    {disp32} je fwrite_at_0128
    {noimm8s} mov eax, 0xc
    call __set_errno_
    jmp fwrite_at_009f
fwrite_at_00be:
    mov eax, dword ptr [ebp + 0x14]
    sub eax, dword ptr [ebp + 4]
    mov ecx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x14], eax
    cmp eax, ecx
    jbe fwrite_at_00d4
    mov dword ptr [esp + 0x14], ecx
fwrite_at_00d4:
    mov esi, dword ptr [esp + 4]
    mov ecx, dword ptr [esp + 0x14]
    {disp8} mov edi, dword ptr [ebp]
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
    mov eax, dword ptr [esp + 0x14]
    {disp8} mov esi, dword ptr [ebp]
    mov edi, dword ptr [ebp + 4]
    add esi, eax
    mov bh, byte ptr [ebp + 0xd]
    {disp8} mov dword ptr [ebp], esi
    add edi, eax
    mov edx, dword ptr [ebp + 0x14]
    mov dword ptr [ebp + 4], edi
    or bh, 0x10
    mov eax, dword ptr [ebp + 4]
    mov byte ptr [ebp + 0xd], bh
    cmp eax, edx
    je fwrite_at_0121
    test bh, 4
    je fwrite_at_0128
fwrite_at_0121:
    mov eax, ebp
    call __flush_
fwrite_at_0128:
    mov eax, dword ptr [esp + 0x14]
    mov esi, dword ptr [esp + 4]
    mov edi, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 0x10]
    add esi, eax
    add edi, eax
    mov dword ptr [esp + 4], esi
    mov dword ptr [esp + 0xc], edi
    sub edx, eax
    mov dword ptr [esp + 0x10], edx
    {disp32} je fwrite_at_01bd
    test byte ptr [ebp + 0xc], 0x20
    {disp32} je fwrite_at_0066
    jmp fwrite_at_01bd
fwrite_at_015c:
    mov cl, byte ptr [ebp + 0xd]
    xor edi, edi
    test cl, 4
    je fwrite_at_017a
    mov ch, cl
    and ch, 0xfa
    mov al, ch
    mov byte ptr [ebp + 0xd], ch
    or al, 1
    {noimm8s} mov edi, 1
    mov byte ptr [ebp + 0xd], al
fwrite_at_017a:
    mov edx, dword ptr [esp + 4]
    xor eax, eax
    mov al, byte ptr [edx]
    inc edx
    mov dword ptr [esp + 4], edx
    mov edx, ebp
    call fputc_
    test byte ptr [ebp + 0xc], 0x30
    jne fwrite_at_01a1
    mov ecx, dword ptr [esp + 0xc]
    inc ecx
    mov dword ptr [esp + 0xc], ecx
    cmp ebx, ecx
    jne fwrite_at_017a
fwrite_at_01a1:
    test edi, edi
    je fwrite_at_01bd
    mov dh, byte ptr [ebp + 0xd]
    and dh, 0xfa
    mov bl, dh
    mov byte ptr [ebp + 0xd], dh
    or bl, 4
    mov eax, ebp
    mov byte ptr [ebp + 0xd], bl
    call __flush_
fwrite_at_01bd:
    test byte ptr [ebp + 0xc], 0x20
    je fwrite_at_01c9
    xor ecx, ecx
    mov dword ptr [esp + 0xc], ecx
fwrite_at_01c9:
    mov eax, dword ptr [esp + 8]
    mov edi, dword ptr [esp]
    mov esi, dword ptr [ebp + 0xc]
    xor edx, edx
    or esi, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ebp + 0xc], esi
    div edi
fwrite_at_01e0:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
