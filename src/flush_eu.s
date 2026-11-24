# Reconstructed flush module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__flush_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov ah, byte ptr [eax + 0xd]
    xor ebp, ebp
    test ah, 0x10
    {disp32} je flush_at_008c
    mov bh, byte ptr [ecx + 0xd]
    and bh, 0xef
    mov al, byte ptr [ecx + 0xc]
    mov byte ptr [ecx + 0xd], bh
    test al, 2
    {disp32} je flush_at_00c4
    mov ebx, dword ptr [ecx + 8]
    test ebx, ebx
    {disp32} je flush_at_00c4
    mov edi, ebx
    mov esi, dword ptr [ecx + 4]
flush_at_003a:
    test esi, esi
    {disp32} je flush_at_00c4
    test ebp, ebp
    {disp32} jne flush_at_00c4
    mov ebx, esi
    mov edx, edi
    mov eax, dword ptr [ecx + 0x10]
    call __qwrite_
    mov edx, eax
    cmp eax, -1
    jne flush_at_006a
    mov bl, byte ptr [ecx + 0xc]
    or bl, 0x20
    mov ebp, eax
    mov byte ptr [ecx + 0xc], bl
    jmp flush_at_0086
flush_at_006a:
    test eax, eax
    jne flush_at_0086
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov ah, byte ptr [ecx + 0xc]
    or ah, 0x20
    {noimm8s} mov ebp, 0xffffffff
    mov byte ptr [ecx + 0xc], ah
flush_at_0086:
    add edi, edx
    sub esi, edx
    jmp flush_at_003a
flush_at_008c:
    cmp dword ptr [ecx + 8], 0
    je flush_at_00c4
    and byte ptr [ecx + 0xc], 0xef
    test byte ptr [ecx + 0xd], 0x20
    jne flush_at_00c4
    mov eax, dword ptr [ecx + 4]
    test eax, eax
    je flush_at_00b4
    mov edx, eax
    {noimm8s} mov ebx, 1
    neg edx
    mov eax, dword ptr [ecx + 0x10]
    call _lseek_
flush_at_00b4:
    cmp eax, -1
    jne flush_at_00c4
    mov bl, byte ptr [ecx + 0xc]
    or bl, 0x20
    mov ebp, eax
    mov byte ptr [ecx + 0xc], bl
flush_at_00c4:
    mov eax, dword ptr [ecx + 8]
    {noimm8s} mov dword ptr [ecx + 4], 0
    mov dword ptr [ecx], eax
    mov eax, ebp
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
