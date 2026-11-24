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
    sub esp, 0xc
    push eax
    push edx
    mov ebp, ecx
    test byte ptr [ecx + 0xc], 2
    jne fwrite_at_0025
    {noimm8s} mov eax, 4
    call __set_errno_
    or byte ptr [ecx + 0xc], 0x20
    xor eax, eax
    {disp32} jmp fwrite_at_01b9
fwrite_at_0025:
    imul ebx, edx
    test ebx, ebx
    jne fwrite_at_0033
    mov eax, ebx
    {disp32} jmp fwrite_at_01b9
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
    {disp32} je fwrite_at_013b
    mov dword ptr [esp + 0x10], ebx
fwrite_at_0066:
    cmp dword ptr [ebp + 4], 0
    jne fwrite_at_00ae
    mov eax, dword ptr [esp + 0x10]
    cmp eax, dword ptr [ebp + 0x14]
    jb fwrite_at_00ae
    mov ebx, eax
    xor bl, al
    and bh, 0xfe
    test ebx, ebx
    jne fwrite_at_0082
    mov ebx, eax
fwrite_at_0082:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [ebp + 0x10]
    call __qwrite_
    mov edx, eax
    cmp eax, -1
    je fwrite_at_00a8
    test eax, eax
    {disp32} jne fwrite_at_010f
    call __get_errno_ptr_
    {noimm8s} mov dword ptr [eax], 0xc
fwrite_at_00a8:
    or byte ptr [ebp + 0xc], 0x20
    jmp fwrite_at_010f
fwrite_at_00ae:
    mov edx, dword ptr [ebp + 0x14]
    mov ebx, dword ptr [ebp + 4]
    mov ecx, dword ptr [esp + 0x10]
    sub edx, ebx
    cmp edx, ecx
    jbe fwrite_at_00c0
    mov edx, ecx
fwrite_at_00c0:
    mov esi, dword ptr [esp + 4]
    mov ecx, edx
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
    mov edi, dword ptr [ebp + 4]
    add edi, edx
    mov bh, byte ptr [ebp + 0xd]
    mov dword ptr [ebp + 4], edi
    or bh, 0x10
    {disp8} mov esi, dword ptr [ebp]
    mov byte ptr [ebp + 0xd], bh
    add esi, edx
    mov eax, dword ptr [ebp + 4]
    mov ebx, dword ptr [ebp + 0x14]
    {disp8} mov dword ptr [ebp], esi
    cmp eax, ebx
    je fwrite_at_0108
    test byte ptr [ebp + 0xd], 4
    je fwrite_at_010f
fwrite_at_0108:
    mov eax, ebp
    call __flush_
fwrite_at_010f:
    mov ecx, dword ptr [esp + 4]
    mov esi, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 0x10]
    add ecx, edx
    add esi, edx
    mov dword ptr [esp + 4], ecx
    mov dword ptr [esp + 0xc], esi
    sub edi, edx
    mov dword ptr [esp + 0x10], edi
    je fwrite_at_0196
    test byte ptr [ebp + 0xc], 0x20
    {disp32} je fwrite_at_0066
    jmp fwrite_at_0196
fwrite_at_013b:
    mov cl, byte ptr [ebp + 0xd]
    xor edi, edi
    test cl, 4
    je fwrite_at_0156
    mov ch, cl
    and ch, 0xfa
    mov al, ch
    or al, 1
    {noimm8s} mov edi, 1
    mov byte ptr [ebp + 0xd], al
fwrite_at_0156:
    mov edx, dword ptr [esp + 4]
    xor eax, eax
    mov al, byte ptr [edx]
    inc edx
    mov dword ptr [esp + 4], edx
    mov edx, ebp
    call fputc_
    test byte ptr [ebp + 0xc], 0x30
    jne fwrite_at_017d
    mov ecx, dword ptr [esp + 0xc]
    inc ecx
    mov dword ptr [esp + 0xc], ecx
    cmp ebx, ecx
    jne fwrite_at_0156
fwrite_at_017d:
    test edi, edi
    je fwrite_at_0196
    mov dh, byte ptr [ebp + 0xd]
    and dh, 0xfa
    mov bl, dh
    or bl, 4
    mov eax, ebp
    mov byte ptr [ebp + 0xd], bl
    call __flush_
fwrite_at_0196:
    test byte ptr [ebp + 0xc], 0x20
    je fwrite_at_01a2
    xor edx, edx
    mov dword ptr [esp + 0xc], edx
fwrite_at_01a2:
    mov eax, dword ptr [esp + 8]
    mov ecx, dword ptr [esp]
    mov ebx, dword ptr [ebp + 0xc]
    xor edx, edx
    or ebx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ebp + 0xc], ebx
    div ecx
fwrite_at_01b9:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
