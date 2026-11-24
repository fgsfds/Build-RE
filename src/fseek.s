# Reconstructed fseek module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__update_buffer_:
    push ebx
    push ecx
    push esi
    push edi
    and byte ptr [edx + 0xc], 0xef
    cmp eax, dword ptr [edx + 4]
    jg fseek_at_002c
    mov ebx, dword ptr [edx + 8]
    mov ecx, dword ptr [edx]
    sub ebx, ecx
    cmp eax, ebx
    jl fseek_at_002c
    mov edi, dword ptr [edx + 4]
    lea esi, [ecx + eax]
    sub edi, eax
    mov dword ptr [edx], esi
    xor eax, eax
    mov dword ptr [edx + 4], edi
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
fseek_at_002c:
    mov eax, dword ptr [edx + 8]
    {noimm8s} mov dword ptr [edx + 4], 0
    mov dword ptr [edx], eax
    {noimm8s} mov eax, 1
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
fseek_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    mov esi, edx
    test byte ptr [eax + 0xc], 6
    je fseek_at_00aa
    test byte ptr [ecx + 0xd], 0x10
    je fseek_at_007b
    mov eax, ecx
    call __flush_
    test eax, eax
    je fseek_at_008f
    test ebx, ebx
    jne fseek_at_0072
    test esi, esi
    jge fseek_at_0072
fseek_at_0068:
    {noimm8s} mov eax, 9
    call __set_errno_
fseek_at_0072:
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    ret
fseek_at_007b:
    cmp ebx, 1
    jne fseek_at_0083
    sub esi, dword ptr [ecx + 4]
fseek_at_0083:
    mov eax, dword ptr [ecx + 8]
    {noimm8s} mov dword ptr [ecx + 4], 0
    mov dword ptr [ecx], eax
fseek_at_008f:
    and byte ptr [ecx + 0xc], 0xeb
    mov edx, esi
    mov eax, dword ptr [ecx + 0x10]
    call _lseek_
    cmp eax, -1
    {disp32} jne fseek_at_0138
    pop edi
    pop esi
    pop ecx
    ret
fseek_at_00aa:
    cmp ebx, 1
    jb fseek_at_00b8
    jbe fseek_at_00be
    cmp ebx, 2
    je fseek_at_0114
    jmp fseek_at_0068
fseek_at_00b8:
    test ebx, ebx
    je fseek_at_00e3
    jmp fseek_at_0068
fseek_at_00be:
    mov eax, edx
    mov edx, ecx
    mov edi, dword ptr [ecx + 4]
    call __update_buffer_
    test eax, eax
    je fseek_at_0138
    mov edx, esi
    mov eax, dword ptr [ecx + 0x10]
    sub edx, edi
    call _lseek_
    cmp eax, -1
    jne fseek_at_0138
    pop edi
    pop esi
    pop ecx
    ret
fseek_at_00e3:
    mov eax, dword ptr [ecx + 0x10]
    call tell_
    mov edx, dword ptr [ecx + 4]
    mov edi, esi
    sub eax, edx
    sub edi, eax
    mov edx, ecx
    mov eax, edi
    call __update_buffer_
    test eax, eax
    je fseek_at_0138
    mov edx, esi
    mov eax, dword ptr [ecx + 0x10]
    call _lseek_
    cmp eax, -1
    jne fseek_at_0138
    pop edi
    pop esi
    pop ecx
    ret
fseek_at_0114:
    mov eax, dword ptr [ecx + 8]
    mov dl, byte ptr [ecx + 0xc]
    mov dword ptr [ecx], eax
    and dl, 0xef
    mov eax, dword ptr [ecx + 0x10]
    mov byte ptr [ecx + 0xc], dl
    mov edx, esi
    {noimm8s} mov dword ptr [ecx + 4], 0
    call _lseek_
    cmp eax, -1
    je fseek_at_013a
fseek_at_0138:
    xor eax, eax
fseek_at_013a:
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
