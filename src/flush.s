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
    mov ecx, eax
    mov ah, byte ptr [eax + 0xd]
    xor esi, esi
    test ah, 0x10
    je flush_at_006d
    mov bh, byte ptr [ecx + 0xd]
    and bh, 0xef
    mov al, byte ptr [ecx + 0xc]
    mov byte ptr [ecx + 0xd], bh
    test al, 2
    {disp32} je flush_at_00ac
    cmp dword ptr [ecx + 8], 0
    {disp32} je flush_at_00ac
    mov ebx, dword ptr [ecx + 4]
    mov edx, dword ptr [ecx + 8]
    mov eax, dword ptr [ecx + 0x10]
    call __qwrite_
    cmp eax, -1
    jne flush_at_004e
    mov dl, byte ptr [ecx + 0xc]
    or dl, 0x20
    mov esi, eax
    mov byte ptr [ecx + 0xc], dl
    jmp flush_at_00ac
flush_at_004e:
    cmp eax, dword ptr [ecx + 4]
    je flush_at_00ac
    {noimm8s} mov eax, 0xc
    call __set_errno_
    mov ah, byte ptr [ecx + 0xc]
    or ah, 0x20
    {noimm8s} mov esi, 0xffffffff
    mov byte ptr [ecx + 0xc], ah
    jmp flush_at_00ac
flush_at_006d:
    cmp dword ptr [ecx + 8], 0
    je flush_at_00ac
    mov dl, byte ptr [ecx + 0xc]
    and dl, 0xef
    mov dh, byte ptr [ecx + 0xd]
    mov byte ptr [ecx + 0xc], dl
    test dh, 0x20
    jne flush_at_00ac
    mov eax, dword ptr [ecx + 4]
    test eax, eax
    je flush_at_009c
    mov edx, eax
    {noimm8s} mov ebx, 1
    neg edx
    mov eax, dword ptr [ecx + 0x10]
    call _lseek_
flush_at_009c:
    cmp eax, -1
    jne flush_at_00ac
    mov bl, byte ptr [ecx + 0xc]
    or bl, 0x20
    mov esi, eax
    mov byte ptr [ecx + 0xc], bl
flush_at_00ac:
    mov eax, dword ptr [ecx + 8]
    {noimm8s} mov dword ptr [ecx + 4], 0
    mov dword ptr [ecx], eax
    mov eax, esi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
